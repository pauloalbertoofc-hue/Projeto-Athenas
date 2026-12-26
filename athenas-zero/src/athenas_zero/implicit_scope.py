"""E-022: bounded exhaustive chart over learned lexical span proposals.

A flat artificial grammar, not unrestricted Portuguese. Every surviving parse
is surfaced; never execute states or choose among grammatical alternatives.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import exp, fsum, log, sqrt
from random import Random
from .operator_scope import OPS, OperatorGrammar, ScopeError, marker_words
from .event_learning import event_words, temporal_fingerprint
from .temporal import TemporalContract
from .portuguese import _words, _digest
from .semantic import _float, _matrix, _vector

ROLES=("event", *OPS, "reject")
CONNECTORS=frozenset(("se","então","depois"))
MAX_WORDS=40
MAX_SPAN=8
MAX_ALTERNATIVES=24
MAX_OPERATIONS=60000
MAX_FEATURES=12000


def flat_tokens(text):
    if not isinstance(text,str) or not 1<=len(text)<=512:raise ScopeError("text_limit")
    try:tokens=_words(text)
    except ValueError as e:raise ScopeError("flat_words_required") from e
    if len(tokens)>MAX_WORDS:raise ScopeError("token_limit")
    return tokens


def span_features(words,mode):
    if mode not in ("word","subword") or not isinstance(words,tuple) or not 1<=len(words)<=MAX_SPAN or any(w in CONNECTORS for w in words):
        raise ValueError("Invalid span")
    if _words(" ".join(words))!=words:raise ValueError("Invalid normalized words")
    keys={"len:"+str(len(words)), "first:"+words[0],"last:"+words[-1]}
    keys.update("w:"+w for w in words)
    keys.update("b:"+a+" "+b for a,b in zip(words,words[1:]))
    if mode=="subword":
        for i,w in enumerate(words):
            pos=("first" if i==0 else "last" if i==len(words)-1 else "middle")
            p="^"+w+"$"
            for n in (2,3,4):
                for j in range(len(p)-n+1):
                    c=p[j:j+n];keys.add("c:"+c);keys.add(pos+":"+c)
    return frozenset(keys)


def _forward(w,b,a):
    scale=1/sqrt(len(a)) if a else 0.
    z=tuple(v+scale*fsum(row[i] for i in a) for row,v in zip(w,b))
    m=max(z);e=tuple(exp(x-m) for x in z);s=fsum(e)
    return tuple(x/s for x in e),z,m+log(s)


@dataclass(frozen=True,slots=True)
class SpanSample:
    words:tuple[str,...]
    role:str
    def __post_init__(self):
        span_features(self.words,"word")
        if self.role not in ROLES:raise ValueError("Invalid span role")


@dataclass(frozen=True,slots=True)
class SpanNet:
    mode:str
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    def __post_init__(self):
        if (self.mode not in ("word","subword") or not isinstance(self.features,tuple) or not 1<=len(self.features)<=MAX_FEATURES
            or any(not isinstance(x,str) or not 1<=len(x)<=512 for x in self.features)
            or tuple(sorted(set(self.features)))!=self.features):raise ValueError("Invalid span features")
        object.__setattr__(self,"w",_matrix(self.w,len(ROLES),len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,len(ROLES)))
    @property
    def parameter_count(self):return len(ROLES)*(len(self.features)+1)
    def active(self,words,index=None):
        if index is None:index={k:i for i,k in enumerate(self.features)}
        return tuple(sorted(index[k] for k in span_features(words,self.mode) if k in index))
    def scores(self,words,index=None):
        a=self.active(words,index)
        # Length alone is not lexical evidence.
        known=any(not self.features[i].startswith("len:") for i in a)
        return dict(zip(ROLES,_forward(self.w,self.b,a)[0])),known
    def to_object(self):
        return {"schema":1,"kind":"flat_span_softmax","mode":self.mode,"features":list(self.features),"w":[list(x) for x in self.w],"b":list(self.b)}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","b"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="flat_span_softmax" or not isinstance(o["features"],list)):raise ValueError("Invalid span model")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["b"])


def span_loss_gradient(model,sample):
    if not isinstance(model,SpanNet) or not isinstance(sample,SpanSample):raise TypeError("Expected span model/sample")
    a=model.active(sample.words);p,z,lse=_forward(model.w,model.b,a);t=ROLES.index(sample.role)
    d=tuple(q-(i==t) for i,q in enumerate(p));s=1/sqrt(len(a)) if a else 0.;active=set(a)
    return lse-z[t],{"w":tuple(tuple(x*s if j in active else 0. for j in range(len(model.features))) for x in d),"b":d}


def train_spans(train,validation,*,mode,seed,epochs=24,rate=.2):
    train,validation=tuple(train),tuple(validation)
    if (not train or not validation or not all(isinstance(s,SpanSample) for s in (*train,*validation))
        or {s.role for s in train}!=set(ROLES) or type(seed) is not int or type(epochs) is not int or not 1<=epochs<=100 or not 0<_float(rate)<=1):
        raise ValueError("Invalid span training")
    features=tuple(sorted(set().union(*(span_features(s.words,mode) for s in train))))
    model=SpanNet(mode,features,tuple((0.,)*len(features) for _ in ROLES),(0.,)*len(ROLES));index={k:i for i,k in enumerate(features)}
    def prepare(rows):return tuple((model.active(r.words,index),ROLES.index(r.role)) for r in rows)
    tr,va=prepare(train),prepare(validation);w=[list(r) for r in model.w];b=list(model.b)
    def loss(rows):
        return fsum(lse-z[t] for a,t in rows for _,z,lse in (_forward(w,b,a),))/len(rows)
    history=[{"epoch":0,"train_ce":loss(tr),"validation_ce":loss(va)}]
    best,be,bl=model,0,history[0]["validation_ce"];rng=Random(seed);order=list(range(len(tr)))
    for e in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,t=tr[i];p,_,_=_forward(w,b,a);s=1/sqrt(len(a)) if a else 0.
            for j,q in enumerate(p):
                d=q-(j==t);b[j]-=rate*d
                for k in a:w[j][k]-=rate*d*s
        tl,vl=loss(tr),loss(va);history.append({"epoch":e,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best,be,bl=SpanNet(mode,features,w,b),e,vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class SpanPolicy:
    confidence:float
    margin:float
    declared_only:bool=False
    def __post_init__(self):
        c,m=_float(self.confidence),_float(self.margin)
        if not 0<=c<=1 or not 0<=m<=1 or type(self.declared_only) is not bool:raise ValueError("Invalid span policy")
        object.__setattr__(self,"confidence",c);object.__setattr__(self,"margin",m)
    def decide(self,scores,known):
        if (not isinstance(scores,dict) or set(scores)!=set(ROLES) or type(known) is not bool
            or any(not 0<=_float(v)<=1 for v in scores.values()) or abs(fsum(scores.values())-1)>1e-6):raise ValueError("Invalid span scores")
        rank=sorted(ROLES,key=lambda r:-scores[r]);r=rank[0];p=scores[r];m=p-scores[rank[1]]
        return r if known and not self.declared_only and r!="reject" and m>0 and p>=self.confidence and m>=self.margin else None
    def to_object(self):return {"confidence":self.confidence,"margin":self.margin,"declared_only":self.declared_only}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"confidence","margin","declared_only"}:raise ValueError("Invalid span policy schema")
        return cls(**o)


@dataclass(frozen=True,slots=True)
class FlatNode:
    kind:str
    start:int
    end:int
    children:tuple[FlatNode,...]=()
    @property
    def signature(self):
        return self.kind+":"+str(self.start)+":"+str(self.end)+("("+",".join(c.signature for c in self.children)+")" if self.children else "")
    def to_object(self,tokens):
        return {"kind":self.kind,"span":[self.start,self.end],
                "phrase":" ".join(tokens[self.start:self.end]) if self.kind=="event" else None,
                "marker":" ".join(tokens[self.start:self.children[0].start]) if self.kind in OPS else None,
                "children":[c.to_object(tokens) for c in self.children]}


def valid_role(words,role):
    try:
        if role=="event":event_words(" ".join(words))
        elif role in OPS:marker_words(" ".join(words))
        else:return False
        return True
    except ValueError:return False


def chart(tokens,roles,*,limit=MAX_ALTERNATIVES,operation_limit=MAX_OPERATIONS):
    """Exact within bounds, otherwise raises; no beam or silent pruning.

    roles maps (start,end) to one or multiple lexical roles. No epsilon rules.
    Every recursive child is strictly shorter. Cap every cell, not just root.
    """
    if (not isinstance(tokens,tuple) or not 1<=len(tokens)<=MAX_WORDS or not isinstance(roles,dict)
        or type(limit) is not int or not 1<=limit<=MAX_ALTERNATIVES or type(operation_limit) is not int or not 1<=operation_limit<=MAX_OPERATIONS):
        raise ValueError("Invalid chart input")
    n=len(tokens)
    for (i,j),rs in roles.items():
        if not 0<=i<j<=n or j-i>MAX_SPAN or any(w in CONNECTORS for w in tokens[i:j]) or not rs or any(not valid_role(tokens[i:j],r) for r in rs):raise ValueError("Invalid chart lexical role")
    cells={};operations=0
    for length in range(1,n+1):
        for i in range(n-length+1):
            j=i+length;out={}
            def add(kind,children=()):
                nonlocal operations
                operations+=1
                if operations>operation_limit:raise ScopeError("chart_operation_limit")
                node=FlatNode(kind,i,j,children);out[node.signature]=node
                if len(out)>limit:raise ScopeError("chart_alternative_limit")
            if "event" in roles.get((i,j),()):add("event")
            for k in range(i+1,min(j,i+MAX_SPAN+1)):
                for r in roles.get((i,k),()):
                    if r in OPS:
                        for c in cells[k,j]:add(r,(c,))
            for k in range(i+1,j-1):
                if tokens[k]=="depois":
                    for a in cells[i,k]:
                        for b in cells[k+1,j]:add("then",(a,b))
                elif tokens[i]=="se" and k>i+1 and tokens[k]=="então":
                    for a in cells[i+1,k]:
                        for b in cells[k+1,j]:add("condition",(a,b))
            cells[i,j]=tuple(out[key] for key in sorted(out))
    return cells[0,n],operations


def declared_roles(grammar,contract):
    if not isinstance(grammar,OperatorGrammar) or not isinstance(contract,TemporalContract) or grammar.contract_sha256!=temporal_fingerprint(contract):raise ValueError("Grammar / contract mismatch")
    d={}
    for w,r in (*grammar.aliases,*((a.words,"event") for a in contract.aliases)):
        d.setdefault(w,set()).add(r)
    return {w:tuple(sorted(rs)) for w,rs in d.items()}


def span_cache(tokens,declared,model=None):
    idx={k:i for i,k in enumerate(model.features)} if model else None
    out={}
    for i in range(len(tokens)):
        for j in range(i+1,min(len(tokens),i+MAX_SPAN)+1):
            words=tokens[i:j]
            if words[-1] in CONNECTORS:break
            if words in declared:out[i,j]=(declared[words],None,False)
            elif model is not None:
                s,known=model.scores(words,idx);out[i,j]=((),s,known)
    return out


def select_roles(tokens,cache,policy):
    out={}
    for (i,j),(rs,s,known) in cache.items():
        if not rs:
            r=policy.decide(s,known);rs=(r,) if r and valid_role(tokens[i:j],r) else ()
        if rs:out[i,j]=rs
    return out


def chart_result(tokens,roles):
    try:
        trees,operations=chart(tokens,roles)
    except ScopeError as e:return {"status":"abstained","reason":str(e),"candidates":[],"signatures":[],"operations":None}
    signatures=[t.signature for t in trees]
    return {"status":"proposed" if len(trees)==1 else "ambiguous" if trees else "abstained",
            "reason":None if len(trees)==1 else "multiple_complete_parses" if trees else "no_complete_parse",
            "candidates":[t.to_object(tokens) for t in trees],"signatures":signatures,"operations":operations}


@dataclass(frozen=True,slots=True)
class ImplicitProposer:
    model:SpanNet
    policy:SpanPolicy
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.model,SpanNet) or not isinstance(self.policy,SpanPolicy) or not isinstance(self.grammar_sha256,str)
            or len(self.grammar_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.grammar_sha256)):raise ValueError("Invalid implicit checkpoint")
    def to_object(self):
        return {"schema":1,"kind":"implicit_scope_proposer","model":self.model.to_object(),"policy":self.policy.to_object(),"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","policy","grammar_sha256"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="implicit_scope_proposer"):raise ValueError("Invalid implicit checkpoint schema")
        return cls(SpanNet.from_object(o["model"]),SpanPolicy.from_object(o["policy"]),o["grammar_sha256"])
    def propose(self,grammar,contract,text):
        declared=declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError("Grammar fingerprint mismatch")
        try:
            tokens=flat_tokens(text);roles=select_roles(tokens,span_cache(tokens,declared,self.model),self.policy)
            result=chart_result(tokens,roles)
        except ScopeError as e:
            tokens=();result={"status":"abstained","reason":str(e),"candidates":[],"signatures":[],"operations":None}
        return {"scope":"experimental_flat_parse_proposal_only","tokens":list(tokens),**result}
