"""Own sparse softmax event recognizer, and opt-in temporal composition.

Classify a single bounded event as (predicate, effect) or unsupported;
never learn the final state directly. Structural scope and chronological
order stay in the frozen temporal interpreter. No execution or facts.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, log, sqrt, tanh
from random import Random

from .portuguese import _digest, _words
from .semantic import MAX_FEATURES, MAX_HIDDEN, SemanticLabel, _float, _matrix, _vector, feature_keys
from .temporal import EventAlias, State, TemporalContract, _RESERVED

MAX_CLASSES=50


def event_words(text):
    if not isinstance(text,str) or not 1<=len(text)<=100:
        raise ValueError("Invalid single event length")
    words=_words(text)
    if len(words)>8 or any(x in _RESERVED or x=="e" for x in words):
        raise ValueError("Event must be one bounded segment without scope markers")
    return words


def event_features(text,arity):
    event_words(text)
    return feature_keys(text,arity,mode="ordered")


@dataclass(frozen=True,slots=True)
class EventClass:
    arity:int
    predicate:str|None
    effect:State|None

    def __post_init__(self):
        if type(self.arity) is not int or self.arity not in (1,2):
            raise ValueError("Invalid event arity")
        if self.predicate is None:
            if self.effect is not None:raise ValueError("Unsupported class has no effect")
        else:
            SemanticLabel(self.predicate,self.arity)
            if not isinstance(self.effect,State):raise ValueError("Invalid event effect")

    @property
    def supported(self):return self.predicate is not None

    def to_object(self):
        return {"arity":self.arity,"predicate":self.predicate,"effect":self.effect.value if self.effect is not None else None}

    @classmethod
    def from_object(cls,obj):
        if not isinstance(obj,dict) or set(obj)!={"arity","predicate","effect"}:
            raise ValueError("Invalid event class schema")
        v=obj["effect"]
        if v is not None and not isinstance(v,str):raise ValueError("Invalid effect")
        return cls(obj["arity"],obj["predicate"],State(v) if v is not None else None)


def event_classes(contract):
    if not isinstance(contract,TemporalContract):raise TypeError("Expected temporal contract")
    classes=[]
    for a in sorted({r.arity for r in contract.labels}):
        classes.extend(EventClass(a,l.predicate,e) for l in sorted(contract.labels,key=lambda q:q.predicate)
                       if l.arity==a for e in State)
        classes.append(EventClass(a,None,None))
    return tuple(classes)


@dataclass(frozen=True,slots=True)
class EventSample:
    text:str
    target:EventClass

    def __post_init__(self):
        if not isinstance(self.target,EventClass):raise ValueError("Invalid target")
        event_features(self.text,self.target.arity)


def _active(text,arity,index):
    return tuple(sorted(index[x] for x in event_features(text,arity) if x in index))


def _forward(w,b,v,c,active,eligible):
    scale=1/sqrt(len(active)) if active else 0.
    h=tuple(tanh(bj+scale*sum(row[i] for i in active)) for row,bj in zip(w,b))
    z=tuple(c[j]+sum(a*x for a,x in zip(v[j],h)) for j in eligible)
    m=max(z);exps=tuple(exp(x-m) for x in z);den=fsum(exps)
    return h,z,tuple(x/den for x in exps),m+log(den)


def _gradient(w,b,v,c,active,eligible,target):
    h,z,p,lse=_forward(w,b,v,c,active,eligible)
    ix=eligible.index(target)
    dz=tuple(q-(i==ix) for i,q in enumerate(p))
    dh=tuple((1-h[k]*h[k])*sum(v[j][k]*d for j,d in zip(eligible,dz)) for k in range(len(h)))
    return lse-z[ix],h,dz,dh


@dataclass(frozen=True,slots=True)
class EventNet:
    features:tuple[str,...]
    classes:tuple[EventClass,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    v:tuple[tuple[float,...],...]
    c:tuple[float,...]

    def __post_init__(self):
        if (not isinstance(self.features,tuple) or not 1<=len(self.features)<=MAX_FEATURES
                or not all(isinstance(x,str) and 1<=len(x)<=107 for x in self.features)
                or tuple(sorted(set(self.features)))!=self.features):
            raise ValueError("Invalid event vocabulary")
        if (not isinstance(self.classes,tuple) or not 2<=len(self.classes)<=MAX_CLASSES
                or not all(isinstance(x,EventClass) for x in self.classes)
                or len(set(self.classes))!=len(self.classes)):
            raise ValueError("Invalid event classes")
        for a in {q.arity for q in self.classes}:
            eligible=[q for q in self.classes if q.arity==a]
            if not any(q.supported for q in eligible) or EventClass(a,None,None) not in eligible:
                raise ValueError("Each arity needs supported and unsupported classes")
        if not isinstance(self.b,(tuple,list)) or not 1<=len(self.b)<=MAX_HIDDEN:
            raise ValueError("Invalid hidden width")
        h=len(self.b);d=len(self.features);k=len(self.classes)
        for name,value in (("w",_matrix(self.w,h,d)),("b",_vector(self.b,h)),
                           ("v",_matrix(self.v,k,h)),("c",_vector(self.c,k))):
            object.__setattr__(self,name,value)

    @classmethod
    def initialized(cls,features,classes,*,width,seed):
        if (type(width) is not int or not 1<=width<=MAX_HIDDEN or type(seed) is not int
                or not isinstance(features,tuple) or not 1<=len(features)<=MAX_FEATURES
                or not isinstance(classes,tuple) or not 2<=len(classes)<=MAX_CLASSES):
            raise ValueError("Invalid initialization")
        rng=Random(seed)
        def matrix(r,c):
            bound=sqrt(6/(r+c))
            return tuple(tuple(rng.uniform(-bound,bound) for _ in range(c)) for _ in range(r))
        return cls(features,classes,matrix(width,len(features)),(0.,)*width,
                   matrix(len(classes),width),(0.,)*len(classes))

    @property
    def parameter_count(self):
        return len(self.b)*(len(self.features)+1)+len(self.classes)*(len(self.b)+1)

    def scores(self,text,arity):
        active=_active(text,arity,{x:i for i,x in enumerate(self.features)})
        eligible=tuple(i for i,c in enumerate(self.classes) if c.arity==arity)
        if not eligible:raise ValueError("No classes for arity")
        _,_,p,_=_forward(self.w,self.b,self.v,self.c,active,eligible)
        lexical=any(not self.features[i].startswith("arity:") for i in active)
        return tuple((self.classes[i],v) for i,v in zip(eligible,p)),lexical

    def to_object(self):
        return {"schema":1,"kind":"event_softmax_mlp","features":list(self.features),
                "classes":[x.to_object() for x in self.classes],"w":[list(r) for r in self.w],
                "b":list(self.b),"v":[list(r) for r in self.v],"c":list(self.c)}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","features","classes","w","b","v","c"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="event_softmax_mlp"
                or not isinstance(obj["features"],list) or not isinstance(obj["classes"],list)):
            raise ValueError("Invalid event network schema")
        return cls(tuple(obj["features"]),tuple(EventClass.from_object(x) for x in obj["classes"]),
                   obj["w"],obj["b"],obj["v"],obj["c"])


def event_loss_gradient(model,sample):
    if not isinstance(model,EventNet) or not isinstance(sample,EventSample):
        raise TypeError("Expected event model and sample")
    active=_active(sample.text,sample.target.arity,{x:i for i,x in enumerate(model.features)})
    eligible=tuple(i for i,q in enumerate(model.classes) if q.arity==sample.target.arity)
    target=model.classes.index(sample.target)
    loss,h,dz,dh=_gradient(model.w,model.b,model.v,model.c,active,eligible,target)
    scale=1/sqrt(len(active)) if active else 0.;act=set(active)
    dw=tuple(tuple(d*scale if i in act else 0. for i in range(len(model.features))) for d in dh)
    zd=dict(zip(eligible,dz))
    dv=tuple(tuple(zd.get(j,0.)*x for x in h) for j in range(len(model.classes)))
    return loss,{"w":dw,"b":dh,"v":dv,"c":tuple(zd.get(j,0.) for j in range(len(model.classes)))}


def train_events(train,validation,classes,*,width,seed,epochs=40,rate=.2):
    train=tuple(train);validation=tuple(validation);classes=tuple(classes)
    if (not train or not validation or not all(isinstance(x,EventSample) for x in (*train,*validation))
            or type(epochs) is not int or not 1<=epochs<=200 or not 0<_float(rate)<=1):
        raise ValueError("Invalid training data or budget")
    features=tuple(sorted(set().union(*(event_features(x.text,x.target.arity) for x in train))))
    model=EventNet.initialized(features,classes,width=width,seed=seed)
    index={x:i for i,x in enumerate(features)}
    def prepare(samples):
        return tuple((_active(x.text,x.target.arity,index),
                      tuple(i for i,q in enumerate(classes) if q.arity==x.target.arity),
                      classes.index(x.target)) for x in samples)
    tr,va=prepare(train),prepare(validation)
    w=[list(r) for r in model.w];b=list(model.b);v=[list(r) for r in model.v];c=list(model.c)
    def evaluate(data):
        losses=[]
        for active,eligible,target in data:
            _,z,_,lse=_forward(w,b,v,c,active,eligible)
            losses.append(lse-z[eligible.index(target)])
        return fsum(losses)/len(losses)
    history=[{"epoch":0,"train_ce":evaluate(tr),"validation_ce":evaluate(va)}]
    best=model;be=0;bl=history[0]["validation_ce"]
    rng=Random(seed+101);indices=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(indices)
        for i in indices:
            active,eligible,target=tr[i]
            _,h,dz,dh=_gradient(w,b,v,c,active,eligible,target)
            scale=1/sqrt(len(active)) if active else 0.
            for j,d in enumerate(dh):
                b[j]-=rate*d
                for m in active:w[j][m]-=rate*scale*d
            for j,d in zip(eligible,dz):
                c[j]-=rate*d
                for k,x in enumerate(h):v[j][k]-=rate*d*x
        tl,vl=evaluate(tr),evaluate(va);history.append({"epoch":epoch,"train_ce":tl,"validation_ce":vl})
        if vl<bl:
            best=EventNet(features,classes,w,b,v,c);be=epoch;bl=vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class EventPolicy:
    confidence:float
    margin:float
    always_abstain:bool=False

    def __post_init__(self):
        a,b=_float(self.confidence),_float(self.margin)
        if not 0<=a<=1 or not 0<=b<=1 or type(self.always_abstain) is not bool:
            raise ValueError("Invalid confidence/margin policy")
        object.__setattr__(self,"confidence",a);object.__setattr__(self,"margin",b)

    def decide(self,scores,lexical):
        if type(lexical) is not bool:raise ValueError("Invalid lexical flag")
        scores=tuple(scores)
        if (len(scores)<2 or not all(isinstance(k,EventClass) and 0<=_float(v)<=1 for k,v in scores)
                or len({k for k,_ in scores})!=len(scores) or len({k.arity for k,_ in scores})!=1
                or abs(fsum(v for _,v in scores)-1)>1e-6):
            raise ValueError("Invalid class scores")
        ranked=sorted(scores,key=lambda x:-x[1]);top,conf=ranked[0];margin=conf-ranked[1][1]
        reason=None
        if not lexical:reason="no_known_lexical_feature"
        elif self.always_abstain:reason="policy_always_abstain"
        elif not top.supported:reason="unsupported_class"
        elif conf<self.confidence or margin<=0 or margin<self.margin:reason="insufficient_confidence_or_margin"
        return (None if reason else top),reason,conf,margin

    def to_object(self):
        return {"confidence":self.confidence,"margin":self.margin,"always_abstain":self.always_abstain}

    @classmethod
    def from_object(cls,obj):
        if not isinstance(obj,dict) or set(obj)!={"confidence","margin","always_abstain"}:
            raise ValueError("Invalid event policy schema")
        return cls(obj["confidence"],obj["margin"],obj["always_abstain"])


def temporal_fingerprint(contract):
    if not isinstance(contract,TemporalContract):raise TypeError("Expected temporal contract")
    return _digest(contract.to_object())


@dataclass(frozen=True,slots=True)
class LearnedEvents:
    model:EventNet
    policy:EventPolicy
    contract_sha256:str

    def __post_init__(self):
        if (not isinstance(self.model,EventNet) or not isinstance(self.policy,EventPolicy)
                or not isinstance(self.contract_sha256,str) or len(self.contract_sha256)!=64
                or any(c not in "0123456789abcdef" for c in self.contract_sha256)):
            raise ValueError("Invalid learned event checkpoint")

    def to_object(self):
        return {"schema":1,"kind":"learned_temporal_events","model":self.model.to_object(),
                "policy":self.policy.to_object(),"contract_sha256":self.contract_sha256}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","model","policy","contract_sha256"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="learned_temporal_events"):
            raise ValueError("Invalid learned temporal schema")
        return cls(EventNet.from_object(obj["model"]),EventPolicy.from_object(obj["policy"]),obj["contract_sha256"])

    def interpret(self,contract,text,arity,initial=None):
        if temporal_fingerprint(contract)!=self.contract_sha256 or self.model.classes!=event_classes(contract):
            raise ValueError("Temporal contract fingerprint/classes mismatch")
        diagnostics={};rejection=None
        def resolve(key,a):
            nonlocal rejection
            phrase=" ".join(key)
            try:scores,lexical=self.model.scores(phrase,a)
            except ValueError:
                rejection="unsupported_event_structure";return None
            chosen,reason,confidence,margin=self.policy.decide(scores,lexical)
            if chosen is None:
                rejection=reason;return None
            diagnostics[(a,phrase)]={"source":"learned","confidence":confidence,"margin":margin}
            return EventAlias(chosen.predicate,a,key,chosen.effect)
        result=contract._interpret(text,arity,initial,resolver=resolve)
        # Preserve atomicity. Never report partial recognized events on failure.
        for step in result["trace"]:
            step["recognition"]=diagnostics.get((arity,step["event"]),{"source":"declared"})
        result["recognition_scope"]="experimental_learned_event_suggestions_only"
        result["learned_contract_sha256"]=self.contract_sha256
        result["learned_policy"]=self.policy.to_object()
        result["learned_rejection"]=rejection
        return result
