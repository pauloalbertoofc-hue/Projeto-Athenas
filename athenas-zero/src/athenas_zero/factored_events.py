"""Conditional event heads and opt-in sequence-level abstention.

P(event | x,a) P(predicate | event,x,a) P(effect | predicate,event,x,a).
The unsupported class is 1-P(event). This is a distribution over annotated
event classes, not probability of truth. Sequence products are only scores.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, log, prod, sqrt, tanh
from random import Random

from .event_learning import (EventClass, EventNet, EventPolicy, EventSample, MAX_CLASSES,
    _active, event_classes, event_features, temporal_fingerprint)
from .semantic import MAX_FEATURES, MAX_HIDDEN, _float, _matrix, _vector
from .temporal import EventAlias, State, _abstention

EFFECTS=tuple(State)


def _layout(classes):
    """One occurrence head per arity, then predicate and conditional effect heads."""
    heads={};offset=0
    for a in sorted({c.arity for c in classes}):
        predicates=tuple(sorted({c.predicate for c in classes if c.arity==a and c.supported}))
        expected={EventClass(a,p,e) for p in predicates for e in EFFECTS}|{EventClass(a,None,None)}
        if not predicates or {c for c in classes if c.arity==a}!=expected:
            raise ValueError("Incomplete conditional event class contract")
        occ=tuple(range(offset,offset+2));offset+=2
        pred=tuple(range(offset,offset+len(predicates)));offset+=len(predicates)
        effects={}
        for p in predicates:
            effects[p]=tuple(range(offset,offset+len(EFFECTS)));offset+=len(EFFECTS)
        heads[a]=(occ,pred,predicates,effects)
    return heads,offset


def _hidden(w,b,active):
    scale=1/sqrt(len(active)) if active else 0.
    return tuple(tanh(bj+scale*sum(row[i] for i in active)) for row,bj in zip(w,b))


def _head(v,c,h,indices):
    logits=tuple(c[j]+sum(a*x for a,x in zip(v[j],h)) for j in indices)
    m=max(logits);exps=tuple(exp(z-m) for z in logits);den=fsum(exps)
    return tuple(x/den for x in exps),logits,m+log(den)


def _gradient(w,b,v,c,active,layout,target):
    h=_hidden(w,b,active);occ,pred,predicates,effects=layout[target.arity]
    parts=[(occ,int(target.supported))]
    if target.supported:
        parts.extend(((pred,predicates.index(target.predicate)),
                      (effects[target.predicate],EFFECTS.index(target.effect))))
    dz={};loss=0.
    for indices,index in parts:
        p,z,lse=_head(v,c,h,indices)
        loss+=lse-z[index]
        for i,j in enumerate(indices):dz[j]=p[i]-(i==index)
    dh=tuple((1-x*x)*sum(v[j][i]*d for j,d in dz.items()) for i,x in enumerate(h))
    return loss,h,dz,dh


@dataclass(frozen=True,slots=True)
class FactoredEventNet:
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
                or not all(isinstance(x,EventClass) for x in self.classes) or len(set(self.classes))!=len(self.classes)):
            raise ValueError("Invalid conditional classes")
        _,k=_layout(self.classes)
        if not isinstance(self.b,(list,tuple)) or not 1<=len(self.b)<=MAX_HIDDEN:
            raise ValueError("Invalid hidden width")
        h=len(self.b)
        for name,val in (("w",_matrix(self.w,h,len(self.features))),("b",_vector(self.b,h)),
                         ("v",_matrix(self.v,k,h)),("c",_vector(self.c,k))):
            object.__setattr__(self,name,val)

    @classmethod
    def initialized(cls,features,classes,*,width,seed):
        if (type(width) is not int or not 1<=width<=MAX_HIDDEN or type(seed) is not int
                or not isinstance(features,tuple) or not 1<=len(features)<=MAX_FEATURES
                or not isinstance(classes,tuple) or not 2<=len(classes)<=MAX_CLASSES
                or not all(isinstance(q,EventClass) for q in classes)):
            raise ValueError("Invalid initialization")
        _,k=_layout(classes);rng=Random(seed)
        def matrix(r,c):
            bound=sqrt(6/(r+c))
            return tuple(tuple(rng.uniform(-bound,bound) for _ in range(c)) for _ in range(r))
        return cls(features,classes,matrix(width,len(features)),(0.,)*width,matrix(k,width),(0.,)*k)

    @property
    def parameter_count(self):
        return len(self.b)*(len(self.features)+1)+len(self.c)*(len(self.b)+1)

    def factors(self,text,arity):
        active=_active(text,arity,{x:i for i,x in enumerate(self.features)})
        layout,_=_layout(self.classes)
        if arity not in layout:raise ValueError("Unsupported arity")
        occ,pred,predicates,effects=layout[arity]
        h=_hidden(self.w,self.b,active)
        o,_,_=_head(self.v,self.c,h,occ);p,_,_=_head(self.v,self.c,h,pred)
        e={name:dict(zip(EFFECTS,_head(self.v,self.c,h,effects[name])[0])) for name in predicates}
        lexical=any(not self.features[i].startswith("arity:") for i in active)
        return o[1],dict(zip(predicates,p)),e,lexical

    def scores(self,text,arity):
        o,p,e,lexical=self.factors(text,arity)
        return tuple((q,o*p[q.predicate]*e[q.predicate][q.effect] if q.supported else 1-o)
                     for q in self.classes if q.arity==arity),lexical

    def to_object(self):
        return {"schema":1,"kind":"factored_event_mlp","features":list(self.features),
                "classes":[x.to_object() for x in self.classes],"w":[list(r) for r in self.w],
                "b":list(self.b),"v":[list(r) for r in self.v],"c":list(self.c)}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","features","classes","w","b","v","c"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="factored_event_mlp"
                or not isinstance(obj["features"],list) or not isinstance(obj["classes"],list)):
            raise ValueError("Invalid factored event model schema")
        return cls(tuple(obj["features"]),tuple(EventClass.from_object(q) for q in obj["classes"]),
                   obj["w"],obj["b"],obj["v"],obj["c"])


def factored_loss_gradient(model,sample):
    if not isinstance(model,FactoredEventNet) or not isinstance(sample,EventSample):
        raise TypeError("Expected factored model and event sample")
    if sample.target not in model.classes:raise ValueError("Unknown class target")
    active=_active(sample.text,sample.target.arity,{x:i for i,x in enumerate(model.features)})
    loss,h,dz,dh=_gradient(model.w,model.b,model.v,model.c,active,_layout(model.classes)[0],sample.target)
    scale=1/sqrt(len(active)) if active else 0.;act=set(active)
    return loss,{"w":tuple(tuple(d*scale if i in act else 0. for i in range(len(model.features))) for d in dh),
        "b":dh,"v":tuple(tuple(dz.get(j,0.)*x for x in h) for j in range(len(model.c))),
        "c":tuple(dz.get(j,0.) for j in range(len(model.c)))}


def train_factored_events(train,validation,classes,*,width,seed,epochs=45,rate=.2):
    train=tuple(train);validation=tuple(validation);classes=tuple(classes)
    if (not train or not validation or not all(isinstance(x,EventSample) and x.target in classes for x in (*train,*validation))
            or type(epochs) is not int or not 1<=epochs<=200 or not 0<_float(rate)<=1):
        raise ValueError("Invalid factored training data or budget")
    features=tuple(sorted(set().union(*(event_features(x.text,x.target.arity) for x in train))))
    model=FactoredEventNet.initialized(features,classes,width=width,seed=seed)
    index={x:i for i,x in enumerate(features)};layout,_=_layout(classes)
    def prepare(samples):
        return tuple((_active(x.text,x.target.arity,index),x.target) for x in samples)
    tr,va=prepare(train),prepare(validation)
    w=[list(r) for r in model.w];b=list(model.b);v=[list(r) for r in model.v];c=list(model.c)
    def evaluate(data):
        # Same negative log joint likelihood as the flat multiclass model.
        return fsum(_gradient(w,b,v,c,active,layout,target)[0] for active,target in data)/len(data)
    history=[{"epoch":0,"train_ce":evaluate(tr),"validation_ce":evaluate(va)}]
    best=model;be=0;bl=history[0]["validation_ce"];rng=Random(seed+101);indices=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(indices)
        for i in indices:
            active,target=tr[i];_,h,dz,dh=_gradient(w,b,v,c,active,layout,target)
            scale=1/sqrt(len(active)) if active else 0.
            for j,d in enumerate(dh):
                b[j]-=rate*d
                for m in active:w[j][m]-=rate*scale*d
            for j,d in dz.items():
                c[j]-=rate*d
                for k,x in enumerate(h):v[j][k]-=rate*d*x
        tl,vl=evaluate(tr),evaluate(va);history.append({"epoch":epoch,"train_ce":tl,"validation_ce":vl})
        if vl<bl:
            best=FactoredEventNet(features,classes,w,b,v,c);be=epoch;bl=vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class SequencePolicy:
    minimum_product:float
    learned_abstain:bool=False

    def __post_init__(self):
        q=_float(self.minimum_product)
        if not 0<=q<=1 or type(self.learned_abstain) is not bool:
            raise ValueError("Invalid sequence policy")
        object.__setattr__(self,"minimum_product",q)

    def to_object(self):
        return {"minimum_product":self.minimum_product,"learned_abstain":self.learned_abstain}

    @classmethod
    def from_object(cls,obj):
        if not isinstance(obj,dict) or set(obj)!={"minimum_product","learned_abstain"}:
            raise ValueError("Invalid sequence policy schema")
        return cls(obj["minimum_product"],obj["learned_abstain"])

    def decide(self,confidence_values):
        values=tuple(_float(x) for x in confidence_values)
        if any(not 0<=x<=1 for x in values):raise ValueError("Invalid event confidence")
        score=prod(values)
        # Known aliases remain available even under fallback.
        if not values:return True,score,None
        if self.learned_abstain:return False,score,"sequence_policy_learned_abstain"
        if score<self.minimum_product:return False,score,"sequence_score_below_threshold"
        return True,score,None


@dataclass(frozen=True,slots=True)
class ConditionalEvents:
    model:EventNet|FactoredEventNet
    event_policy:EventPolicy
    sequence_policy:SequencePolicy
    contract_sha256:str

    def __post_init__(self):
        if (not isinstance(self.model,(EventNet,FactoredEventNet)) or not isinstance(self.event_policy,EventPolicy)
                or not isinstance(self.sequence_policy,SequencePolicy) or not isinstance(self.contract_sha256,str)
                or len(self.contract_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.contract_sha256)):
            raise ValueError("Invalid conditional event checkpoint")

    def to_object(self):
        return {"schema":1,"kind":"conditional_temporal_events","model":self.model.to_object(),
                "event_policy":self.event_policy.to_object(),"sequence_policy":self.sequence_policy.to_object(),
                "contract_sha256":self.contract_sha256}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","model","event_policy","sequence_policy","contract_sha256"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="conditional_temporal_events"
                or not isinstance(obj["model"],dict)):
            raise ValueError("Invalid conditional temporal schema")
        kind=obj["model"].get("kind")
        if kind=="event_softmax_mlp":model=EventNet.from_object(obj["model"])
        elif kind=="factored_event_mlp":model=FactoredEventNet.from_object(obj["model"])
        else:raise ValueError("Unsupported conditional event model")
        return cls(model,EventPolicy.from_object(obj["event_policy"]),SequencePolicy.from_object(obj["sequence_policy"]),obj["contract_sha256"])

    def interpret(self,contract,text,arity,initial=None):
        if temporal_fingerprint(contract)!=self.contract_sha256 or self.model.classes!=event_classes(contract):
            raise ValueError("Temporal contract fingerprint/classes mismatch")
        diagnostics={};rejection=None
        def resolve(words,a):
            nonlocal rejection
            phrase=" ".join(words)
            try:scores,lexical=self.model.scores(phrase,a)
            except ValueError:
                rejection="unsupported_event_structure";return None
            chosen,reason,confidence,margin=self.event_policy.decide(scores,lexical)
            if chosen is None:rejection=reason;return None
            detail={"source":"learned","confidence":confidence,"margin":margin}
            if isinstance(self.model,FactoredEventNet):
                o,p,e,_=self.model.factors(phrase,a)
                detail.update(occurrence_score=o,predicate_score=p[chosen.predicate],
                              effect_score=e[chosen.predicate][chosen.effect])
            diagnostics[(a,phrase)]=detail
            return EventAlias(chosen.predicate,a,words,chosen.effect)
        result=contract._interpret(text,arity,initial,resolver=resolve);sequence_score=None
        if result["status"]=="interpreted":
            confidences=[]
            for step in result["trace"]:
                d=diagnostics.get((arity,step["event"]),{"source":"declared"})
                step["recognition"]=d
                if d["source"]=="learned":confidences.append(d["confidence"])
            accepted,sequence_score,reason=self.sequence_policy.decide(confidences)
            if not accepted:
                result=_abstention(reason,arity,result["initial"])
                rejection=reason
        result.update(recognition_scope="experimental_factored_event_suggestions_only",
                      learned_contract_sha256=self.contract_sha256,
                      learned_event_policy=self.event_policy.to_object(),learned_sequence_policy=self.sequence_policy.to_object(),
                      learned_sequence_score=sequence_score,learned_rejection=rejection)
        return result
