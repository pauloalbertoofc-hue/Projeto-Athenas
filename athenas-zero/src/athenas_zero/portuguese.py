"""Bounded, conservative controlled-Portuguese interpretation.

No statistical language understanding, fuzzy matching, new facts or free
generation. All predicate/constant mappings are explicitly declared.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import re
import unicodedata

from .integration import QueryRequest
from .knowledge import KnowledgeBase, Literal

MAX_TEXT=512
MAX_TOKENS=32
MAX_ALIAS_TOKENS=6
MAX_ENTITIES=256
MAX_RELATIONS=128
MAX_ALIASES=16
MAX_CANDIDATES=16
MAX_COMBINATIONS=4096
_WORD=re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*\Z",re.UNICODE)
_REFERENCE=re.compile(r"@[a-z][a-z0-9_]{0,31}\Z",re.ASCII)
_QUESTION_PREFIX=("é","verdade","que")
_REQUEST_PREFIXES=(("verifique","se"),("confirme","se"))


def _norm(text):
    if not isinstance(text,str):
        raise TypeError("Expected text")
    text.encode("utf-8",errors="strict")
    return unicodedata.normalize("NFC",unicodedata.normalize("NFC",text).casefold())


def _words(text,*,allow_reference=False):
    tokens=tuple(_norm(text).split())
    if not tokens or not all(_WORD.fullmatch(w) or (allow_reference and _REFERENCE.fullmatch(w)) for w in tokens):
        raise ValueError("Expected words without internal punctuation")
    return tokens


def _identifier(value,label):
    if not isinstance(value,str) or not value.isidentifier():
        raise ValueError(f"Invalid {label}")
    return value


def _aliases(values):
    if not isinstance(values,tuple) or not 1<=len(values)<=MAX_ALIASES:
        raise ValueError("Expected 1..16 aliases")
    result=[]
    for value in values:
        if not isinstance(value,str) or len(value)>MAX_TEXT:
            raise ValueError("Invalid alias length/type")
        tokens=_words(value)
        if len(tokens)>MAX_ALIAS_TOKENS or "não" in tokens:
            raise ValueError("Alias too long or contains reserved negation")
        result.append(" ".join(tokens))
    if len(set(result))!=len(result):
        raise ValueError("Duplicate normalized alias within declaration")
    return tuple(sorted(result))


@dataclass(frozen=True,slots=True)
class Entity:
    constant:str
    types:tuple[str,...]
    aliases:tuple[str,...]

    def __post_init__(self):
        if not isinstance(self.constant,str) or not self.constant.strip() or len(self.constant)>MAX_TEXT:
            raise ValueError("Invalid entity constant")
        self.constant.encode("utf-8",errors="strict")
        if not isinstance(self.types,tuple) or not 1<=len(self.types)<=16:
            raise ValueError("Expected entity types")
        types=tuple(_identifier(x,"entity type") for x in self.types)
        if len(set(types))!=len(types):
            raise ValueError("Duplicate entity type")
        object.__setattr__(self,"types",tuple(sorted(types)))
        object.__setattr__(self,"aliases",_aliases(self.aliases))


@dataclass(frozen=True,slots=True)
class Relation:
    predicate:str
    arity:int
    aliases:tuple[str,...]
    subject_type:str | None=None
    object_type:str | None=None

    def __post_init__(self):
        _identifier(self.predicate,"predicate")
        if type(self.arity) is not int or self.arity not in (1,2):
            raise ValueError("Controlled grammar accepts arity 1 or 2")
        for kind in (self.subject_type,self.object_type):
            if kind is not None:
                _identifier(kind,"relation type")
        if self.arity==1 and self.object_type is not None:
            raise ValueError("Unary predicate has no object")
        object.__setattr__(self,"aliases",_aliases(self.aliases))


@dataclass(frozen=True,slots=True)
class PortugueseLexicon:
    entities:tuple[Entity,...]
    relations:tuple[Relation,...]

    def __post_init__(self):
        if not isinstance(self.entities,tuple) or not 1<=len(self.entities)<=MAX_ENTITIES or not all(isinstance(e,Entity) for e in self.entities):
            raise ValueError("Invalid entity list")
        if not isinstance(self.relations,tuple) or not 1<=len(self.relations)<=MAX_RELATIONS or not all(isinstance(r,Relation) for r in self.relations):
            raise ValueError("Invalid relation list")
        if len({e.constant for e in self.entities})!=len(self.entities):
            raise ValueError("Duplicate entity constant")
        if len({r.predicate for r in self.relations})!=len(self.relations):
            raise ValueError("Duplicate relation predicate")
        known_types={t for e in self.entities for t in e.types}
        if any(t is not None and t not in known_types for r in self.relations for t in (r.subject_type,r.object_type)):
            raise ValueError("Relation refers to undeclared entity type")
        object.__setattr__(self,"entities",tuple(sorted(self.entities,key=lambda e:e.constant)))
        object.__setattr__(self,"relations",tuple(sorted(self.relations,key=lambda r:r.predicate)))

    def to_object(self):
        return {"schema":1,"entities":[{"constant":e.constant,"types":list(e.types),"aliases":list(e.aliases)} for e in self.entities],
                "relations":[{"predicate":r.predicate,"arity":r.arity,"aliases":list(r.aliases),
                              "subject_type":r.subject_type,"object_type":r.object_type} for r in self.relations]}

    @property
    def fingerprint(self):
        return _digest(self.to_object())

    @classmethod
    def from_object(cls,obj):
        def fields(value,*keys):
            if not isinstance(value,dict) or value.keys()!=set(keys):
                raise ValueError("Invalid lexicon JSON fields")
        def array(value):
            if not isinstance(value,list):
                raise ValueError("Expected lexicon array")
            return value
        fields(obj,"schema","entities","relations")
        if type(obj["schema"]) is not int or obj["schema"]!=1:
            raise ValueError("Unsupported lexicon schema")
        entities=[];relations=[]
        for row in array(obj["entities"]):
            fields(row,"constant","types","aliases")
            entities.append(Entity(row["constant"],tuple(array(row["types"])),tuple(array(row["aliases"]))))
        for row in array(obj["relations"]):
            fields(row,"predicate","arity","aliases","subject_type","object_type")
            relations.append(Relation(row["predicate"],row["arity"],tuple(array(row["aliases"])),row["subject_type"],row["object_type"]))
        return cls(tuple(entities),tuple(relations))

    def validate_against(self,kb):
        """Declared absent predicates are allowed; known ones must have matching arity."""
        if not isinstance(kb,KnowledgeBase):
            raise TypeError("Expected knowledge base")
        arities={f.literal.predicate:len(f.literal.terms) for f in kb.facts}
        for rule in kb.rules:
            for lit in (*rule.premises,rule.conclusion):
                arities[lit.predicate]=len(lit.terms)
        for r in self.relations:
            if r.predicate in arities and arities[r.predicate]!=r.arity:
                raise ValueError(f"Aridade incompatível para o predicado {r.predicate!r}")


def _digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,
                                    allow_nan=False).encode("utf-8")).hexdigest()


class InterpretationStatus(Enum):
    UNIQUE="unique"
    AMBIGUOUS="ambiguous"
    UNSUPPORTED="unsupported"


class InterpretationReason(Enum):
    MATCHED="matched"
    MULTIPLE="multiple_logical_queries"
    SYNTAX="unsupported_syntax"
    NO_MATCH="no_complete_lexical_match"
    LIMIT="interpretation_limit"
    UNBOUND_REFERENCE="unbound_reference"


@dataclass(frozen=True,slots=True)
class InterpretationCandidate:
    id:str
    literal:Literal
    subject_alias:str
    relation_alias:str
    object_alias:str | None


@dataclass(frozen=True,slots=True)
class Interpretation:
    status:InterpretationStatus
    reason:InterpretationReason
    normalized:str
    lexicon_sha256:str
    candidates:tuple[InterpretationCandidate,...]

    def confirm(self,candidate_id):
        """Return only a selected explicit logical query, never infer facts."""
        if not isinstance(candidate_id,str):
            raise TypeError("Expected confirmation identifier")
        for candidate in self.candidates:
            if candidate.id==candidate_id:
                return QueryRequest((candidate.literal,))
        raise ValueError("Confirmação não corresponde a uma interpretação disponível")


class ControlledPortuguese:
    def __init__(self,lexicon:PortugueseLexicon):
        if not isinstance(lexicon,PortugueseLexicon):
            raise TypeError("Expected PortugueseLexicon")
        self.lexicon=lexicon
        self._sha=lexicon.fingerprint
        self._entities={};self._relations={}
        for e in lexicon.entities:
            for a in e.aliases:self._entities.setdefault(tuple(a.split()),[]).append(e)
        for r in lexicon.relations:
            for a in r.aliases:self._relations.setdefault(tuple(a.split()),[]).append(r)

    def interpret(self,text:str):
        """Original single-clause grammar and stable v1 identifiers."""
        return self._interpret(text)

    def _interpret(self,text:str,*,references=None,context_sha=None):
        """Enumerate all complete parses, deduplicate by signed literal.

        Fail closed on punctuation/grammar or candidate budget. No guessing
        aliases, no accent removal, no selecting an ambiguous parse.
        """
        if not isinstance(text,str):
            raise TypeError("Expected Portuguese text")
        def fail(reason,normalized=""):
            return Interpretation(InterpretationStatus.UNSUPPORTED,reason,normalized,self._sha,())
        if len(text)>MAX_TEXT:
            return fail(InterpretationReason.LIMIT)
        raw=_norm(text).strip()
        if not raw or raw[-1] not in ("?","."):
            return fail(InterpretationReason.SYNTAX)
        punctuation=raw[-1]
        try:
            tokens=_words(raw[:-1],allow_reference=references is not None)
        except ValueError:
            return fail(InterpretationReason.SYNTAX)
        if len(tokens)>MAX_TOKENS:
            return fail(InterpretationReason.LIMIT)
        normalized=" ".join(tokens)+punctuation
        if references is not None and any(w.startswith("@") and w not in references for w in tokens):
            return fail(InterpretationReason.UNBOUND_REFERENCE,normalized)
        def entities(alias):
            if references is not None and len(alias)==1 and alias[0].startswith("@"):
                return references.get(alias[0],())
            return self._entities.get(alias,())
        request=next((p for p in _REQUEST_PREFIXES if tokens[:len(p)]==p),None)
        if request:
            body=tokens[len(request):]
        elif punctuation=="?" and tokens[:len(_QUESTION_PREFIX)]==_QUESTION_PREFIX:
            body=tokens[len(_QUESTION_PREFIX):]
        elif punctuation=="?":
            body=tokens
        else:
            return fail(InterpretationReason.SYNTAX,normalized)
        found={};attempts=0
        # Every possible subject boundary and relation boundary within alias budget.
        for end in range(1,min(len(body),MAX_ALIAS_TOKENS)+1):
            subj=body[:end];subjects=entities(subj)
            if not subjects:
                continue
            start=end
            negative=start<len(body) and body[start]=="não"
            if negative:start+=1
            for r_end in range(start+1,min(len(body),start+MAX_ALIAS_TOKENS)+1):
                rel=body[start:r_end];tail=body[r_end:]
                for relation in self._relations.get(rel,()):
                    if relation.arity==1:
                        objects=(None,) if not tail else ()
                    else:
                        objects=entities(tail) if tail else ()
                    for subject in subjects:
                        for obj in objects:
                            attempts+=1
                            if attempts>MAX_COMBINATIONS:
                                return fail(InterpretationReason.LIMIT,normalized)
                            if relation.subject_type is not None and relation.subject_type not in subject.types:
                                continue
                            if obj is not None and relation.object_type is not None and relation.object_type not in obj.types:
                                continue
                            terms=(subject.constant,) if obj is None else (subject.constant,obj.constant)
                            literal=Literal(relation.predicate,terms,negative)
                            if literal in found:
                                continue
                            identity={"grammar":1,"lexicon":self._sha,"text":normalized,
                                      "literal":{"predicate":literal.predicate,"terms":terms,"negative":negative}}
                            if context_sha is not None:
                                identity.update(grammar=2,context=context_sha)
                            identifier=_digest(identity)
                            found[literal]=InterpretationCandidate(identifier,literal," ".join(subj)," ".join(rel),
                                                                   " ".join(tail) if obj is not None else None)
                            if len(found)>MAX_CANDIDATES:
                                return fail(InterpretationReason.LIMIT,normalized)
        if not found:
            return fail(InterpretationReason.NO_MATCH,normalized)
        candidates=tuple(found[k] for k in sorted(found,key=lambda l:(l.predicate,l.terms,l.negative)))
        return Interpretation(InterpretationStatus.UNIQUE if len(candidates)==1 else InterpretationStatus.AMBIGUOUS,
                              InterpretationReason.MATCHED if len(candidates)==1 else InterpretationReason.MULTIPLE,
                              normalized,self._sha,candidates)


def interpretation_to_object(value):
    from .protocol import literal_to_object
    if not isinstance(value,Interpretation):
        raise TypeError("Expected Interpretation")
    return {"status":value.status.value,"reason":value.reason.value,"normalized":value.normalized,
            "lexicon_sha256":value.lexicon_sha256,"candidates":[
                {"id":c.id,"query":literal_to_object(c.literal),"subject_alias":c.subject_alias,
                 "relation_alias":c.relation_alias,"object_alias":c.object_alias} for c in value.candidates]}
