"""Bounded selective relation proposals; a calibrated decision rule, not proof.

The reject band protects against incomplete sets when any eligible label lies
in an uncertain interval. Validation-derived thresholds are empirical and do
not ensure future risk bounds. Legacy v1 checkpoints remain unchanged.
"""
from __future__ import annotations

from dataclasses import dataclass

from .semantic import SemanticMLP, _float, _ground_proposal


@dataclass(frozen=True,slots=True)
class RejectBand:
    low:float
    high:float
    always_abstain:bool=False

    def __post_init__(self):
        low=_float(self.low);high=_float(self.high)
        if not 0<=low<=high<=1 or type(self.always_abstain) is not bool:
            raise ValueError("Expected ordered thresholds in [0,1] and boolean fallback")
        object.__setattr__(self,"low",low);object.__setattr__(self,"high",high)

    def decide(self,scores,lexical):
        """Scores >= high included; scores < low excluded; otherwise reject all."""
        if type(lexical) is not bool:raise ValueError("Expected lexical eligibility")
        if not lexical:return frozenset(),"no_known_lexical_feature"
        if self.always_abstain:return frozenset(),"policy_always_abstain"
        scores=tuple(scores)
        if len({p for p,_ in scores})!=len(scores):
            raise ValueError("Duplicate labels")
        if any(not isinstance(p,str) or not p.isidentifier() or not 0<=_float(v)<=1 for p,v in scores):
            raise ValueError("Invalid score")
        if any(self.low<=v<self.high for _,v in scores):
            return frozenset(),"uncertain_score_band"
        selected=frozenset(p for p,v in scores if v>=self.high)
        return selected,None if selected else "below_policy_threshold"

    def to_object(self):
        return {"low":self.low,"high":self.high,"always_abstain":self.always_abstain}

    @classmethod
    def from_object(cls,obj):
        if not isinstance(obj,dict) or set(obj)!={"low","high","always_abstain"}:
            raise ValueError("Invalid policy schema")
        return cls(obj["low"],obj["high"],obj["always_abstain"])


@dataclass(frozen=True,slots=True)
class SelectiveSemanticModel:
    model:SemanticMLP
    policy:RejectBand

    def __post_init__(self):
        if not isinstance(self.model,SemanticMLP) or not isinstance(self.policy,RejectBand):
            raise ValueError("Expected own relation model and reject-band policy")

    def predict(self,phrase,arity):
        return self.policy.decide(*self.model.scores(phrase,arity))[0]

    def to_object(self):
        return {"schema":1,"kind":"selective_semantic_relation","model":self.model.to_object(),"policy":self.policy.to_object()}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","model","policy"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="selective_semantic_relation"):
            raise ValueError("Invalid selective semantic checkpoint")
        return cls(SemanticMLP.from_object(obj["model"]),RejectBand.from_object(obj["policy"]))

    def propose(self,lexicon,subject,phrase,object_=None,*,negative=False):
        return _ground_proposal(self.model,lexicon,subject,phrase,object_,negative=negative,policy=self.policy)
