"""E-023: local-context span softmax and multi-role lexical lattice.
A proposal-only experiment. The E-022 chart remains exhaustive relative to the
accepted lexical roles and refuses rather than returning a truncated forest.
"""
from __future__ import annotations
from collections import Counter
from dataclasses import dataclass
from math import fsum,sqrt
from random import Random
from .implicit_scope import (ROLES, CONNECTORS, MAX_SPAN, MAX_WORDS, span_features, _forward,
    flat_tokens, declared_roles, chart_result, valid_role)
from .operator_scope import ScopeError, OperatorGrammar, OPS
from .portuguese import _words, _digest
from .semantic import _float, _matrix, _vector

FEATURE_LIMIT=5200
MODES=("local","context")
NONREJECT=ROLES[:-1]


def context_features(tokens,i,j,mode):
    if (mode not in MODES or not isinstance(tokens,tuple) or not 1<=len(tokens)<=MAX_WORDS
        or type(i) is not int or type(j) is not int or not 0<=i<j<=len(tokens) or j-i>MAX_SPAN
        or _words(" ".join(tokens))!=tokens):
        raise ValueError("Invalid contextual span")
    words=tokens[i:j];keys=set(span_features(words,"subword"))
    if mode=="context":
        # Bounded observation: at most two words on either side plus position.
        for side,neighbors,inside in (("L",tuple(reversed(tokens[max(0,i-2):i])),words[0]),
                                      ("R",tokens[j:j+2],words[-1])):
            if not neighbors:keys.add("ctx:"+side+":edge")
            for d,w in enumerate(neighbors,1):
                p=f"ctx:{side}{d}:"
                keys.add(p+w)
                keys.add(p+"type:"+("connector" if w in CONNECTORS else "word"))
                wrapped="^"+w+"$"
                for n in (2,3):
                    for k in range(len(wrapped)-n+1):keys.add(p+"c:"+wrapped[k:k+n])
                if d==1:
                    keys.add(p+"boundary:"+inside[-3:]+"|"+w[:3])
                    keys.add(p+"pair:"+inside+"|"+w)
        keys.add("ctx:position:"+("whole" if i==0 and j==len(tokens) else "start" if i==0 else "end" if j==len(tokens) else "inside"))
    return frozenset(keys)


@dataclass(frozen=True,slots=True)
class ContextSample:
    tokens:tuple[str,...]
    start:int
    end:int
    roles:tuple[str,...]
    def __post_init__(self):
        context_features(self.tokens,self.start,self.end,"local")
        if (not isinstance(self.roles,tuple) or not self.roles or any(r not in ROLES for r in self.roles)
            or tuple(r for r in ROLES if r in self.roles)!=self.roles
            or ("reject" in self.roles and len(self.roles)!=1)
            or any(r!="reject" and not valid_role(self.tokens[self.start:self.end],r) for r in self.roles)):
            raise ValueError("Invalid contextual targets")


@dataclass(frozen=True,slots=True)
class ContextNet:
    mode:str
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    def __post_init__(self):
        if (self.mode not in MODES or not isinstance(self.features,tuple) or not 1<=len(self.features)<=FEATURE_LIMIT
            or any(not isinstance(x,str) or not 1<=len(x)<=512 for x in self.features)
            or tuple(sorted(set(self.features)))!=self.features
            or (self.mode=="local" and any(x.startswith("ctx:") for x in self.features))):
            raise ValueError("Invalid contextual model")
        object.__setattr__(self,"w",_matrix(self.w,len(ROLES),len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,len(ROLES)))
    @property
    def parameter_count(self):return len(ROLES)*(len(self.features)+1)
    def active(self,tokens,i,j,index=None):
        if index is None:index={k:v for v,k in enumerate(self.features)}
        return tuple(sorted(index[k] for k in context_features(tokens,i,j,self.mode) if k in index))
    def scores(self,tokens,i,j,index=None):
        a=self.active(tokens,i,j,index)
        # Context-only/length-only evidence cannot license a lexical proposal.
        known=any(not self.features[k].startswith(("ctx:","len:")) for k in a)
        return dict(zip(ROLES,_forward(self.w,self.b,a)[0])),known
    def to_object(self):
        return {"schema":1,"kind":"context_span_softmax","mode":self.mode,"features":list(self.features),"w":[list(r) for r in self.w],"b":list(self.b)}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","b"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="context_span_softmax" or not isinstance(o["features"],list)):
            raise ValueError("Invalid contextual checkpoint")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["b"])


