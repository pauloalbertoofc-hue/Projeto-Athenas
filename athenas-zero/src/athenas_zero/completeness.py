"""E-025: task-relative exact-set guard; never adds candidates or executes state."""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from math import exp, fsum, log1p, sqrt
from random import Random
from .context_scope import ContextProposer
from .implicit_scope import flat_tokens,declared_roles
from .operator_scope import ScopeError
from .portuguese import _digest
from .semantic import _float,_vector
from .structured_scope import (StructuredProposer,review_envelope,subset_options,declared_result,
    reviewed_result,result,group_features,target_index)

LIMIT=5000
MODES=("natural","competitive")


def _bucket(x):return str(min(9,max(0,int(x*10))))


def guard_features(tokens,reference,presented,options,probs,index,policy):
    """Only observable features. No annotated roles, gold, scenario or family labels."""
    if not 0<index<len(options) or len(options)!=len(probs):raise ValueError("Expected nonempty option")
    chosen=set(options[index][0]);full=reference["groups"];visible=presented["groups"]
    groups=[g for g in visible if any(t.signature in chosen for t in g[1])]
    if {t.signature for _,ts in groups for t in ts}!=chosen:raise ValueError("Non-group-closed candidate")
    vis={g[0] for g in visible};selected={g[0] for g in groups}
    if not vis<={g[0] for g in full}:raise ValueError("Invalid presented envelope")
    p=probs[index];other=max(v for i,v in enumerate(probs) if i!=index)
    keys={"bias","tokens:"+str(len(tokens)//4),"ref:"+str(len(full)),"presented:"+str(len(visible)),
          "selected:"+str(len(groups)),"selected_trees:"+str(len(chosen)),"omitted:"+str(len(full)-len(groups)),
          "missing:"+str(len(full)-len(visible)),"score:"+_bucket(p),"rival:"+_bucket(other),
          "margin:"+_bucket((p-other+1)/2),"rank:"+str(sum(v>p for v in probs)),
          "policy:"+str(policy.decide(probs)==index),"full:"+str(len(groups)==len(full))}
    # Cross features keep selected-vs-omitted evidence explicit.
    keys.update("size:"+str(len(full))+":"+str(len(groups))+":"+str(len(visible)) for _ in (0,))
    for g in full:
        flag="chosen" if g[0] in selected else "omitted"
        keys.update(flag+":"+k for k in group_features(tokens,g,reference))
        if g[0] not in vis:keys.update("absent:"+k for k in group_features(tokens,g,reference))
    roles={z for g in groups for z in g[0]}; omitted={z for g in full if g[0] not in selected for z in g[0]}-roles
    for a,b,k in omitted:keys.add("omitted_unique:"+k+":"+tokens[a][:5])
    for w in tokens:
        keys.add("word:"+w);keys.add("prefix:"+w[:4])
    for a,b in zip(tokens,tokens[1:]):keys.add("pair:"+a[:4]+":"+b[:4])
    return tuple(sorted(keys))


def sigmoid(z):
    return 1/(1+exp(-z)) if z>=0 else exp(z)/(1+exp(z))


def bce(z,y):
    return max(z,0.)-y*z+log1p(exp(-abs(z)))


@dataclass(frozen=True,slots=True)
class GuardSample:
    keys:tuple[str,...]
    label:int
    weight:float=1.
    def __post_init__(self):
        if (not isinstance(self.keys,tuple) or not self.keys or any(not isinstance(k,str) or not 1<=len(k)<=512 for k in self.keys)
            or tuple(sorted(set(self.keys)))!=self.keys or type(self.label) is not int or self.label not in (0,1)
            or not 0<_float(self.weight)<=1):raise ValueError("Invalid guard sample")


@dataclass(frozen=True,slots=True)
class CompletenessNet:
    mode:str
    features:tuple[str,...]
    w:tuple[float,...]
    bias:float
    def __post_init__(self):
        if (self.mode not in MODES or not isinstance(self.features,tuple) or not 1<=len(self.features)<=LIMIT
            or any(not isinstance(k,str) or not 1<=len(k)<=512 for k in self.features)
            or tuple(sorted(set(self.features)))!=self.features):raise ValueError("Invalid guard feature vocabulary")
        object.__setattr__(self,"w",_vector(self.w,len(self.features)))
        object.__setattr__(self,"bias",_float(self.bias))
    def active(self,keys,index=None):
        if index is None:index={k:i for i,k in enumerate(self.features)}
        scale=1/sqrt(len(keys)) if keys else 0.
        return tuple((index[k],scale) for k in keys if k in index)
    def logit(self,keys):
        return self.bias+fsum(self.w[i]*v for i,v in self.active(keys))
    def score(self,keys):return sigmoid(self.logit(keys))
    def to_object(self):return {"schema":1,"kind":"exact_set_logistic","mode":self.mode,"features":list(self.features),"w":list(self.w),"bias":self.bias}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","bias"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="exact_set_logistic" or not isinstance(o["features"],list)):raise ValueError("Invalid guard model schema")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["bias"])


def gradient(model,sample):
    z=model.logit(sample.keys);d=(sigmoid(z)-sample.label)*sample.weight
    g={i:d*x for i,x in model.active(sample.keys)}
    return bce(z,sample.label)*sample.weight,tuple(g.get(i,0.) for i in range(len(model.w))),d


def train_guard(train,validation,*,mode,seed,epochs=30,rate=.5):
    train,validation=tuple(train),tuple(validation)
    if (not train or not validation or not all(isinstance(s,GuardSample) for s in (*train,*validation)) or mode not in MODES
        or type(seed) is not int or type(epochs) is not int or not 1<=epochs<=150 or not 0<_float(rate)<=1):raise ValueError("Invalid guard training")
    ct=Counter()
    for s in train:
        for k in s.keys:ct[k]+=s.weight
    f=tuple(sorted(sorted(ct,key=lambda k:(-ct[k],k))[:LIMIT]));m=CompletenessNet(mode,f,(0.,)*len(f),0.)
    idx={k:i for i,k in enumerate(f)};w=list(m.w);bias=0.
    def prep(rows):return [(m.active(s.keys,idx),s.label,s.weight) for s in rows]
    tr,va=prep(train),prep(validation)
    def logit(a):return bias+fsum(w[i]*v for i,v in a)
    def loss(rows):return fsum(bce(logit(a),y)*sw for a,y,sw in rows)/fsum(sw for _,_,sw in rows)
    hist=[];best=m;be=0;bl=float("inf");rng=Random(seed);order=list(range(len(tr)))
    for epoch in range(epochs+1):
        if epoch:
            rng.shuffle(order)
            for j in order:
                a,y,sw=tr[j];d=(sigmoid(logit(a))-y)*sw
                for i,v in a:w[i]-=rate*d*v
                bias-=rate*d
        tl,vl=loss(tr),loss(va);hist.append({"epoch":epoch,"train_bce":tl,"validation_bce":vl})
        if vl<bl:best,be,bl=CompletenessNet(mode,f,w,bias),epoch,vl
    return best,be,tuple(hist)


@dataclass(frozen=True,slots=True)
class GuardPolicy:
    threshold:float
    disabled:bool=False
    def __post_init__(self):
        v=_float(self.threshold)
        if not 0<=v<=1 or type(self.disabled) is not bool:raise ValueError("Invalid completeness policy")
        object.__setattr__(self,"threshold",v)
    def accepts(self,score):return not self.disabled and _float(score)>=self.threshold
    def to_object(self):return {"threshold":self.threshold,"disabled":self.disabled}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"threshold","disabled"}:raise ValueError("Invalid completeness policy schema")
        return cls(**o)


