"""E-020: full-segment modality features and learned token attention pooling.

Original implementations, standard library only. Attention is a readout,
not contextual self-attention or proof of linguistic scope.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import exp, fsum, log, sqrt, tanh
from random import Random

from .event_learning import EventPolicy, event_words
from .factored_events import SequencePolicy
from .modality import (MODALITIES, ModalitySample, ModalityPolicy,
    interpret_modal_review)
from .semantic import _float, _matrix, _vector

LINEAR_MODES=("prefix","global","relative")
MAX_SCOPE_FEATURES=8192
MAX_SCOPE_WIDTH=16


def _lexical(word):
    p="^"+word+"$"
    return {"w:"+word}|{"c:"+p[j:j+n] for n in (2,3,4) for j in range(len(p)-n+1)}


def _position(i,n):
    return "first" if i==0 else ("last" if i==n-1 else "middle")


def scope_features(text,mode):
    """Same word/character indicators in prefix and global; relative adds buckets."""
    if mode not in LINEAR_MODES:raise ValueError("Invalid scope feature mode")
    words=event_words(text)
    if mode=="prefix":words=words[:3]
    keys=set()
    for i,word in enumerate(words):
        lexical=_lexical(word);keys.update(lexical)
        if mode=="relative":
            bucket=_position(i,len(words))
            # Relative word and trigram features, alongside unpositioned features.
            keys.update("r:"+bucket+":"+k for k in lexical if k.startswith("w:") or len(k)==5)
    return frozenset(keys)


def token_features(text):
    """Ordered token-local features; neighbors and relative location, no marker list."""
    words=event_words(text);result=[]
    for i,word in enumerate(words):
        k=_lexical(word);k.add("pos:"+_position(i,len(words)))
        if i:k.add("prev:"+words[i-1]+" "+word)
        if i+1<len(words):k.add("next:"+word+" "+words[i+1])
        result.append(frozenset(k))
    return tuple(result)


def _vocabulary(features):
    if (not isinstance(features,tuple) or not 1<=len(features)<=MAX_SCOPE_FEATURES
        or not all(isinstance(k,str) and 1<=len(k)<=120 for k in features)
        or tuple(sorted(set(features)))!=features):
        raise ValueError("Invalid scope vocabulary")


def _softmax(z):
    m=max(z);ex=tuple(exp(x-m) for x in z);den=fsum(ex)
    return tuple(x/den for x in ex),m+log(den)


def _indices(keys,index):
    return tuple(sorted(index[k] for k in keys if k in index))


def _linear_forward(w,b,a):
    scale=1/sqrt(len(a)) if a else 0.
    z=tuple(bi+scale*fsum(row[j] for j in a) for row,bi in zip(w,b))
    p,lse=_softmax(z);return p,z,lse


@dataclass(frozen=True,slots=True)
class ScopeLinear:
    mode:str
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]

    def __post_init__(self):
        if self.mode not in LINEAR_MODES:raise ValueError("Invalid scope linear mode")
        _vocabulary(self.features)
        object.__setattr__(self,"w",_matrix(self.w,4,len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,4))

    @property
    def parameter_count(self):return 4*(len(self.features)+1)

    def scores(self,text):
        a=_indices(scope_features(text,self.mode),{k:i for i,k in enumerate(self.features)})
        p,_,_=_linear_forward(self.w,self.b,a);return dict(zip(MODALITIES,p)),bool(a)

    def to_object(self):
        return {"schema":1,"kind":"scope_linear_softmax","mode":self.mode,
                "features":list(self.features),"w":[list(r) for r in self.w],"b":list(self.b)}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","b"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="scope_linear_softmax"
            or not isinstance(o["features"],list)):raise ValueError("Invalid scope linear schema")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["b"])


def _attention_forward(w,b,q,v,c,active):
    """Token encodings, learned scalar attention and pooled classifier."""
    h=tuple(tuple(tanh(bi+(fsum(row[j] for j in a)/sqrt(len(a)) if a else 0.))
                  for row,bi in zip(w,b)) for a in active)
    scale=1/sqrt(len(q))
    scores=tuple(scale*fsum(x*y for x,y in zip(q,hi)) for hi in h)
    alpha,_=_softmax(scores)
    u=tuple(fsum(a*hi[j] for a,hi in zip(alpha,h)) for j in range(len(q)))
    z=tuple(ci+fsum(x*y for x,y in zip(row,u)) for row,ci in zip(v,c))
    p,lse=_softmax(z)
    return h,alpha,u,p,z,lse


def _attention_gradient(w,b,q,v,c,active,target):
    h,alpha,u,p,z,lse=_attention_forward(w,b,q,v,c,active)
    dz=tuple(x-(i==target) for i,x in enumerate(p))
    du=tuple(fsum(v[k][j]*d for k,d in enumerate(dz)) for j in range(len(q)))
    scale=1/sqrt(len(q))
    de=tuple(a*fsum(d*(x-y) for d,x,y in zip(du,hi,u)) for a,hi in zip(alpha,h))
    dq=tuple(scale*fsum(d*hi[j] for d,hi in zip(de,h)) for j in range(len(q)))
    dh=tuple(tuple((a*d+e*scale*qj)*(1-x*x) for d,qj,x in zip(du,q,hi))
             for a,e,hi in zip(alpha,de,h))
    db=tuple(fsum(row[j] for row in dh) for j in range(len(q)))
    dv=tuple(tuple(d*x for x in u) for d in dz)
    return lse-z[target],dh,db,dq,dv,dz


@dataclass(frozen=True,slots=True)
class AttentiveScope:
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    q:tuple[float,...]
    v:tuple[tuple[float,...],...]
    c:tuple[float,...]

    def __post_init__(self):
        _vocabulary(self.features)
        if not isinstance(self.b,(list,tuple)) or not 1<=len(self.b)<=MAX_SCOPE_WIDTH:raise ValueError("Invalid scope width")
        h=len(self.b)
        for k,x in (("w",_matrix(self.w,h,len(self.features))),("b",_vector(self.b,h)),
                    ("q",_vector(self.q,h)),("v",_matrix(self.v,4,h)),("c",_vector(self.c,4))):
            object.__setattr__(self,k,x)

    @property
    def parameter_count(self):return len(self.b)*(len(self.features)+6)+4

    @classmethod
    def initialized(cls,features,*,width,seed):
        _vocabulary(features)
        if type(width) is not int or not 1<=width<=MAX_SCOPE_WIDTH or type(seed) is not int:
            raise ValueError("Invalid attention initialization")
        rng=Random(seed)
        def matrix(r,c):
            bound=sqrt(6/(r+c))
            return tuple(tuple(rng.uniform(-bound,bound) for _ in range(c)) for _ in range(r))
        return cls(features,matrix(width,len(features)),(0.,)*width,matrix(1,width)[0],matrix(4,width),(0.,)*4)

    def inspect(self,text):
        keys=token_features(text);idx={k:i for i,k in enumerate(self.features)}
        a=tuple(_indices(k,idx) for k in keys)
        _,alpha,_,p,_,_=_attention_forward(self.w,self.b,self.q,self.v,self.c,a)
        known=any(not self.features[j].startswith("pos:") for row in a for j in row)
        return dict(zip(MODALITIES,p)),known,alpha

    def scores(self,text):
        p,known,_=self.inspect(text);return p,known

    def to_object(self):
        return {"schema":1,"kind":"scope_attention_pool","features":list(self.features),
                "w":[list(r) for r in self.w],"b":list(self.b),"q":list(self.q),
                "v":[list(r) for r in self.v],"c":list(self.c)}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","features","w","b","q","v","c"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="scope_attention_pool"
            or not isinstance(o["features"],list)):raise ValueError("Invalid scope attention schema")
        return cls(tuple(o["features"]),o["w"],o["b"],o["q"],o["v"],o["c"])


def scope_loss_gradient(model,sample):
    if not isinstance(sample,ModalitySample) or not isinstance(model,(ScopeLinear,AttentiveScope)):
        raise TypeError("Expected scope model and modality sample")
    idx={k:i for i,k in enumerate(model.features)};t=MODALITIES.index(sample.modality)
    if isinstance(model,ScopeLinear):
        a=_indices(scope_features(sample.text,model.mode),idx);p,z,lse=_linear_forward(model.w,model.b,a)
        d=tuple(x-(i==t) for i,x in enumerate(p));s=1/sqrt(len(a)) if a else 0.;aset=set(a)
        return lse-z[t],{"w":tuple(tuple(x*s if j in aset else 0. for j in range(len(idx))) for x in d),"b":d}
    a=tuple(_indices(k,idx) for k in token_features(sample.text))
    loss,dh,db,dq,dv,dc=_attention_gradient(model.w,model.b,model.q,model.v,model.c,a,t)
    dw=[[0.]*len(idx) for _ in model.b]
    for ids,row in zip(a,dh):
        s=1/sqrt(len(ids)) if ids else 0.
        for i,d in enumerate(row):
            for j in ids:dw[i][j]+=d*s
    return loss,{"w":tuple(tuple(row) for row in dw),"b":db,"q":dq,"v":dv,"c":dc}


def train_scope(train,validation,*,mode,seed,epochs=40,rate=.2,width=6):
    train=tuple(train);validation=tuple(validation)
    if (mode not in (*LINEAR_MODES,"attention") or not train or not validation
        or not all(isinstance(x,ModalitySample) for x in (*train,*validation))
        or {x.modality for x in train}!=set(MODALITIES) or type(seed) is not int or type(epochs) is not int
        or not 1<=epochs<=200 or not 0<_float(rate)<=1):raise ValueError("Invalid scope training data or budget")
    att=mode=="attention"
    def extract(text):return token_features(text) if att else (scope_features(text,mode),)
    feats=tuple(sorted(set().union(*(keys for x in train for keys in extract(x.text)))))
    idx={k:i for i,k in enumerate(feats)}
    def prepare(data):
        return tuple((tuple(_indices(k,idx) for k in extract(x.text)),MODALITIES.index(x.modality)) for x in data)
    tr,va=prepare(train),prepare(validation)
    if att:
        model=AttentiveScope.initialized(feats,width=width,seed=seed)
        q=list(model.q);v=[list(r) for r in model.v];c=list(model.c)
    else:model=ScopeLinear(mode,feats,tuple((0.,)*len(feats) for _ in MODALITIES),(0.,)*4)
    w=[list(r) for r in model.w];b=list(model.b)
    def snapshot():
        return AttentiveScope(feats,w,b,q,v,c) if att else ScopeLinear(mode,feats,w,b)
    def evaluate(data):
        losses=[]
        for a,t in data:
            if att:_,_,_,_,z,lse=_attention_forward(w,b,q,v,c,a)
            else:_,z,lse=_linear_forward(w,b,a[0])
            losses.append(lse-z[t])
        return fsum(losses)/len(losses)
    history=[{"epoch":0,"train_ce":evaluate(tr),"validation_ce":evaluate(va)}]
    best=model;be=0;bl=history[0]["validation_ce"];rng=Random(seed+101);order=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,t=tr[i]
            if att:
                _,dh,db,dq,dv,dc=_attention_gradient(w,b,q,v,c,a,t)
                for j,d in enumerate(db):b[j]-=rate*d
                for j,d in enumerate(dq):q[j]-=rate*d
                for ids,row in zip(a,dh):
                    s=1/sqrt(len(ids)) if ids else 0.
                    for j,d in enumerate(row):
                        for k in ids:w[j][k]-=rate*d*s
                for j,row in enumerate(dv):
                    c[j]-=rate*dc[j]
                    for k,d in enumerate(row):v[j][k]-=rate*d
            else:
                ids=a[0];p,_,_=_linear_forward(w,b,ids);s=1/sqrt(len(ids)) if ids else 0.
                for j,x in enumerate(p):
                    d=x-(j==t);b[j]-=rate*d
                    for k in ids:w[j][k]-=rate*d*s
        tl,vl=evaluate(tr),evaluate(va);history.append({"epoch":epoch,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best=snapshot();be=epoch;bl=vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class ScopeEvents:
    modality:ScopeLinear|AttentiveScope
    modality_policy:ModalityPolicy
    event_policy:EventPolicy
    sequence_policy:SequencePolicy
    backbone_sha256:str

    def __post_init__(self):
        if (not isinstance(self.modality,(ScopeLinear,AttentiveScope)) or not isinstance(self.modality_policy,ModalityPolicy)
            or not isinstance(self.event_policy,EventPolicy) or not isinstance(self.sequence_policy,SequencePolicy)
            or not isinstance(self.backbone_sha256,str) or len(self.backbone_sha256)!=64
            or any(c not in "0123456789abcdef" for c in self.backbone_sha256)):raise ValueError("Invalid scope checkpoint")

    def to_object(self):
        return {"schema":1,"kind":"scope_temporal_review","modality":self.modality.to_object(),
                "modality_policy":self.modality_policy.to_object(),"event_policy":self.event_policy.to_object(),
                "sequence_policy":self.sequence_policy.to_object(),"backbone_sha256":self.backbone_sha256}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","modality","modality_policy","event_policy","sequence_policy","backbone_sha256"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="scope_temporal_review" or not isinstance(o["modality"],dict)):
            raise ValueError("Invalid scope review checkpoint schema")
        raw=o["modality"];kind=raw.get("kind")
        if kind=="scope_linear_softmax":m=ScopeLinear.from_object(raw)
        elif kind=="scope_attention_pool":m=AttentiveScope.from_object(raw)
        else:raise ValueError("Unknown scope model kind")
        return cls(m,ModalityPolicy.from_object(o["modality_policy"]),EventPolicy.from_object(o["event_policy"]),
                   SequencePolicy.from_object(o["sequence_policy"]),o["backbone_sha256"])

    def interpret(self,backbone,contract,text,arity,initial=None):
        return interpret_modal_review(self,backbone,contract,text,arity,initial,
                                      scope="experimental_full_segment_modality_review_only")
