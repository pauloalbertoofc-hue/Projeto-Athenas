"""E-019: original learned modality review before event resolution.

An assertion score is a classification of controlled text, not evidence
of reality. No model parameters or code from external ML libraries.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import exp, fsum, log, sqrt
from random import Random

from .event_learning import EventPolicy, event_words, event_classes, temporal_fingerprint
from .factored_events import ConditionalEvents, SequencePolicy
from .portuguese import _digest
from .semantic import _float, _matrix, _vector, MAX_FEATURES
from .temporal import EventAlias, _abstention

MODALITIES=("asserted","intention","attributed","uncertain")
MODES=("word","subword")


def modality_features(text,mode):
    """Position-aware prefix features, with optional internal char ngrams."""
    if mode not in MODES:raise ValueError("Invalid modality feature mode")
    words=event_words(text)[:3]
    keys=set()
    for i,w in enumerate(words):
        keys.add(f"w{i}:"+w)
        if mode=="subword":
            padded="^"+w+"$"
            for n in (2,3,4):
                keys.update(f"c{i}:"+padded[j:j+n] for j in range(len(padded)-n+1))
    keys.update(f"b{i}:"+a+" "+b for i,(a,b) in enumerate(zip(words,words[1:])))
    return frozenset(keys)


def _active(text,mode,index):
    return tuple(sorted(index[k] for k in modality_features(text,mode) if k in index))


def _forward(w,b,active):
    scale=1/sqrt(len(active)) if active else 0.
    z=tuple(bi+scale*fsum(row[j] for j in active) for row,bi in zip(w,b))
    m=max(z);ex=tuple(exp(q-m) for q in z);den=fsum(ex)
    return tuple(q/den for q in ex),z,m+log(den)


@dataclass(frozen=True,slots=True)
class ModalitySample:
    text:str
    modality:str
    def __post_init__(self):
        event_words(self.text)
        if self.modality not in MODALITIES:raise ValueError("Invalid modality label")


@dataclass(frozen=True,slots=True)
class ModalityNet:
    mode:str
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]

    def __post_init__(self):
        if (self.mode not in MODES or not isinstance(self.features,tuple)
            or not 1<=len(self.features)<=MAX_FEATURES
            or not all(isinstance(k,str) and 1<=len(k)<=104 for k in self.features)
            or tuple(sorted(set(self.features)))!=self.features):
            raise ValueError("Invalid modality vocabulary")
        object.__setattr__(self,"w",_matrix(self.w,len(MODALITIES),len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,len(MODALITIES)))

    @property
    def parameter_count(self):return len(MODALITIES)*(len(self.features)+1)

    def scores(self,text):
        active=_active(text,self.mode,{k:i for i,k in enumerate(self.features)})
        p,_,_=_forward(self.w,self.b,active)
        return dict(zip(MODALITIES,p)),bool(active)

    def to_object(self):
        return {"schema":1,"kind":"prefix_modality_softmax","mode":self.mode,
                "features":list(self.features),"w":[list(r) for r in self.w],"b":list(self.b)}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","b"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="prefix_modality_softmax"
            or not isinstance(o["features"],list)):
            raise ValueError("Invalid modality checkpoint schema")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["b"])


def modality_loss_gradient(model,sample):
    if not isinstance(model,ModalityNet) or not isinstance(sample,ModalitySample):
        raise TypeError("Expected modality model and sample")
    active=_active(sample.text,model.mode,{k:i for i,k in enumerate(model.features)})
    p,z,lse=_forward(model.w,model.b,active);t=MODALITIES.index(sample.modality)
    dz=tuple(q-(i==t) for i,q in enumerate(p));s=1/sqrt(len(active)) if active else 0.
    a=set(active)
    return lse-z[t],{"w":tuple(tuple(d*s if j in a else 0. for j in range(len(model.features))) for d in dz),"b":dz}


def train_modality(train,validation,*,mode,seed,epochs=60,rate=.3):
    train=tuple(train);validation=tuple(validation)
    if (not train or not validation or not all(isinstance(x,ModalitySample) for x in (*train,*validation))
        or set(x.modality for x in train)!=set(MODALITIES) or type(seed) is not int
        or type(epochs) is not int or not 1<=epochs<=200 or not 0<_float(rate)<=1):
        raise ValueError("Invalid modality training budget/data")
    features=tuple(sorted(set().union(*(modality_features(x.text,mode) for x in train))))
    model=ModalityNet(mode,features,tuple((0.,)*len(features) for _ in MODALITIES),(0.,)*len(MODALITIES))
    index={k:i for i,k in enumerate(features)}
    def prepare(rows):return tuple((_active(x.text,mode,index),MODALITIES.index(x.modality)) for x in rows)
    tr,va=prepare(train),prepare(validation)
    w=[list(r) for r in model.w];b=list(model.b)
    def evaluate(data):
        losses=[]
        for a,t in data:
            _,z,lse=_forward(w,b,a);losses.append(lse-z[t])
        return fsum(losses)/len(losses)
    history=[{"epoch":0,"train_ce":evaluate(tr),"validation_ce":evaluate(va)}]
    best=model;be=0;bl=history[0]["validation_ce"];rng=Random(seed);order=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,t=tr[i];p,_,_=_forward(w,b,a);s=1/sqrt(len(a)) if a else 0.
            for k,q in enumerate(p):
                d=q-(k==t);b[k]-=rate*d
                for j in a:w[k][j]-=rate*d*s
        tl,vl=evaluate(tr),evaluate(va);history.append({"epoch":epoch,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best=ModalityNet(mode,features,w,b);be=epoch;bl=vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class ModalityPolicy:
    minimum_asserted:float

    def __post_init__(self):
        q=_float(self.minimum_asserted)
        if not 0<=q<=1:raise ValueError("Invalid assertion threshold")
        object.__setattr__(self,"minimum_asserted",q)

    def decide(self,scores,lexical):
        if (not isinstance(scores,dict) or set(scores)!=set(MODALITIES) or type(lexical) is not bool
            or any(not 0<=_float(v)<=1 for v in scores.values()) or abs(fsum(scores.values())-1)>1e-6):
            raise ValueError("Invalid modality scores")
        q=scores["asserted"]
        if not lexical:return False,"no_known_modality_feature"
        if q<=max(scores[k] for k in MODALITIES if k!="asserted"):return False,"nonasserted_or_ambiguous"
        if q<self.minimum_asserted:return False,"assertion_score_below_threshold"
        return True,None

    def to_object(self):return {"minimum_asserted":self.minimum_asserted}

    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"minimum_asserted"}:raise ValueError("Invalid modality policy")
        return cls(o["minimum_asserted"])


@dataclass(frozen=True,slots=True)
class ModalEvents:
    modality:ModalityNet
    modality_policy:ModalityPolicy
    event_policy:EventPolicy
    sequence_policy:SequencePolicy
    backbone_sha256:str

    def __post_init__(self):
        if (not isinstance(self.modality,ModalityNet) or not isinstance(self.modality_policy,ModalityPolicy)
            or not isinstance(self.event_policy,EventPolicy) or not isinstance(self.sequence_policy,SequencePolicy)
            or not isinstance(self.backbone_sha256,str) or len(self.backbone_sha256)!=64
            or any(c not in "0123456789abcdef" for c in self.backbone_sha256)):
            raise ValueError("Invalid modality review checkpoint")

    def to_object(self):
        return {"schema":1,"kind":"modal_temporal_review","modality":self.modality.to_object(),
                "modality_policy":self.modality_policy.to_object(),"event_policy":self.event_policy.to_object(),
                "sequence_policy":self.sequence_policy.to_object(),"backbone_sha256":self.backbone_sha256}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","modality","modality_policy","event_policy","sequence_policy","backbone_sha256"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="modal_temporal_review"):
            raise ValueError("Invalid modal review schema")
        return cls(ModalityNet.from_object(o["modality"]),ModalityPolicy.from_object(o["modality_policy"]),
                   EventPolicy.from_object(o["event_policy"]),SequencePolicy.from_object(o["sequence_policy"]),o["backbone_sha256"])

    def interpret(self,backbone,contract,text,arity,initial=None):
        return interpret_modal_review(self,backbone,contract,text,arity,initial)


def interpret_modal_review(self,backbone,contract,text,arity,initial=None,*,scope="experimental_modality_review_only"):
    """Shared fail-closed resolution; caller's checkpoint validates model type."""
    if (not isinstance(backbone,ConditionalEvents) or _digest(backbone.to_object())!=self.backbone_sha256
        or temporal_fingerprint(contract)!=backbone.contract_sha256 or backbone.model.classes!=event_classes(contract)):
        raise ValueError("Modality backbone or temporal contract fingerprint mismatch")
    diagnostics={};rejection=None
    def resolve(words,a):
        nonlocal rejection
        phrase=" ".join(words)
        try:
            mods,known=self.modality.scores(phrase)
            allowed,reason=self.modality_policy.decide(mods,known)
            if not allowed:rejection=reason;return None
            scores,lexical=backbone.model.scores(phrase,a)
        except ValueError:
            rejection="unsupported_event_structure";return None
        chosen,reason,conf,margin=self.event_policy.decide(scores,lexical)
        if chosen is None:rejection=reason;return None
        diagnostics[(a,phrase)]={"source":"learned","confidence":conf,"margin":margin,
                                  "modality_scores":mods}
        return EventAlias(chosen.predicate,a,words,chosen.effect)
    result=contract._interpret(text,arity,initial,resolver=resolve);sequence_score=None
    if result["status"]=="interpreted":
        conf=[]
        for step in result["trace"]:
            d=diagnostics.get((arity,step["event"]),{"source":"declared"})
            step["recognition"]=d
            if d["source"]=="learned":conf.append(d["confidence"])
        accept,sequence_score,reason=self.sequence_policy.decide(conf)
        if not accept:result=_abstention(reason,arity,result["initial"]);rejection=reason
    result.update(recognition_scope=scope,
                  modality_backbone_sha256=self.backbone_sha256,
                  modality_policy=self.modality_policy.to_object(),
                  learned_event_policy=self.event_policy.to_object(),
                  learned_sequence_policy=self.sequence_policy.to_object(),
                  learned_sequence_score=sequence_score,learned_rejection=rejection)
    return result
