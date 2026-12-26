"""E-024: bounded exact set hypotheses over lexical-analysis groups.

Frozen E-023 weights are used only to generate candidate envelopes. A single
nonrecursive report/event fusion proposes missing lexical boundaries. All
structural parses with identical lexical analysis are inseparable. A new
listwise model scores complete group subsets plus a rejection alternative.
The public mode never executes states or returns partial forests.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from math import exp,fsum,log,sqrt
from random import Random
from .context_scope import ContextProposer,LatticePolicy,context_cache,lattice_roles
from .implicit_scope import (ROLES,MAX_SPAN,MAX_WORDS,MAX_ALTERNATIVES,flat_tokens,declared_roles,
    valid_role,chart,FlatNode)
from .operator_scope import OPS,ScopeError
from .portuguese import _digest
from .semantic import _float,_vector

CORE=LatticePolicy(.2,.65,.1,True)
EXPANDED=LatticePolicy(.12,.75,0.,True)
MAX_GROUPS=7
MAX_SET_OPTIONS=1<<MAX_GROUPS  # includes reject
FEATURE_LIMIT=5000
MODES=("additive","structured")


def lexical_signature(node):
    """Ordered lexical intervals and roles, independent of attachment."""
    if not isinstance(node,FlatNode):raise TypeError("Expected flat node")
    out=[]
    def walk(n):
        if n.kind=="event":out.append((n.start,n.end,"event"))
        elif n.kind in OPS:out.append((n.start,n.children[0].start,n.kind))
        for c in n.children:walk(c)
    walk(node)
    return tuple(sorted(out))


def group_trees(trees):
    groups={}
    for t in trees:groups.setdefault(lexical_signature(t),{})[t.signature]=t
    return tuple((k,tuple(v[s] for s in sorted(v))) for k,v in sorted(groups.items()))


def fusion_candidates(tokens,roles,cache):
    """Only one report + event merge; no invented words or semantic binding."""
    merged={};n=len(tokens)
    for (i,k),rs in roles.items():
        if "report" not in rs:continue
        for j in range(k+1,min(n,i+MAX_SPAN)+1):
            if "event" not in roles.get((k,j),()):continue
            if not valid_role(tokens[i:j],"event"):continue
            declared=cache.get((i,j),((),None,False))[0]
            if declared and "event" not in declared:continue
            merged.setdefault((i,j),set()).add(k)
    return {ij:tuple(sorted(ks)) for ij,ks in merged.items()}


def review_envelope(tokens,declared,generator):
    if not isinstance(generator,ContextProposer):raise TypeError("Expected frozen context proposer")
    cache=context_cache(tokens,declared,generator.model)
    core=lattice_roles(tokens,cache,CORE);wide=lattice_roles(tokens,cache,EXPANDED)
    # Monotonic union explicitly maintained even if thresholds change.
    roles={ij:tuple(r for r in ROLES if r in set(wide.get(ij,()))|set(core.get(ij,()))) for ij in set(wide)|set(core)}
    merged=fusion_candidates(tokens,roles,cache);added=set()
    for ij in merged:
        if "event" not in roles.get(ij,()):
            roles[ij]=tuple(r for r in ROLES if r=="event" or r in roles.get(ij,()));added.add(ij)
    try:
        trees,ops=chart(tokens,roles);groups=group_trees(trees)
        if len(groups)>MAX_GROUPS:raise ScopeError("review_group_limit")
    except ScopeError as e:
        return {"trees":(),"groups":(),"reason":str(e),"operations":None,"cache":cache,"core":core,
                "roles":roles,"merged":merged,"fusion_added":frozenset(added)}
    return {"trees":trees,"groups":groups,"reason":None if trees else "no_complete_parse","operations":ops,
            "cache":cache,"core":core,"roles":roles,"merged":merged,"fusion_added":frozenset(added)}


def _bin(x):return str(min(9,max(0,int(x*10))))
def _normalized(keys):
    scale=1/sqrt(len(keys)) if keys else 0.
    return {k:scale for k in sorted(keys)}


def group_features(tokens,group,envelope):
    lexical,trees=group;keys={"group:bias","group:trees:"+str(len(trees)),"group:lexical:"+str(len(lexical))}
    roots={t.kind for t in trees};keys.update("group:root:"+r for r in roots)
    keys.update("group:count:"+r+":"+str(sum(k==r for _,_,k in lexical)) for r in ROLES[:-1])
    for i,j,k in lexical:
        prefix="lex:"+k+":";words=tokens[i:j];first=words[0]
        keys.update((prefix+"len:"+str(j-i),prefix+"first:"+first,prefix+"last:"+words[-1],
                     prefix+"prefix3:"+first[:3],prefix+"prefix5:"+first[:5]))
        keys.update(prefix+"word:"+w for w in words)
        wrapped="^"+first+"$"
        keys.update(prefix+"c:"+wrapped[z:z+n] for n in (2,3,4) for z in range(len(wrapped)-n+1))
        if i:keys.add(prefix+"left:"+tokens[i-1][:4])
        if j<len(tokens):keys.add(prefix+"right:"+tokens[j][:4])
        declared,probs,known=envelope["cache"].get((i,j),((),None,False))
        src="declared" if k in declared else "core" if k in envelope["core"].get((i,j),()) else "fusion" if k=="event" and (i,j) in envelope["fusion_added"] else "expanded"
        keys.add(prefix+"src:"+src)
        if probs is not None:
            keys.add(prefix+"score:"+_bin(probs[k]));keys.add(prefix+"reject:"+_bin(probs["reject"]))
        if k=="event":
            for cut in envelope["merged"].get((i,j),()):
                keys.add("merge:any");keys.add("merge:first3:"+first[:3]);keys.add("merge:first5:"+first[:5])
                keys.add("merge:child3:"+tokens[cut][:3]);keys.add("merge:pattern:"+first[:4]+"|"+tokens[cut][:4])
    return _normalized(keys)


def _sum_vectors(vs):
    result={}
    for v in vs:
        for k,x in v.items():result[k]=result.get(k,0.)+x
    return result


def subset_options(tokens,envelope,mode):
    """All nonempty group subsets plus option 0 (reject); never truncate."""
    if mode not in MODES:raise ValueError("Invalid structured mode")
    groups=envelope["groups"];n=len(groups)
    if n>MAX_GROUPS:raise ScopeError("review_group_limit")
    desc=[group_features(tokens,g,envelope) for g in groups]
    rejectkeys={"reject:bias","reject:groups:"+str(n),"reject:tokens:"+str(len(tokens)//5)}
    if mode=="structured":
        rejectkeys.update(("reject:trees:"+str(len(envelope["trees"])), "reject:fusions:"+str(len(envelope["fusion_added"]))))
    options=[((),_normalized(rejectkeys))]
    for mask in range(1,1<<n):
        selected=[i for i in range(n) if mask&(1<<i)]
        sigs=tuple(sorted(t.signature for i in selected for t in groups[i][1]))
        v=_sum_vectors(desc[i] for i in selected);v["select:bias"]=1.
        if mode=="structured":
            union={z for i in selected for z in groups[i][0]}
            analyses=[set(groups[i][0]) for i in selected]
            all_roles={z for g in groups for z in g[0]}
            roles_by_span={}
            for a,b,r in union:roles_by_span.setdefault((a,b),set()).add(r)
            dual=sum(len(rs)>1 for rs in roles_by_span.values())
            fused=sum(r=="event" and (a,b) in envelope["merged"] for a,b,r in union)
            keys={"set:size:"+str(len(selected)),"set:envelope:"+str(n),"set:treecount:"+str(len(sigs)),
                  "set:omitted:"+str(n-len(selected)),"set:dual:"+str(dual),"set:fused:"+str(fused),
                  "set:coverage:"+str(len(union))+":"+str(len(all_roles)),
                  "set:full" if len(selected)==n else "set:partial"}
            for index in range(len(analyses)):
                for other in range(index+1,len(analyses)):
                    diff=analyses[index]^analyses[other]
                    kinds=sorted({x[2] for x in diff})
                    keys.add("set:different:"+",".join(kinds))
            for i in range(n):
                if i not in selected:
                    for a,b,r in groups[i][0]:
                        if (a,b,r) not in union:keys.add("set:omitted_role:"+r)
            v.update(_normalized(keys))
        options.append((sigs,v))
    if len(options)>MAX_SET_OPTIONS:raise ScopeError("review_set_limit")
    return tuple(options)


def target_index(options,gold):
    """Reject target if invalid or exact gold is not representable."""
    gold=tuple(sorted(gold))
    if gold:
        for i,(s,_) in enumerate(options):
            if s==gold:return i
    return 0


def _softmax(z):
    m=max(z);ex=tuple(exp(x-m) for x in z);den=fsum(ex)
    return tuple(x/den for x in ex),m+log(den)


@dataclass(frozen=True,slots=True)
class SetExample:
    # Sparse feature maps are represented as immutable sorted (key,value) pairs.
    vectors:tuple[tuple[tuple[str,float],...],...]
    target:int
    def __post_init__(self):
        if (not isinstance(self.vectors,tuple) or not 1<=len(self.vectors)<=MAX_SET_OPTIONS
            or type(self.target) is not int or not 0<=self.target<len(self.vectors)):raise ValueError("Invalid set sample")
        for v in self.vectors:
            if (not isinstance(v,tuple) or not v or any(not isinstance(x,tuple) or len(x)!=2 or not isinstance(x[0],str) or not 1<=len(x[0])<=512 or not -8<=_float(x[1])<=8 for x in v)
                or tuple(sorted(set(k for k,_ in v)))!=tuple(k for k,_ in v)):raise ValueError("Invalid sparse set features")
    @classmethod
    def from_options(cls,options,gold):
        return cls(tuple(tuple(sorted(v.items())) for _,v in options),target_index(options,gold))


@dataclass(frozen=True,slots=True)
class SetNet:
    mode:str
    features:tuple[str,...]
    w:tuple[float,...]
    def __post_init__(self):
        if (self.mode not in MODES or not isinstance(self.features,tuple) or not 1<=len(self.features)<=FEATURE_LIMIT
            or any(not isinstance(k,str) or not 1<=len(k)<=512 for k in self.features)
            or tuple(sorted(set(self.features)))!=self.features):raise ValueError("Invalid set model")
        object.__setattr__(self,"w",_vector(self.w,len(self.features)))
    @property
    def parameter_count(self):return len(self.features)
    def active(self,vectors,index=None):
        if index is None:index={k:i for i,k in enumerate(self.features)}
        return tuple(tuple((index[k],v) for k,v in row if k in index) for row in vectors)
    def scores(self,options):
        if not 1<=len(options)<=MAX_SET_OPTIONS:raise ValueError("Invalid options")
        a=self.active(tuple(tuple(sorted(v.items())) for _,v in options))
        return _softmax(tuple(fsum(self.w[k]*x for k,x in row) for row in a))[0]
    def to_object(self):return {"schema":1,"kind":"lexical_group_set_softmax","mode":self.mode,"features":list(self.features),"w":list(self.w)}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w"} or type(o["schema"]) is not int or o["schema"]!=1
            or o["kind"]!="lexical_group_set_softmax" or not isinstance(o["features"],list)):raise ValueError("Invalid set model schema")
        return cls(o["mode"],tuple(o["features"]),o["w"])


def _loss_grad(w,a,t):
    z=tuple(fsum(w[k]*x for k,x in v) for v in a);p,lse=_softmax(z);g={}
    for i,row in enumerate(a):
        d=p[i]-(i==t)
        for k,x in row:g[k]=g.get(k,0.)+d*x
    return lse-z[t],g


def set_loss_gradient(model,sample):
    if not isinstance(model,SetNet) or not isinstance(sample,SetExample):raise TypeError("Expected set model/sample")
    loss,g=_loss_grad(model.w,model.active(sample.vectors),sample.target)
    return loss,tuple(g.get(k,0.) for k in range(len(model.features)))


def train_sets(train,validation,*,mode,seed,epochs=20,rate=.3):
    train,validation=tuple(train),tuple(validation)
    if (not train or not validation or not all(isinstance(s,SetExample) for s in (*train,*validation))
        or mode not in MODES or type(seed) is not int or type(epochs) is not int or not 1<=epochs<=100 or not 0<_float(rate)<=1):
        raise ValueError("Invalid set training")
    # Count feature presence per sentence, not per subset (large envelopes
    # otherwise dominate vocabulary). The loss is also one per sentence.
    ct=Counter(k for s in train for k in {k for row in s.vectors for k,_ in row})
    features=tuple(sorted(sorted(ct,key=lambda k:(-ct[k],k))[:FEATURE_LIMIT]))
    model=SetNet(mode,features,(0.,)*len(features));idx={k:i for i,k in enumerate(features)};w=list(model.w)
    def prep(rows):return tuple((model.active(s.vectors,idx),s.target) for s in rows)
    tr,va=prep(train),prep(validation)
    def loss(rows):
        return fsum(lse-z[t] for a,t in rows for z in (tuple(fsum(w[k]*v for k,v in row) for row in a),) for _,lse in (_softmax(z),))/len(rows)
    history=[{"epoch":0,"train_ce":loss(tr),"validation_ce":loss(va)}];best=model;be=0;bl=history[0]["validation_ce"]
    rng=Random(seed);order=list(range(len(tr)))
    for e in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,t=tr[i];_,g=_loss_grad(w,a,t)
            for k,x in g.items():w[k]-=rate*x
        tl,vl=loss(tr),loss(va);history.append({"epoch":e,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best,be,bl=SetNet(mode,features,w),e,vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class SetPolicy:
    confidence:float
    margin:float
    declared_only:bool=False
    def __post_init__(self):
        for k in ("confidence","margin"):
            v=_float(getattr(self,k))
            if not 0<=v<=1:raise ValueError("Invalid review threshold")
            object.__setattr__(self,k,v)
        if type(self.declared_only) is not bool:raise ValueError("Invalid review flag")
    def decide(self,p):
        if (not isinstance(p,tuple) or not 1<=len(p)<=MAX_SET_OPTIONS or any(not 0<=_float(x)<=1 for x in p)
            or abs(fsum(p)-1)>1e-6):raise ValueError("Invalid review distribution")
        top=sorted(range(len(p)),key=lambda i:-p[i]);i=top[0];margin=p[i]-p[top[1]] if len(top)>1 else 1.
        return i if not self.declared_only and i!=0 and margin>0 and p[i]>=self.confidence and margin>=self.margin else 0
    def to_object(self):return {"confidence":self.confidence,"margin":self.margin,"declared_only":self.declared_only}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"confidence","margin","declared_only"}:raise ValueError("Invalid review policy")
        return cls(**o)


def result(tokens,trees,reason=None,*,source="review",envelope_count=0,group_count=0,confidence=None):
    return {"status":"proposed" if len(trees)==1 else "ambiguous" if trees else "abstained",
            "reason":("multiple_complete_parses" if len(trees)>1 else None) if trees else reason,
            "signatures":[t.signature for t in trees],"candidates":[t.to_object(tokens) for t in trees],
            "source":source,"envelope_trees":envelope_count,"lexical_groups":group_count,"review_confidence":confidence}


def declared_result(tokens,decl):
    try:trees,_=chart(tokens,lattice_roles(tokens,context_cache(tokens,decl),LatticePolicy(1.,1.,1.,True,True)))
    except ScopeError as e:return result(tokens,(),str(e),source="declared")
    return result(tokens,trees,"no_complete_parse",source="declared")


def reviewed_result(tokens,envelope,options,p,policy):
    n=len(envelope["trees"]);g=len(envelope["groups"])
    if len(p)!=len(options) or not options or options[0][0]!=():raise ValueError("Invalid review option distribution")
    if not n:return result(tokens,(),envelope["reason"],envelope_count=n,group_count=g)
    i=policy.decide(p);conf=max(p)
    if not i:return result(tokens,(),"review_rejected",envelope_count=n,group_count=g,confidence=conf)
    sigs=set(options[i][0]);selected=tuple(t for t in envelope["trees"] if t.signature in sigs)
    if len(selected)!=len(sigs):raise ValueError("Review set not in envelope")
    return result(tokens,selected,envelope_count=n,group_count=g,confidence=p[i])


@dataclass(frozen=True,slots=True)
class StructuredProposer:
    model:SetNet
    policy:SetPolicy
    generator_sha256:str
    grammar_sha256:str
    def __post_init__(self):
        if not isinstance(self.model,SetNet) or not isinstance(self.policy,SetPolicy):raise ValueError("Invalid structured proposer")
        for x in (self.generator_sha256,self.grammar_sha256):
            if not isinstance(x,str) or len(x)!=64 or any(c not in "0123456789abcdef" for c in x):raise ValueError("Invalid linked hash")
    def to_object(self):return {"schema":1,"kind":"structured_scope_proposer","model":self.model.to_object(),"policy":self.policy.to_object(),"generator_sha256":self.generator_sha256,"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","policy","generator_sha256","grammar_sha256"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="structured_scope_proposer"):raise ValueError("Invalid structured proposer schema")
        return cls(SetNet.from_object(o["model"]),SetPolicy.from_object(o["policy"]),o["generator_sha256"],o["grammar_sha256"])
    def propose(self,grammar,contract,generator,text):
        decl=declared_roles(grammar,contract)
        if (not isinstance(generator,ContextProposer) or _digest(generator.to_object())!=self.generator_sha256
            or _digest(grammar.to_object())!=self.grammar_sha256 or generator.grammar_sha256!=self.grammar_sha256):raise ValueError("Structured generator/grammar mismatch")
        try:
            t=flat_tokens(text);known=declared_result(t,decl)
            if known["signatures"] or known["reason"]!="no_complete_parse" or self.policy.declared_only:res=known
            else:
                env=review_envelope(t,decl,generator);options=subset_options(t,env,self.model.mode)
                res=reviewed_result(t,env,options,self.model.scores(options),self.policy)
        except ScopeError as e:
            t=();res=result(t,(),str(e))
        return {"scope":"experimental_structured_set_proposal_only","tokens":list(t),**res}
