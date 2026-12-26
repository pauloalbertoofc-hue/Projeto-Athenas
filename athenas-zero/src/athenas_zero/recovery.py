"""E-026: independent multi-label span generation and bounded lattice union.

Role heads learn independently; their scores are not a distribution over roles.
The prior generator is frozen. A union is an envelope, never a claim of truth.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from math import fsum,sqrt
from random import Random
from .implicit_scope import ROLES,CONNECTORS,MAX_SPAN,MAX_WORDS,flat_tokens,declared_roles,valid_role,chart
from .operator_scope import ScopeError
from .context_scope import ContextProposer
from .structured_scope import (MAX_GROUPS,SetNet,SetPolicy,review_envelope,group_trees,subset_options,
    declared_result,reviewed_result,result)
from .completeness import CompletenessNet,GuardPolicy,sigmoid,bce,guard_features
from .semantic import _float,_vector,_matrix
from .portuguese import _digest

LABELS=ROLES[:-1]
FEATURE_LIMIT=2400


def role_features(tokens,i,j):
    if (not isinstance(tokens,tuple) or not 1<=len(tokens)<=MAX_WORDS or not 0<=i<j<=len(tokens)
        or j-i>MAX_SPAN or any(w in CONNECTORS for w in tokens[i:j])):raise ValueError("Invalid role span")
    w=tokens[i:j];keys={"len:"+str(len(w)),"first:"+w[0],"last:"+w[-1],"edge:"+str(i==0)+":"+str(j==len(tokens))}
    for z,word in enumerate(w):
        p="p"+str(z)+":"
        keys.update((p+"word:"+word,p+"pre:"+word[:3],p+"suf:"+word[-3:]))
        if z<len(w)-1:keys.add("pair:"+word[:5]+"|"+w[z+1][:5])
    first=w[0]
    for n in range(2,8):
        if len(first)>=n:keys.add("stem:"+first[:n]);keys.add("ending:"+first[-n:])
    for n in (2,3,4):
        wrap="^"+first+"$"
        for k in range(len(wrap)-n+1):keys.add("firstchar:"+wrap[k:k+n])
    keys.add("frame:"+"|".join(x[:4] for x in w[:4]))
    keys.add("shape:"+str(len(w))+":"+first[:4]+":"+w[-1][:3])
    if len(w)>1:keys.add("boundary:"+first[:4]+":"+w[-1])
    left=tokens[i-1] if i else "<edge>";right=tokens[j] if j<len(tokens) else "<edge>"
    keys.update(("left:"+left[:4],"right:"+right[:4],"leftfirst:"+left[:4]+":"+first[:4],
                 "lastright:"+w[-1][:3]+":"+right[:4]))
    return tuple(sorted(keys))


@dataclass(frozen=True,slots=True)
class RoleExample:
    keys:tuple[str,...]
    labels:tuple[str,...]
    def __post_init__(self):
        if (not isinstance(self.keys,tuple) or not self.keys or tuple(sorted(set(self.keys)))!=self.keys
            or any(not isinstance(k,str) or not 1<=len(k)<=512 for k in self.keys)
            or not isinstance(self.labels,tuple) or tuple(k for k in LABELS if k in self.labels)!=self.labels):
            raise ValueError("Invalid independent role sample")


@dataclass(frozen=True,slots=True)
class RoleNet:
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    def __post_init__(self):
        if (not isinstance(self.features,tuple) or not 1<=len(self.features)<=FEATURE_LIMIT
            or tuple(sorted(set(self.features)))!=self.features or any(not isinstance(k,str) or not 1<=len(k)<=512 for k in self.features)):
            raise ValueError("Invalid independent role vocabulary")
        object.__setattr__(self,"w",_matrix(self.w,len(LABELS),len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,len(LABELS)))
    @property
    def parameter_count(self):return len(LABELS)*(len(self.features)+1)
    def active(self,keys,index=None):
        if index is None:index={k:i for i,k in enumerate(self.features)}
        scale=1/sqrt(len(keys)) if keys else 0.
        return tuple((index[k],scale) for k in keys if k in index)
    def logits(self,keys,index=None):
        a=self.active(keys,index)
        return tuple(b+fsum(row[i]*x for i,x in a) for b,row in zip(self.b,self.w))
    def scores(self,tokens,i,j,index=None):
        if index is None:index={k:z for z,k in enumerate(self.features)}
        keys=role_features(tokens,i,j)
        known=any(k.startswith(("stem:","firstchar:","first:")) and k in index for k in keys)
        return dict(zip(LABELS,map(sigmoid,self.logits(keys,index)))),known
    def to_object(self):return {"schema":1,"kind":"independent_role_sigmoid","features":list(self.features),"w":[list(r) for r in self.w],"b":list(self.b)}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","features","w","b"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="independent_role_sigmoid" or not isinstance(o["features"],list)):raise ValueError("Invalid role model schema")
        return cls(tuple(o["features"]),o["w"],o["b"])


def role_gradient(model,sample,weights):
    weights=_vector(weights,len(LABELS))
    if any(x<=0 for x in weights):raise ValueError("Invalid positive weights")
    z=model.logits(sample.keys);a=dict(model.active(sample.keys));loss=0.;d=[]
    for k,v,pw in zip(LABELS,z,weights):
        y=int(k in sample.labels);scale=pw if y else 1.
        loss+=scale*bce(v,y)/len(LABELS);d.append(scale*(sigmoid(v)-y)/len(LABELS))
    return loss,tuple(tuple(dv*a.get(i,0.) for i in range(len(model.features))) for dv in d),tuple(d)


def train_roles(train,validation,*,seed,epochs=24,rate=.5):
    tr,va=tuple(train),tuple(validation)
    if (not tr or not va or not all(isinstance(s,RoleExample) for s in (*tr,*va))
        or set(k for s in tr for k in s.labels)!=set(LABELS) or type(seed) is not int or type(epochs) is not int
        or not 1<=epochs<=100 or not 0<_float(rate)<=1):raise ValueError("Invalid independent training")
    ct=Counter(k for s in tr for k in s.keys);f=tuple(sorted(sorted(ct,key=lambda k:(-ct[k],k))[:FEATURE_LIMIT]))
    m=RoleNet(f,tuple((0.,)*len(f) for _ in LABELS),(0.,)*len(LABELS))
    weights=tuple(min(8.,sqrt((len(tr)-sum(k in s.labels for s in tr))/sum(k in s.labels for s in tr))) for k in LABELS)
    idx={k:i for i,k in enumerate(f)}
    def prep(rows):return [(m.active(r.keys,idx),tuple(int(k in r.labels) for k in LABELS)) for r in rows]
    train,validation=prep(tr),prep(va);w=[list(row) for row in m.w];b=list(m.b)
    def logits(a):return tuple(v+fsum(row[i]*x for i,x in a) for v,row in zip(b,w))
    def loss(rows):
        return fsum((pw if y else 1.)*bce(z,y) for a,ys in rows for z,y,pw in zip(logits(a),ys,weights))/(len(rows)*len(LABELS))
    rng=Random(seed);order=list(range(len(train)));history=[];best=m;be=0;bl=float("inf")
    for e in range(epochs+1):
        if e:
            rng.shuffle(order)
            for q in order:
                a,ys=train[q];z=logits(a)
                for k,(v,y,pw) in enumerate(zip(z,ys,weights)):
                    d=(sigmoid(v)-y)*(pw if y else 1.)/len(LABELS)
                    b[k]-=rate*d
                    for i,x in a:w[k][i]-=rate*d*x
        tl,vl=loss(train),loss(validation);history.append({"epoch":e,"train_bce":tl,"validation_bce":vl})
        if vl<bl:best,be,bl=RoleNet(f,w,b),e,vl
    return best,be,tuple(history),weights


def independent_cache(tokens,declared,model):
    idx={k:i for i,k in enumerate(model.features)};out={}
    for i in range(len(tokens)):
        for j in range(i+1,min(len(tokens),i+MAX_SPAN)+1):
            w=tokens[i:j]
            if w[-1] in CONNECTORS:break
            if w in declared:out[i,j]=(declared[w],None,False)
            else:
                p,known=model.scores(tokens,i,j,idx);out[i,j]=((),p,known)
    return out


def independent_roles(tokens,cache,threshold):
    if not 0<=_float(threshold)<=1:raise ValueError("Invalid independent threshold")
    roles={}
    for (i,j),(decl,p,known) in cache.items():
        rs=decl or tuple(r for r in LABELS if known and p[r]>=threshold and valid_role(tokens[i:j],r))
        if rs:roles[i,j]=rs
    return roles


def combine_roles(old,alt):
    return {ij:tuple(k for k in LABELS if k in set(old.get(ij,()))|set(alt.get(ij,()))) for ij in sorted(set(old)|set(alt))}


def envelope(tokens,old,ac,threshold,mode):
    if mode not in ("old","independent","union"):raise ValueError("Unknown envelope mode")
    ar=independent_roles(tokens,ac,threshold);orr=old["roles"]
    roles=orr if mode=="old" else ar if mode=="independent" else combine_roles(orr,ar)
    info={**old,"roles":roles,"old_roles":orr,"independent_roles":ar,"independent_cache":ac}
    if mode=="old":return info
    try:
        # Fail closed on old limit if union includes it; no silent truncation.
        if mode=="union" and old["reason"] not in (None,"no_complete_parse"):raise ScopeError(old["reason"])
        trees,ops=chart(tokens,roles);groups=group_trees(trees)
        if len(groups)>MAX_GROUPS:raise ScopeError("review_group_limit")
    except ScopeError as e:
        return {**info,"trees":(),"groups":(),"reason":str(e),"operations":None}
    return {**info,"trees":trees,"groups":groups,"reason":None if trees else "no_complete_parse","operations":ops}


def provenance(group,env):
    sig,_=group
    old=all(k in env["old_roles"].get((i,j),()) for i,j,k in sig)
    alt=all(k in env["independent_roles"].get((i,j),()) for i,j,k in sig)
    return "both" if old and alt else "old" if old else "independent" if alt else "cross"


def provenance_keys(group,env):
    s,_=group;keys={"source:"+provenance(group,env)}
    for i,j,k in s:
        o=k in env["old_roles"].get((i,j),());a=k in env["independent_roles"].get((i,j),())
        keys.add("role:"+k+":"+str(o)+":"+str(a))
        _,p,_=env["independent_cache"].get((i,j),((),None,False))
        if p is not None:keys.add("independent_score:"+k+":"+str(min(9,int(p[k]*10))))
    return keys


def recovery_options(tokens,env):
    base=subset_options(tokens,env,"structured");out=[]
    for sigs,v in base:
        chosen=set(sigs);keys={"env_sources:"+":".join(str(sum(provenance(g,env)==x for g in env["groups"])) for x in ("both","old","independent","cross"))}
        for group in env["groups"]:
            status="select" if any(t.signature in chosen for t in group[1]) else "omit"
            keys.update(status+":"+k for k in provenance_keys(group,env))
        scale=1/sqrt(len(keys));out.append((sigs,{**v,**{"recovery:"+k:scale for k in sorted(keys)}}))
    return tuple(out)


def recovery_guard_features(tokens,env,options,p,i,policy):
    # Intentionally NO intact reference forest: stress and operation use only
    # visible groups, with their own local role scores. No hidden label or flag.
    keys=set(guard_features(tokens,env,env,options,p,i,policy));chosen=set(options[i][0])
    for group in env["groups"]:
        status="select" if any(t.signature in chosen for t in group[1]) else "omit"
        keys.update("recovery:"+status+":"+k for k in provenance_keys(group,env))
    return tuple(sorted(keys))


def diagnostics(env):
    return {"envelope_sources":{k:sum(provenance(g,env)==k for g in env["groups"]) for k in ("both","old","independent","cross")},
            "old_role_count":sum(len(r) for r in env["old_roles"].values()),"independent_role_count":sum(len(r) for r in env["independent_roles"].values())}


def recovery_result(tokens,env,options,p,review_policy,guard,policy):
    upstream=reviewed_result(tokens,env,options,p,review_policy);i=review_policy.decide(p)
    score=None;res=upstream
    if i and upstream["signatures"]:
        score=guard.score(recovery_guard_features(tokens,env,options,p,i,review_policy))
        if not policy.accepts(score):
            res=result(tokens,(),"recovery_guard_rejected",source="recovery",envelope_count=len(env["trees"]),group_count=len(env["groups"]),confidence=upstream["review_confidence"])
    return {**res,"source":"recovery","upstream_status":upstream["status"],"guard_score":score,**diagnostics(env)}


@dataclass(frozen=True,slots=True)
class RecoveryProposer:
    independent:RoleNet
    threshold:float
    reviewer:SetNet
    review_policy:SetPolicy
    guard:CompletenessNet
    guard_policy:GuardPolicy
    generator_sha256:str
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.independent,RoleNet) or not 0<=_float(self.threshold)<=1
            or not isinstance(self.reviewer,SetNet) or self.reviewer.mode!="structured" or not isinstance(self.review_policy,SetPolicy)
            or not isinstance(self.guard,CompletenessNet) or self.guard.mode!="competitive" or not isinstance(self.guard_policy,GuardPolicy)):
            raise ValueError("Invalid recovery checkpoint")
        for v in (self.generator_sha256,self.grammar_sha256):
            if not isinstance(v,str) or len(v)!=64 or any(c not in "0123456789abcdef" for c in v):raise ValueError("Invalid recovery hash")
        object.__setattr__(self,"threshold",float(self.threshold))
    def to_object(self):
        return {"schema":1,"kind":"independent_recovery_proposer","independent":self.independent.to_object(),"threshold":self.threshold,
            "reviewer":self.reviewer.to_object(),"review_policy":self.review_policy.to_object(),"guard":self.guard.to_object(),
            "guard_policy":self.guard_policy.to_object(),"generator_sha256":self.generator_sha256,"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","independent","threshold","reviewer","review_policy","guard","guard_policy","generator_sha256","grammar_sha256"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="independent_recovery_proposer"):raise ValueError("Invalid recovery schema")
        return cls(RoleNet.from_object(o["independent"]),o["threshold"],SetNet.from_object(o["reviewer"]),SetPolicy.from_object(o["review_policy"]),
            CompletenessNet.from_object(o["guard"]),GuardPolicy.from_object(o["guard_policy"]),o["generator_sha256"],o["grammar_sha256"])
    def propose(self,grammar,contract,generator,text):
        decl=declared_roles(grammar,contract)
        if (not isinstance(generator,ContextProposer) or _digest(generator.to_object())!=self.generator_sha256
            or _digest(grammar.to_object())!=self.grammar_sha256 or generator.grammar_sha256!=self.grammar_sha256):raise ValueError("Recovery generator/grammar mismatch")
        try:
            t=flat_tokens(text);known=declared_result(t,decl)
            if known["signatures"] or known["reason"]!="no_complete_parse":
                res={**known,"upstream_status":known["status"],"guard_score":None,"envelope_sources":None,"old_role_count":None,"independent_role_count":None}
            else:
                old=review_envelope(t,decl,generator);ac=independent_cache(t,decl,self.independent)
                env=envelope(t,old,ac,self.threshold,"union");o=recovery_options(t,env)
                res=recovery_result(t,env,o,self.reviewer.scores(o),self.review_policy,self.guard,self.guard_policy)
        except ScopeError as e:
            t=();res={**result(t,(),str(e),source="recovery"),"upstream_status":"abstained","guard_score":None,"envelope_sources":None,"old_role_count":None,"independent_role_count":None}
        return {"scope":"experimental_independent_recovery_proposal_only","tokens":list(t),**res}
