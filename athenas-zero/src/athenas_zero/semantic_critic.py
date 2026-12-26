"""Own recurrent semantic critic and conservative agreement gate.

A critic checks phrase–predicate compatibility, not truth. Separate weights
and training objective do not imply statistical independence. A disagreement
can only remove the entire proposal, never invent or execute a new query.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, log1p, sqrt, tanh
from random import Random

from .portuguese import _digest
from .semantic import (MAX_FEATURES, MAX_HIDDEN, MAX_LABELS, MAX_PHRASE,
    SemanticLabel, SemanticSample, _float, _matrix, _vector, _sigmoid, phrase_words)
from .robust_semantic import RejectBand, SelectiveSemanticModel


def token_features(word):
    padded="^"+word+"$"
    return frozenset({"w:"+word}|{"c:"+padded[i:i+3] for i in range(len(padded)-2)})


def critic_vocabulary(samples):
    return tuple(sorted(set().union(*(token_features(w) for x in samples for w in phrase_words(x.phrase)))))


def _encode(phrase,features,order):
    words=phrase_words(phrase)
    if order=="sorted":words=tuple(sorted(words))
    index={f:i for i,f in enumerate(features)}
    return tuple(tuple(sorted(index[k] for k in token_features(word) if k in index)) for word in words)


def _forward(w,u,b,v,c,encoded):
    width=len(b);previous=(0.,)*width;states=[previous]
    for active in encoded:
        scale=1/sqrt(len(active)) if active else 0.
        h=tuple(tanh(bj+scale*sum(row[i] for i in active)+sum(a*x for a,x in zip(rec,previous)))
                for row,rec,bj in zip(w,u,b))
        states.append(h);previous=h
    n=len(encoded)
    pooled=tuple(sum(h[j] for h in states[1:])/n for j in range(width))
    readout=states[-1]+pooled
    z=tuple(sum(a*x for a,x in zip(row,readout))+bj for row,bj in zip(v,c))
    return states,readout,z


def _loss(z,target):
    eligible=[(a,b) for a,b in zip(z,target) if b is not None]
    if not eligible:raise ValueError("No eligible labels")
    return fsum(max(a,0)-b*a+log1p(exp(-abs(a))) for a,b in eligible)/len(eligible)


def _target(sample,labels):
    allowed={l.predicate for l in labels if l.arity==sample.arity}
    if not allowed or not set(sample.labels)<=allowed:
        raise ValueError("Invalid critic targets for arity")
    return tuple(float(l.predicate in sample.labels) if l.arity==sample.arity else None for l in labels)


def _gradient(w,u,b,v,c,encoded,target):
    """BPTT; sparse input gradient and dense recurrent/readout gradients."""
    states,readout,z=_forward(w,u,b,v,c,encoded)
    width=len(b);n=len(encoded);k=sum(y is not None for y in target)
    dz=tuple((_sigmoid(a)-y)/k if y is not None else 0. for a,y in zip(z,target))
    dv=[[d*x for x in readout] for d in dz];dc=list(dz)
    dr=[sum(row[i]*d for row,d in zip(v,dz)) for i in range(2*width)]
    dw=[{} for _ in b];du=[[0.]*width for _ in b];db=[0.]*width
    future=[0.]*width
    for t in range(n-1,-1,-1):
        h=states[t+1];previous=states[t]
        d=[(future[j]+dr[width+j]/n+(dr[j] if t==n-1 else 0.))*(1-h[j]*h[j])
            for j in range(width)]
        active=encoded[t];scale=1/sqrt(len(active)) if active else 0.
        for j,dj in enumerate(d):
            db[j]+=dj
            for i in active:dw[j][i]=dw[j].get(i,0.)+dj*scale
            for i,x in enumerate(previous):du[j][i]+=dj*x
        future=[sum(u[j][i]*d[j] for j in range(width)) for i in range(width)]
    return _loss(z,target),(dw,du,db,dv,dc)


@dataclass(frozen=True,slots=True)
class RecurrentCritic:
    features:tuple[str,...]
    labels:tuple[SemanticLabel,...]
    order:str
    w:tuple[tuple[float,...],...]
    u:tuple[tuple[float,...],...]
    b:tuple[float,...]
    v:tuple[tuple[float,...],...]
    c:tuple[float,...]

    def __post_init__(self):
        if self.order not in ("sequence","sorted"):raise ValueError("Invalid critic order")
        if (not isinstance(self.features,tuple) or not 1<=len(self.features)<=MAX_FEATURES
                or not all(isinstance(x,str) and 1<=len(x)<=MAX_PHRASE+2 and x.startswith(("w:","c:")) for x in self.features)
                or tuple(sorted(set(self.features)))!=self.features):
            raise ValueError("Invalid critic vocabulary")
        if (not isinstance(self.labels,tuple) or not 1<=len(self.labels)<=MAX_LABELS
                or not all(isinstance(l,SemanticLabel) for l in self.labels)
                or len({l.predicate for l in self.labels})!=len(self.labels)):
            raise ValueError("Invalid critic labels")
        if not isinstance(self.b,(tuple,list)) or not 1<=len(self.b)<=MAX_HIDDEN:
            raise ValueError("Invalid hidden width")
        h=len(self.b);d=len(self.features);k=len(self.labels)
        for name,val in (("w",_matrix(self.w,h,d)),("u",_matrix(self.u,h,h)),("b",_vector(self.b,h)),
                         ("v",_matrix(self.v,k,2*h)),("c",_vector(self.c,k))):
            object.__setattr__(self,name,val)

    @classmethod
    def initialized(cls,features,labels,*,order,width,seed):
        if type(width) is not int or not 1<=width<=MAX_HIDDEN or type(seed) is not int:
            raise ValueError("Invalid critic initialization")
        if not isinstance(features,tuple) or not 1<=len(features)<=MAX_FEATURES or not isinstance(labels,tuple) or not 1<=len(labels)<=MAX_LABELS:
            raise ValueError("Invalid critic dimensions")
        rng=Random(seed)
        def matrix(r,c):
            bound=sqrt(6/(r+c))
            return tuple(tuple(rng.uniform(-bound,bound) for _ in range(c)) for _ in range(r))
        d=len(features);k=len(labels)
        return cls(features,labels,order,matrix(width,d),matrix(width,width),(0.,)*width,
                   matrix(k,2*width),(0.,)*k)

    @property
    def parameter_count(self):
        h=len(self.b);return h*len(self.features)+h*h+h+len(self.labels)*(2*h+1)

    def encode(self,phrase):
        return _encode(phrase,self.features,self.order)

    def scores(self,phrase,arity):
        if type(arity) is not int or arity not in (1,2):raise ValueError("Invalid arity")
        encoded=self.encode(phrase)
        _,_,z=_forward(self.w,self.u,self.b,self.v,self.c,encoded)
        return tuple((l.predicate,_sigmoid(a)) for l,a in zip(self.labels,z) if l.arity==arity),any(encoded)

    def to_object(self):
        return {"schema":1,"kind":"recurrent_relation_critic","features":list(self.features),
            "labels":[{"predicate":l.predicate,"arity":l.arity} for l in self.labels],"order":self.order,
            "w":[list(a) for a in self.w],"u":[list(a) for a in self.u],"b":list(self.b),
            "v":[list(a) for a in self.v],"c":list(self.c)}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","features","labels","order","w","u","b","v","c"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="recurrent_relation_critic"
                or not isinstance(obj["features"],list) or not isinstance(obj["labels"],list)):
            raise ValueError("Invalid critic schema")
        labels=[]
        for row in obj["labels"]:
            if not isinstance(row,dict) or set(row)!={"predicate","arity"}:raise ValueError("Invalid label schema")
            labels.append(SemanticLabel(row["predicate"],row["arity"]))
        return cls(tuple(obj["features"]),tuple(labels),obj["order"],obj["w"],obj["u"],obj["b"],obj["v"],obj["c"])


def critic_loss_gradient(model,sample):
    loss,(dw,du,db,dv,dc)=_gradient(model.w,model.u,model.b,model.v,model.c,model.encode(sample.phrase),_target(sample,model.labels))
    return loss,{"w":tuple(tuple(row.get(i,0.) for i in range(len(model.features))) for row in dw),
                 "u":tuple(tuple(r) for r in du),"b":tuple(db),"v":tuple(tuple(r) for r in dv),"c":tuple(dc)}


def train_critic(train,validation,labels,*,order,width,seed,epochs=40,rate=.10,clip=5.):
    if type(epochs) is not int or not 1<=epochs<=200 or not 0<_float(rate)<=1 or not 0<_float(clip)<=100:
        raise ValueError("Invalid critic training budget")
    train=tuple(train);validation=tuple(validation);labels=tuple(labels)
    if not train or not validation or not all(isinstance(x,SemanticSample) for x in (*train,*validation)):
        raise ValueError("Expected nonempty semantic datasets")
    initial=RecurrentCritic.initialized(critic_vocabulary(train),labels,order=order,width=width,seed=seed)
    def prepare(samples):
        return tuple((initial.encode(x.phrase),_target(x,labels)) for x in samples)
    tr,va=prepare(train),prepare(validation)
    w=[list(r) for r in initial.w];u=[list(r) for r in initial.u];b=list(initial.b)
    v=[list(r) for r in initial.v];c=list(initial.c)
    def evaluate(data):
        return fsum(_loss(_forward(w,u,b,v,c,e)[2],y) for e,y in data)/len(data)
    def snapshot():return RecurrentCritic(initial.features,labels,order,w,u,b,v,c)
    history=[{"epoch":0,"train_bce":evaluate(tr),"validation_bce":evaluate(va)}]
    best=initial;best_epoch=0;best_loss=history[0]["validation_bce"]
    rng=Random(seed+101);indices=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(indices)
        for i in indices:
            encoded,target=tr[i];_,(dw,du,db,dv,dc)=_gradient(w,u,b,v,c,encoded,target)
            norm=sqrt(fsum(d*d for row in dw for d in row.values())+
                      fsum(d*d for row in (*du,*dv) for d in row)+fsum(d*d for d in (*db,*dc)))
            step=rate*min(1.,clip/norm) if norm else rate
            for j,row in enumerate(dw):
                for q,d in row.items():w[j][q]-=step*d
            for j,row in enumerate(du):
                for q,d in enumerate(row):u[j][q]-=step*d
                b[j]-=step*db[j]
            for j,row in enumerate(dv):
                for q,d in enumerate(row):v[j][q]-=step*d
                c[j]-=step*dc[j]
        tl,vl=evaluate(tr),evaluate(va)
        history.append({"epoch":epoch,"train_bce":tl,"validation_bce":vl})
        if vl<best_loss:
            best=snapshot();best_epoch=epoch;best_loss=vl
    return best,best_epoch,tuple(history)


def review_labels(proposed,scores,lexical,policy):
    """Only a complete set agreement is eligible; never add/remove one label."""
    if not isinstance(policy,RejectBand):raise TypeError("Expected reject policy")
    proposed=frozenset(proposed)
    if not proposed:return frozenset(),"proposer_abstained"
    critic,reason=policy.decide(scores,lexical)
    if critic!=proposed:
        return frozenset(),("critic_"+reason if reason else "critic_set_disagreement")
    return proposed,None


def proposer_fingerprint(proposer):
    if not isinstance(proposer,SelectiveSemanticModel):raise TypeError("Expected selective proposer")
    return _digest(proposer.to_object())


@dataclass(frozen=True,slots=True)
class SemanticReview:
    critic:RecurrentCritic
    policy:RejectBand
    proposer_sha256:str

    def __post_init__(self):
        if not isinstance(self.critic,RecurrentCritic) or not isinstance(self.policy,RejectBand):
            raise ValueError("Invalid review components")
        if (not isinstance(self.proposer_sha256,str) or len(self.proposer_sha256)!=64
                or any(c not in "0123456789abcdef" for c in self.proposer_sha256)):
            raise ValueError("Invalid proposer fingerprint")

    def to_object(self):
        return {"schema":1,"kind":"semantic_review","critic":self.critic.to_object(),
                "policy":self.policy.to_object(),"proposer_sha256":self.proposer_sha256}

    @classmethod
    def from_object(cls,obj):
        if (not isinstance(obj,dict) or set(obj)!={"schema","kind","critic","policy","proposer_sha256"}
                or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="semantic_review"):
            raise ValueError("Invalid semantic review checkpoint")
        return cls(RecurrentCritic.from_object(obj["critic"]),RejectBand.from_object(obj["policy"]),obj["proposer_sha256"])

    def review(self,proposer,lexicon,subject,phrase,object_=None,*,negative=False):
        if proposer_fingerprint(proposer)!=self.proposer_sha256:
            raise ValueError("Proposer fingerprint does not match reviewed protocol")
        if set(proposer.model.labels)!=set(self.critic.labels):
            raise ValueError("Critic/proposer label contracts differ")
        payload=proposer.propose(lexicon,subject,phrase,object_,negative=negative)
        arity=1 if object_ is None else 2
        predicted=proposer.predict(phrase,arity)
        scores,lexical=self.critic.scores(phrase,arity)
        reviewed,reason=review_labels(predicted,scores,lexical,self.policy)
        if payload["status"]!="proposed":
            reviewed=frozenset();reason="grounding_or_proposer_abstained"
        elif {q["predicate"] for q in payload["candidates"]}!=predicted:
            reviewed=frozenset();reason="grounding_incomplete_label_set"
        payload["review"]={"proposer_sha256":self.proposer_sha256,"proposed_predicates":sorted(predicted),
            "critic_order":self.critic.order,"critic_scores":[{"predicate":p,"score":s} for p,s in scores],
            "critic_policy":self.policy.to_object(),"status":"agreement" if reviewed else "abstained","reason":reason}
        if not reviewed:
            payload.update(status="abstained",reason=reason,candidates=[])
        return payload