def upstream(tokens,decl,generator,reviewer):
    known=declared_result(tokens,decl)
    if known["signatures"] or known["reason"]!="no_complete_parse" or reviewer.policy.declared_only:return known,None,None,None,0
    env=review_envelope(tokens,decl,generator);opt=subset_options(tokens,env,reviewer.model.mode);p=reviewer.model.scores(opt)
    return reviewed_result(tokens,env,opt,p,reviewer.policy),env,opt,p,reviewer.policy.decide(p)


def guarded_result(tokens,res,env,opt,p,i,reviewer,model,policy):
    score=None;final=res
    if env is not None and i and res["signatures"]:
        score=model.score(guard_features(tokens,env,env,opt,p,i,reviewer.policy))
        if not policy.accepts(score):
            final=result(tokens,(),"completeness_rejected",envelope_count=len(env["trees"]),group_count=len(env["groups"]),confidence=res["review_confidence"])
    return {**final,"upstream_status":res["status"],"guard_score":score}


@dataclass(frozen=True,slots=True)
class CompletenessGuard:
    model:CompletenessNet
    policy:GuardPolicy
    generator_sha256:str
    reviewer_sha256:str
    grammar_sha256:str
    def __post_init__(self):
        if not isinstance(self.model,CompletenessNet) or not isinstance(self.policy,GuardPolicy):raise ValueError("Invalid guard")
        for x in (self.generator_sha256,self.reviewer_sha256,self.grammar_sha256):
            if not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x):raise ValueError("Invalid linked hash")
    def to_object(self):return {"schema":1,"kind":"completeness_guard","model":self.model.to_object(),"policy":self.policy.to_object(),
        "generator_sha256":self.generator_sha256,"reviewer_sha256":self.reviewer_sha256,"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","policy","generator_sha256","reviewer_sha256","grammar_sha256"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="completeness_guard"):raise ValueError("Invalid guard schema")
        return cls(CompletenessNet.from_object(o["model"]),GuardPolicy.from_object(o["policy"]),o["generator_sha256"],o["reviewer_sha256"],o["grammar_sha256"])
    def propose(self,grammar,contract,generator,reviewer,text):
        decl=declared_roles(grammar,contract)
        if (not isinstance(generator,ContextProposer) or not isinstance(reviewer,StructuredProposer)
            or _digest(generator.to_object())!=self.generator_sha256 or _digest(reviewer.to_object())!=self.reviewer_sha256
            or _digest(grammar.to_object())!=self.grammar_sha256 or generator.grammar_sha256!=self.grammar_sha256
            or reviewer.grammar_sha256!=self.grammar_sha256 or reviewer.generator_sha256!=self.generator_sha256):raise ValueError("Completeness upstream/grammar mismatch")
        try:
            t=flat_tokens(text);r,e,o,p,i=upstream(t,decl,generator,reviewer)
            res=guarded_result(t,r,e,o,p,i,reviewer,self.model,self.policy)
        except ScopeError as e:
            t=();res={**result(t,(),str(e)),"upstream_status":"abstained","guard_score":None}
        return {"scope":"experimental_completeness_guard_proposal_only","tokens":list(t),**res}
