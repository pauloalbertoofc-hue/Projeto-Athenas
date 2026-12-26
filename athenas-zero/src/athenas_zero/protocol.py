"""Strict versioned JSON format for local structured requests and certificates."""
from __future__ import annotations

import json
from math import isfinite

from .knowledge import Answer, Literal, ProofStep, TruthStatus
from .integration import Draft, EngineResult, QueryRequest

SCHEMA=1
MAX_INPUT_BYTES=8*1024*1024


def parse_json(text: str):
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key!r}")
            result[key]=value
        return result
    def nonfinite(value):
        raise ValueError(f"Non-finite JSON constant: {value}")
    obj=json.loads(text,object_pairs_hook=pairs,parse_constant=nonfinite)
    # JSON escapes can represent isolated UTF-16 surrogates even in an
    # otherwise well-formed UTF-8 file. Reject non-scalar Unicode strings.
    pending=[obj]
    while pending:
        value=pending.pop()
        if isinstance(value,str):
            value.encode("utf-8",errors="strict")
        elif type(value) is float and not isfinite(value):
            raise ValueError("Non-finite JSON number")
        elif isinstance(value,dict):
            pending.extend(value.keys());pending.extend(value.values())
        elif isinstance(value,list):
            pending.extend(value)
    return obj


def _fields(obj,*fields):
    if not isinstance(obj,dict) or obj.keys()!=set(fields):
        raise ValueError(f"Expected exactly JSON fields: {', '.join(fields)}")


def _array(obj):
    if not isinstance(obj,list):
        raise ValueError("Expected JSON array")
    return obj


def _schema(obj,*fields):
    _fields(obj,"schema",*fields)
    if type(obj["schema"]) is not int or obj["schema"]!=SCHEMA:
        raise ValueError("Unsupported protocol schema")


def literal_to_object(lit):
    if not isinstance(lit,Literal) or not lit.ground:
        raise ValueError("Protocol literals must be ground")
    return {"predicate":lit.predicate,"terms":list(lit.terms),"negative":lit.negative}


def literal_from_object(obj):
    _fields(obj,"predicate","terms","negative")
    terms=_array(obj["terms"])
    if not all(isinstance(x,str) for x in terms):
        raise ValueError("Protocol terms must be strings")
    return Literal(obj["predicate"],tuple(terms),obj["negative"])


def proof_to_object(proof):
    return [{"literal":literal_to_object(s.literal),"sources":list(s.sources),"rule":s.rule,
             "premises":[literal_to_object(p) for p in s.premises],"round":s.round} for s in proof]


def proof_from_object(obj):
    _array(obj)
    from .certificate import MAX_CERTIFICATE_STEPS, valid_step
    if len(obj)>MAX_CERTIFICATE_STEPS:
        raise ValueError("Certificate step budget exceeded")
    result=[]
    for row in obj:
        _fields(row,"literal","sources","rule","premises","round")
        step=ProofStep(literal_from_object(row["literal"]),tuple(_array(row["sources"])),row["rule"],
                       tuple(literal_from_object(x) for x in _array(row["premises"])),row["round"])
        if not valid_step(step):
            raise ValueError("Malformed proof step")
        result.append(step)
    return tuple(result)


def request_to_object(request):
    return {"schema":SCHEMA,"queries":[literal_to_object(q) for q in request.queries]}


def request_from_object(obj):
    _schema(obj,"queries")
    return QueryRequest(tuple(literal_from_object(q) for q in _array(obj["queries"])))


def answer_to_object(a):
    return {"query":literal_to_object(a.query),"status":a.status.value,"support":proof_to_object(a.support),
            "refutation":proof_to_object(a.refutation)}


def draft_to_object(draft):
    return {"schema":SCHEMA,"answers":[answer_to_object(a) for a in draft.answers]}


def draft_from_object(obj):
    _schema(obj,"answers")
    answers=[]
    for row in _array(obj["answers"]):
        _fields(row,"query","status","support","refutation")
        answers.append(Answer(literal_from_object(row["query"]),TruthStatus(row["status"]),
                              proof_from_object(row["support"]),proof_from_object(row["refutation"])))
    return Draft(tuple(answers))


def certificate_from_object(obj):
    _schema(obj,"root","proof")
    return literal_from_object(obj["root"]),proof_from_object(obj["proof"])


def certificate_to_object(root,proof):
    return {"schema":SCHEMA,"root":literal_to_object(root),"proof":proof_to_object(proof)}


def result_to_object(result: EngineResult):
    """No unverified draft is serialized as an answer; issues remain audit data."""
    from . import __version__
    def review(r):
        return None if r is None else {"approved":r.approved,"issues":[
            {"kind":i.kind.value,"query":literal_to_object(i.query)} for i in r.issues]}
    return {"schema":SCHEMA,"version":__version__,"status":result.status.value,"reason":result.reason,
            "scope":"supplied_knowledge_base_only","verified_answer":None if result.answer is None else draft_to_object(result.answer),
            "initial_review":review(result.initial_review),"final_review":review(result.final_review),
            "revised":result.revised,"closure_facts":result.closure_facts,"match_attempts":result.match_attempts,
            "phrases":[{"status":p.status.value,"phrase":p.phrase,"neural":p.neural,
                        "scores":[{"phrase":s.phrase,"bits_per_byte":s.bits_per_byte} for s in p.scores]} for p in result.phrases]}
