"""Explicit, bounded composition of controlled Portuguese questions.

A batch is an ordered list of independent questions, not a logical conjunction.
References are explicit constant bindings, not inferred pronouns or memory.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from itertools import product
from math import prod

from .integration import QueryRequest
from .knowledge import Literal
from .portuguese import (ControlledPortuguese, InterpretationReason, InterpretationStatus,
                         PortugueseLexicon, _REFERENCE, _digest)
from .protocol import literal_to_object

MAX_BATCH_TEXT=2048
MAX_CLAUSES=8
MAX_BINDINGS=32
MAX_BATCH_CANDIDATES=16


@dataclass(frozen=True,slots=True)
class ReferenceContext:
    bindings:tuple[tuple[str,str],...]=()

    def __post_init__(self):
        if not isinstance(self.bindings,tuple) or len(self.bindings)>MAX_BINDINGS:
            raise ValueError("Esperadas 0..32 vinculações explícitas")
        names=set()
        for item in self.bindings:
            if not isinstance(item,tuple) or len(item)!=2:
                raise ValueError("Vinculação deve conter nome e constante")
            name,constant=item
            if not isinstance(name,str) or not _REFERENCE.fullmatch("@"+name):
                raise ValueError("Nome de referência inválido: esperado [a-z][a-z0-9_]{0,31}")
            if name in names:
                raise ValueError("Nome de referência duplicado")
            if not isinstance(constant,str) or not constant.strip() or len(constant)>512:
                raise ValueError("Constante de referência inválida")
            constant.encode("utf-8",errors="strict")
            names.add(name)
        object.__setattr__(self,"bindings",tuple(sorted(self.bindings)))

    def to_object(self):
        return {"schema":1,"bindings":[{"name":n,"constant":c} for n,c in self.bindings]}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or obj.keys()!={"schema","bindings"}
                or type(obj["schema"]) is not int or obj["schema"]!=1
                or not isinstance(obj["bindings"],list)):
            raise ValueError("Schema de contexto inválido")
        entries=[]
        for row in obj["bindings"]:
            if not isinstance(row,dict) or row.keys()!={"name","constant"}:
                raise ValueError("Campos de vinculação inválidos")
            entries.append((row["name"],row["constant"]))
        return cls(tuple(entries))

    @property
    def fingerprint(self):
        return _digest(self.to_object())

    def resolve(self,lexicon:PortugueseLexicon):
        """Resolve IDs directly; never expand into an ambiguous surface alias."""
        if not isinstance(lexicon,PortugueseLexicon):
            raise TypeError("Esperado léxico")
        entities={e.constant:e for e in lexicon.entities}
        result={}
        for name,constant in self.bindings:
            if constant not in entities:
                raise ValueError(f"Constante de contexto não declarada: {constant!r}")
            result["@"+name]=(entities[constant],)
        return result


class BatchReason(Enum):
    MATCHED="matched"
    MULTIPLE="multiple_ordered_query_plans"
    SYNTAX="invalid_batch_syntax"
    CLAUSE="unsupported_clause"
    LIMIT="batch_limit"


@dataclass(frozen=True,slots=True)
class ClauseDiagnostic:
    index:int
    normalized:str
    status:InterpretationStatus
    reason:InterpretationReason
    candidate_count:int


@dataclass(frozen=True,slots=True)
class QueryPlan:
    id:str
    clause_queries:tuple[Literal,...]

    @property
    def queries(self):
        """Stable first-occurrence deduplication; opposite signs stay distinct."""
        return tuple(dict.fromkeys(self.clause_queries))

    @property
    def clause_to_query(self):
        indices={q:i for i,q in enumerate(self.queries)}
        return tuple(indices[q] for q in self.clause_queries)

    def request(self):
        return QueryRequest(self.queries)


@dataclass(frozen=True,slots=True)
class BatchInterpretation:
    status:InterpretationStatus
    reason:BatchReason
    normalized:str
    lexicon_sha256:str
    context:ReferenceContext
    clauses:tuple[ClauseDiagnostic,...]
    candidates:tuple[QueryPlan,...]

    def confirm(self,candidate_id):
        if not isinstance(candidate_id,str):
            raise TypeError("Esperado identificador de confirmação")
        for candidate in self.candidates:
            if candidate.id==candidate_id:
                return candidate.request()
        raise ValueError("Confirmação não corresponde a um plano completo disponível")


class PortugueseComposition:
    def __init__(self,lexicon:PortugueseLexicon,context:ReferenceContext|None=None):
        self.interpreter=ControlledPortuguese(lexicon)
        if context is not None and not isinstance(context,ReferenceContext):
            raise TypeError("Esperado contexto explícito")
        self.context=context if context is not None else ReferenceContext()
        self._references=self.context.resolve(lexicon)
        self._lexicon_sha=lexicon.fingerprint
        self._context_sha=self.context.fingerprint

    def interpret(self,text:str):
        if not isinstance(text,str):
            raise TypeError("Esperado texto")
        def make(status,reason,normalized="",clauses=(),candidates=()):
            return BatchInterpretation(status,reason,normalized,self._lexicon_sha,
                                       self.context,clauses,candidates)
        def fail(reason,normalized="",clauses=()):
            return make(InterpretationStatus.UNSUPPORTED,reason,normalized,clauses)
        if len(text)>MAX_BATCH_TEXT:
            return fail(BatchReason.LIMIT)
        segments=text.split(";")
        if len(segments)>MAX_CLAUSES:
            return fail(BatchReason.LIMIT)
        if not all(segment.strip() for segment in segments):
            return fail(BatchReason.SYNTAX)
        # Never expand a reference into arbitrary text, or feed inferred answers
        # into later clauses. All clauses use the same immutable binding table.
        pieces=tuple(self.interpreter._interpret(segment,references=self._references,
                                                context_sha=self._context_sha) for segment in segments)
        diagnostics=tuple(ClauseDiagnostic(i,p.normalized,p.status,p.reason,len(p.candidates))
                          for i,p in enumerate(pieces))
        normalized="; ".join(p.normalized for p in pieces)
        if any(p.status is InterpretationStatus.UNSUPPORTED for p in pieces):
            return fail(BatchReason.CLAUSE,normalized,diagnostics)
        # Locally deduplicated literal sets yield distinct ordered tuples.
        # Preflight cardinality exactly; no prefix of an overlarge product.
        count=prod(len(p.candidates) for p in pieces)
        if count>MAX_BATCH_CANDIDATES:
            return fail(BatchReason.LIMIT,normalized,diagnostics)
        candidates=[]
        for combination in product(*(p.candidates for p in pieces)):
            queries=tuple(c.literal for c in combination)
            identifier=_digest({"grammar":"batch-1","lexicon":self._lexicon_sha,
                                "context":self._context_sha,"text":normalized,
                                "clause_queries":[literal_to_object(q) for q in queries]})
            candidates.append(QueryPlan(identifier,queries))
        unique=len(candidates)==1
        return make(InterpretationStatus.UNIQUE if unique else InterpretationStatus.AMBIGUOUS,
                    BatchReason.MATCHED if unique else BatchReason.MULTIPLE,
                    normalized,diagnostics,tuple(candidates))


def batch_to_object(batch:BatchInterpretation):
    if not isinstance(batch,BatchInterpretation):
        raise TypeError("Esperada interpretação composta")
    return {"status":batch.status.value,"reason":batch.reason.value,
            "semantics":"ordered_independent_queries","normalized":batch.normalized,
            "lexicon_sha256":batch.lexicon_sha256,"context_sha256":batch.context.fingerprint,
            "context":batch.context.to_object(),
            "clauses":[{"index":c.index,"normalized":c.normalized,"status":c.status.value,
                        "reason":c.reason.value,"candidate_count":c.candidate_count} for c in batch.clauses],
            "candidates":[{"id":p.id,"clause_queries":[literal_to_object(q) for q in p.clause_queries],
                           "query_request":[literal_to_object(q) for q in p.queries],
                           "clause_to_query":list(p.clause_to_query)} for p in batch.candidates]}