def _targets(roles):return tuple((1/len(roles) if k in roles else 0.) for k in ROLES)


def context_loss_gradient(model,sample):
    if not isinstance(model,ContextNet) or not isinstance(sample,ContextSample):raise TypeError("Expected context model/sample")
    a=model.active(sample.tokens,sample.start,sample.end);p,z,lse=_forward(model.w,model.b,a);q=_targets(sample.roles)
    d=tuple(x-y for x,y in zip(p,q));scale=1/sqrt(len(a)) if a else 0.;active=set(a)
    return lse-fsum(qi*zi for qi,zi in zip(q,z)),{"w":tuple(tuple(x*scale if k in active else 0. for k in range(len(model.features))) for x in d),"b":d}


def train_context(train,validation,*,mode,seed,epochs=12,rate=.2):
    train,validation=tuple(train),tuple(validation)
    if (not train or not validation or not all(isinstance(x,ContextSample) for x in (*train,*validation))
        or set(r for x in train for r in x.roles)!=set(ROLES) or mode not in MODES or type(seed) is not int
        or type(epochs) is not int or not 1<=epochs<=100 or not 0<_float(rate)<=1):raise ValueError("Invalid contextual training")
    # Select features solely by frequency in training occurrences, lexical
    # and context quotas fixed before validation/test.
    keys=Counter(k for s in train for k in context_features(s.tokens,s.start,s.end,mode))
    lex=[x for x in keys if not x.startswith("ctx:")];ctx=[x for x in keys if x.startswith("ctx:")]
    # Identical lexical budget in both branches; context adds at most 1800.
    order=lambda x:(-keys[x],x)
    features=tuple(sorted(sorted(lex,key=order)[:3400]+sorted(ctx,key=order)[:1800]))
    model=ContextNet(mode,features,tuple((0.,)*len(features) for _ in ROLES),(0.,)*len(ROLES))
    index={k:i for i,k in enumerate(features)}
    def prep(rows):return tuple((model.active(r.tokens,r.start,r.end,index),_targets(r.roles)) for r in rows)
    tr,va=prep(train),prep(validation);w=[list(r) for r in model.w];b=list(model.b)
    def loss(rows):return fsum(lse-fsum(qi*zi for qi,zi in zip(q,z)) for a,q in rows for _,z,lse in (_forward(w,b,a),))/len(rows)
    history=[{"epoch":0,"train_ce":loss(tr),"validation_ce":loss(va)}];best=model;be=0;bl=history[0]["validation_ce"]
    rng=Random(seed);order=list(range(len(tr)))
    for e in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,q=tr[i];p,_,_=_forward(w,b,a);scale=1/sqrt(len(a)) if a else 0.
            for j,(v,t) in enumerate(zip(p,q)):
                d=v-t;b[j]-=rate*d
                for k in a:w[j][k]-=rate*d*scale
        tl,vl=loss(tr),loss(va);history.append({"epoch":e,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best,be,bl=ContextNet(mode,features,w,b),e,vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class LatticePolicy:
    minimum:float
    relative_gap:float
    reject_margin:float=0.
    multiple:bool=True
    declared_only:bool=False
    def __post_init__(self):
        for k in ("minimum","relative_gap","reject_margin"):
            v=_float(getattr(self,k))
            if not 0<=v<=1:raise ValueError("Invalid lattice threshold")
            object.__setattr__(self,k,v)
        if type(self.multiple) is not bool or type(self.declared_only) is not bool:raise ValueError("Invalid lattice flags")
    def decide(self,scores,known):
        if (not isinstance(scores,dict) or set(scores)!=set(ROLES) or type(known) is not bool
            or any(not 0<=_float(v)<=1 for v in scores.values()) or abs(fsum(scores.values())-1)>1e-6):raise ValueError("Invalid lattice scores")
        if not known or self.declared_only:return ()
        top=max(scores[r] for r in NONREJECT)
        allowed=tuple(r for r in NONREJECT if scores[r]>=self.minimum and top-scores[r]<=self.relative_gap
                      and scores[r]>scores["reject"] and scores[r]-scores["reject"]>=self.reject_margin)
        if self.multiple:return allowed
        win=tuple(r for r in allowed if scores[r]==top)
        return win if len(win)==1 else ()
    def to_object(self):return {"minimum":self.minimum,"relative_gap":self.relative_gap,"reject_margin":self.reject_margin,"multiple":self.multiple,"declared_only":self.declared_only}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"minimum","relative_gap","reject_margin","multiple","declared_only"}:raise ValueError("Invalid lattice policy schema")
        return cls(**o)


def context_cache(tokens,declared,model=None):
    index={k:i for i,k in enumerate(model.features)} if model else None;out={}
    for i in range(len(tokens)):
        for j in range(i+1,min(len(tokens),i+MAX_SPAN)+1):
            w=tokens[i:j]
            if w[-1] in CONNECTORS:break
            if w in declared:out[i,j]=(declared[w],None,False)
            elif model:
                p,known=model.scores(tokens,i,j,index);out[i,j]=((),p,known)
    return out


def lattice_roles(tokens,cache,policy):
    roles={}
    for (i,j),(rs,s,known) in cache.items():
        if not rs:rs=tuple(r for r in policy.decide(s,known) if valid_role(tokens[i:j],r))
        if rs:roles[i,j]=rs
    return roles


def lattice_result(tokens,roles):
    res=chart_result(tokens,roles)
    # Even an ambiguous candidate list is not an authorization. Diagnostics
    # expose competing lexical labels; no score or state is inferred from them.
    multi=[{"span":[i,j],"roles":list(rs)} for (i,j),rs in sorted(roles.items()) if len(rs)>1]
    return {**res,"lexical_spans":len(roles),"lexical_roles":sum(len(rs) for rs in roles.values()),"multi_role_spans":multi}


@dataclass(frozen=True,slots=True)
class ContextProposer:
    model:ContextNet
    policy:LatticePolicy
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.model,ContextNet) or not isinstance(self.policy,LatticePolicy)
            or not isinstance(self.grammar_sha256,str) or len(self.grammar_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.grammar_sha256)):
            raise ValueError("Invalid context proposer")
    def to_object(self):return {"schema":1,"kind":"context_lattice_proposer","model":self.model.to_object(),"policy":self.policy.to_object(),"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","policy","grammar_sha256"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="context_lattice_proposer"):raise ValueError("Invalid context proposer schema")
        return cls(ContextNet.from_object(o["model"]),LatticePolicy.from_object(o["policy"]),o["grammar_sha256"])
    def propose(self,grammar,contract,text):
        decl=declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError("Grammar fingerprint mismatch")
        try:
            tokens=flat_tokens(text)
            roles=lattice_roles(tokens,context_cache(tokens,decl,self.model),self.policy);res=lattice_result(tokens,roles)
        except ScopeError as e:
            tokens=();res={"status":"abstained","reason":str(e),"candidates":[],"signatures":[],"operations":None,
                           "lexical_spans":0,"lexical_roles":0,"multi_role_spans":[]}
        return {"scope":"experimental_context_lattice_proposal_only","tokens":list(tokens),**res}
