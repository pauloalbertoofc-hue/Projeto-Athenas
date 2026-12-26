"""E-021: explicit bounded operator trees over hypothetical event descriptions.

The grammar is intentionally bracketed, not a parser of unrestricted Portuguese.
No branch is evidence of fact; conditions and modal/negative descendants are
withheld, not evaluated as Boolean truth. Learned marker proposals never emit state.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, log, prod, sqrt
from random import Random
import re

from .event_learning import event_words, temporal_fingerprint
from .portuguese import _words, _digest
from .semantic import _float, _matrix, _vector
from .temporal import EventAlias, TemporalContract

OPS=("negate","report","intend","possible")
LABELS=(*OPS,"unsupported")
BINARY=("then","condition")
MAX_TEXT=512;MAX_TOKENS=128;MAX_DEPTH=8;MAX_NODES=32;MAX_MARKER=6;MAX_FEATURES=8192


class ScopeError(ValueError):
    """A bounded grammar/recognition refusal (not an external execution error)."""


def marker_words(text):
    if not isinstance(text,str) or not 1<=len(text)<=100:raise ValueError("Invalid marker length")
    w=_words(text)
    if len(w)>MAX_MARKER or any(x in ("depois","então","se") for x in w):
        raise ValueError("Invalid operator marker")
    return w


def tokenize_scope(text):
    if not isinstance(text,str) or not 1<=len(text)<=MAX_TEXT:raise ScopeError("text_limit")
    # Validate complete normalized words rather than accepting ignored punctuation.
    pieces=re.findall(r"[^\s()\[\]]+|[()\[\]]",text)
    out=[]
    for p in pieces:
        if p in ("(",")","[","]"):out.append(p)
        else:
            try:w=_words(p)
            except ValueError as err:raise ScopeError("invalid_token") from err
            if len(w)!=1:raise ScopeError("invalid_token")
            out.extend(w)
    if not out or len(out)>MAX_TOKENS:raise ScopeError("token_limit")
    return tuple(out)


@dataclass(frozen=True,slots=True)
class OperatorGrammar:
    aliases:tuple[tuple[tuple[str,...],str],...]
    contract_sha256:str

    def __post_init__(self):
        if (not isinstance(self.aliases,tuple) or not 4<=len(self.aliases)<=64
            or not isinstance(self.contract_sha256,str) or len(self.contract_sha256)!=64
            or any(c not in "0123456789abcdef" for c in self.contract_sha256)):
            raise ValueError("Invalid operator grammar")
        seen=set();labels=set()
        for row in self.aliases:
            if not isinstance(row,tuple) or len(row)!=2:raise ValueError("Invalid operator alias")
            w,k=row
            if (not isinstance(w,tuple) or not all(isinstance(x,str) for x in w)
                or marker_words(" ".join(w))!=w or k not in OPS or w in seen):
                raise ValueError("Invalid/duplicate operator alias")
            seen.add(w);labels.add(k)
        if labels!=set(OPS):raise ValueError("Incomplete operator grammar")

    def to_object(self):
        return {"schema":1,"kind":"explicit_operator_grammar","contract_sha256":self.contract_sha256,
                "aliases":[{"phrase":" ".join(w),"operator":k} for w,k in self.aliases]}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","contract_sha256","aliases"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="explicit_operator_grammar"
            or not isinstance(o["aliases"],list) or not 4<=len(o["aliases"])<=64):
            raise ValueError("Invalid explicit grammar schema")
        rows=[]
        for r in o["aliases"]:
            if not isinstance(r,dict) or set(r)!={"phrase","operator"}:raise ValueError("Invalid operator alias schema")
            rows.append((marker_words(r["phrase"]),r["operator"]))
        return cls(tuple(rows),o["contract_sha256"])


@dataclass(frozen=True,slots=True)
class ScopeNode:
    kind:str
    span:tuple[int,int]
    phrase:str|None=None
    marker:str|None=None
    children:tuple[ScopeNode,...]=()

    def __post_init__(self):
        if (self.kind not in ("event",*OPS,*BINARY) or not isinstance(self.span,tuple) or len(self.span)!=2
            or any(type(x) is not int for x in self.span) or not 0<=self.span[0]<self.span[1]<=MAX_TOKENS
            or not isinstance(self.children,tuple) or not all(isinstance(x,ScopeNode) for x in self.children)):
            raise ValueError("Invalid operator node")
        if self.kind=="event":
            if self.marker is not None or self.children or not isinstance(self.phrase,str) or " ".join(event_words(self.phrase))!=self.phrase:
                raise ValueError("Invalid event node")
        elif self.kind in OPS:
            if self.phrase is not None or len(self.children)!=1 or not isinstance(self.marker,str) or " ".join(marker_words(self.marker))!=self.marker:
                raise ValueError("Invalid unary node")
        elif self.phrase is not None or self.marker is not None or len(self.children)!=2:
            raise ValueError("Invalid binary node")
        prev=self.span[0]
        for c in self.children:
            if not prev<=c.span[0]<c.span[1]<self.span[1] or c.span[0]<=self.span[0]:raise ValueError("Invalid child span")
            prev=c.span[1]

    def to_object(self):
        return {"kind":self.kind,"span":list(self.span),"phrase":self.phrase,"marker":self.marker,
                "children":[x.to_object() for x in self.children]}

    @classmethod
    def from_object(cls,obj):
        count=0
        def node(o,depth):
            nonlocal count
            count+=1
            if (depth>MAX_DEPTH or count>MAX_NODES or not isinstance(o,dict)
                or set(o)!={"kind","span","phrase","marker","children"} or not isinstance(o["span"],list)
                or not isinstance(o["children"],list) or len(o["children"])>2):raise ValueError("Invalid tree schema/limit")
            return cls(o["kind"],tuple(o["span"]),o["phrase"],o["marker"],tuple(node(c,depth+1) for c in o["children"]))
        return node(obj,1)


class _Parser:
    def __init__(self,tokens,grammar,resolver):
        self.tokens=tokens;self.aliases=dict(grammar.aliases);self.resolver=resolver;self.i=0;self.count=0
    def peek(self):return self.tokens[self.i] if self.i<len(self.tokens) else None
    def take(self,x):
        if self.peek()!=x:raise ScopeError("expected_"+{"(":"open_group",")":"close_group","[":"open_atom","]":"close_atom"}.get(x,x))
        self.i+=1
    def group(self,depth):
        self.take("(");node=self.expr(depth);self.take(")");return node
    def expr(self,depth):
        self.count+=1
        if self.count>MAX_NODES or depth>MAX_DEPTH:raise ScopeError("tree_limit")
        start=self.i;first=self.peek()
        if first=="[":
            self.i+=1;begin=self.i
            while self.peek() not in (None,"[","]","(",")"):self.i+=1
            words=self.tokens[begin:self.i];self.take("]")
            phrase=" ".join(words)
            try:event_words(phrase)
            except ValueError as e:raise ScopeError("invalid_event_atom") from e
            return ScopeNode("event",(start,self.i),phrase=phrase)
        if first=="(":
            left=self.group(depth+1);self.take("depois");right=self.group(depth+1)
            return ScopeNode("then",(start,self.i),children=(left,right))
        if first=="se":
            self.i+=1;left=self.group(depth+1);self.take("então");right=self.group(depth+1)
            return ScopeNode("condition",(start,self.i),children=(left,right))
        # The marker is exactly the string preceding the opening parenthesis.
        while self.peek() not in (None,"(",")","[","]") and self.i-start<=MAX_MARKER:self.i+=1
        words=self.tokens[start:self.i]
        if self.peek()!="(" or not words or len(words)>MAX_MARKER:raise ScopeError("explicit_scope_required")
        try:marker_words(" ".join(words))
        except ValueError as e:raise ScopeError("invalid_operator_marker") from e
        k=self.aliases.get(words)
        if k is None and self.resolver is not None:k=self.resolver(words)
        if k not in OPS:raise ScopeError("unknown_operator")
        child=self.group(depth+1)
        return ScopeNode(k,(start,self.i),marker=" ".join(words),children=(child,))


def parse_scope(grammar,text,*,resolver=None):
    if not isinstance(grammar,OperatorGrammar):raise TypeError("Expected operator grammar")
    p=_Parser(tokenize_scope(text),grammar,resolver);node=p.expr(1)
    if p.peek() is not None:raise ScopeError("trailing_tokens")
    return node


def evaluate_tree(grammar,contract,tree,arity,initial=None,*,resolver=None):
    """Deterministic hypothetical interpretation; resolver is for offline oracle/evaluation."""
    if not isinstance(grammar,OperatorGrammar) or not isinstance(contract,TemporalContract) or grammar.contract_sha256!=temporal_fingerprint(contract):
        raise ValueError("Operator grammar / temporal contract fingerprint mismatch")
    if not isinstance(tree,ScopeNode):raise TypeError("Expected operator tree")
    state=contract.initial_state(arity,initial);start={k:v.value for k,v in sorted(state.items())}
    # Bound even externally constructed nodes before recursive serialization.
    pending=[(tree,1)];count=0
    while pending:
        n,depth=pending.pop();count+=1
        if count>MAX_NODES or depth>MAX_DEPTH:raise ScopeError("tree_limit")
        pending.extend((c,depth+1) for c in n.children)
    tree=ScopeNode.from_object(tree.to_object())
    alias={(a.arity,a.words):a for a in contract.aliases};resolved={}
    def bind(n):
        if n.kind=="event":
            words=event_words(n.phrase);a=alias.get((arity,words))
            if a is None and resolver is not None:a=resolver(words,arity)
            if a is None:raise ScopeError("unknown_event_atom")
            if (not isinstance(a,EventAlias) or a.arity!=arity or a.words!=words or a.predicate not in state):
                raise ValueError("Resolved event violates operator contract")
            resolved[n.span]=a
        for c in n.children:bind(c)
    bind(tree) # all leaves first, even in withheld subtrees; failure never emits partial states.
    trace=[]
    def walk(n,blockers):
        if n.kind=="event":
            a=resolved[n.span];before=state[a.predicate];after=before if blockers else a.effect;state[a.predicate]=after
            trace.append({"leaf_span":list(n.span),"event":n.phrase,"predicate":a.predicate,"effect":a.effect.value,
                          "before":before.value,"after":after.value,"applied":not blockers,"blocked_by":list(blockers)})
        elif n.kind=="then":
            for c in n.children:walk(c,blockers)
        elif n.kind=="condition":
            for c,branch in zip(n.children,("antecedent","consequent")):
                walk(c,(*blockers,{"operator":"condition","span":list(n.span),"branch":branch}))
        else:
            walk(n.children[0],(*blockers,{"operator":n.kind,"span":list(n.span),"marker":n.marker}))
    walk(tree,())
    return {"status":"interpreted","scope":"hypothetical_explicit_operator_tree_only","reason":None,"arity":arity,
            "tree":tree.to_object(),"initial":start,"terminal":{k:v.value for k,v in sorted(state.items())},"trace":trace}


def interpret_operator_state(grammar,contract,text,arity,initial=None):
    if not isinstance(grammar,OperatorGrammar) or not isinstance(contract,TemporalContract) or grammar.contract_sha256!=temporal_fingerprint(contract):
        raise ValueError("Operator grammar / temporal contract fingerprint mismatch")
    start={k:v.value for k,v in sorted(contract.initial_state(arity,initial).items())}
    try:return evaluate_tree(grammar,contract,parse_scope(grammar,text),arity,initial)
    except ScopeError as e:
        return {"status":"abstained","scope":"hypothetical_explicit_operator_tree_only","reason":str(e),
                "arity":arity,"tree":None,"initial":start,"terminal":None,"trace":[]}


def marker_features(text,mode):
    if mode not in ("word","subword"):raise ValueError("Invalid marker mode")
    words=marker_words(text);keys={"w:"+w for w in words}
    keys.update("b:"+a+" "+b for a,b in zip(words,words[1:]));keys.add("first:"+words[0])
    if mode=="subword":
        for w in words:
            p="^"+w+"$"
            keys.update("c:"+p[i:i+n] for n in (2,3,4) for i in range(len(p)-n+1))
    return frozenset(keys)


def _active(text,mode,index):return tuple(sorted(index[k] for k in marker_features(text,mode) if k in index))

def _forward(w,b,a):
    scale=1/sqrt(len(a)) if a else 0.;z=tuple(bi+scale*fsum(row[i] for i in a) for row,bi in zip(w,b))
    m=max(z);ex=tuple(exp(q-m) for q in z);den=fsum(ex)
    return tuple(q/den for q in ex),z,m+log(den)


@dataclass(frozen=True,slots=True)
class MarkerSample:
    text:str
    label:str
    def __post_init__(self):
        marker_words(self.text)
        if self.label not in LABELS:raise ValueError("Invalid marker label")


@dataclass(frozen=True,slots=True)
class MarkerNet:
    mode:str
    features:tuple[str,...]
    w:tuple[tuple[float,...],...]
    b:tuple[float,...]
    def __post_init__(self):
        if (self.mode not in ("word","subword") or not isinstance(self.features,tuple) or not 1<=len(self.features)<=MAX_FEATURES
            or not all(isinstance(k,str) and 1<=len(k)<=110 for k in self.features)
            or tuple(sorted(set(self.features)))!=self.features):raise ValueError("Invalid marker vocabulary")
        object.__setattr__(self,"w",_matrix(self.w,len(LABELS),len(self.features)))
        object.__setattr__(self,"b",_vector(self.b,len(LABELS)))
    @property
    def parameter_count(self):return len(LABELS)*(len(self.features)+1)
    def scores(self,text):
        a=_active(text,self.mode,{k:i for i,k in enumerate(self.features)});p,_,_=_forward(self.w,self.b,a)
        return dict(zip(LABELS,p)),bool(a)
    def to_object(self):
        return {"schema":1,"kind":"operator_marker_softmax","mode":self.mode,"features":list(self.features),
                "w":[list(r) for r in self.w],"b":list(self.b)}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","mode","features","w","b"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="operator_marker_softmax" or not isinstance(o["features"],list)):
            raise ValueError("Invalid marker model schema")
        return cls(o["mode"],tuple(o["features"]),o["w"],o["b"])


def marker_loss_gradient(model,sample):
    if not isinstance(model,MarkerNet) or not isinstance(sample,MarkerSample):raise TypeError("Expected marker model and sample")
    a=_active(sample.text,model.mode,{k:i for i,k in enumerate(model.features)});p,z,lse=_forward(model.w,model.b,a)
    t=LABELS.index(sample.label);d=tuple(q-(i==t) for i,q in enumerate(p));scale=1/sqrt(len(a)) if a else 0.;aset=set(a)
    return lse-z[t],{"w":tuple(tuple(x*scale if j in aset else 0. for j in range(len(model.features))) for x in d),"b":d}


def train_marker(train,validation,*,mode,seed,epochs=60,rate=.3):
    train=tuple(train);validation=tuple(validation)
    if (not train or not validation or not all(isinstance(x,MarkerSample) for x in (*train,*validation))
        or {x.label for x in train}!=set(LABELS) or type(seed) is not int or type(epochs) is not int or not 1<=epochs<=200
        or not 0<_float(rate)<=1):raise ValueError("Invalid marker training")
    f=tuple(sorted(set().union(*(marker_features(x.text,mode) for x in train))));idx={k:i for i,k in enumerate(f)}
    m=MarkerNet(mode,f,tuple((0.,)*len(f) for _ in LABELS),(0.,)*len(LABELS))
    def prep(data):return tuple((_active(x.text,mode,idx),LABELS.index(x.label)) for x in data)
    tr,va=prep(train),prep(validation);w=[list(r) for r in m.w];b=list(m.b)
    def ev(data):
        losses=[]
        for a,t in data:
            _,z,lse=_forward(w,b,a);losses.append(lse-z[t])
        return fsum(losses)/len(losses)
    history=[{"epoch":0,"train_ce":ev(tr),"validation_ce":ev(va)}]
    best=m;be=0;bl=history[0]["validation_ce"];rng=Random(seed);order=list(range(len(tr)))
    for e in range(1,epochs+1):
        rng.shuffle(order)
        for i in order:
            a,t=tr[i];p,_,_=_forward(w,b,a);s=1/sqrt(len(a)) if a else 0.
            for j,q in enumerate(p):
                d=q-(j==t);b[j]-=rate*d
                for k in a:w[j][k]-=rate*d*s
        tl,vl=ev(tr),ev(va);history.append({"epoch":e,"train_ce":tl,"validation_ce":vl})
        if vl<bl:best=MarkerNet(mode,f,w,b);be=e;bl=vl
    return best,be,tuple(history)


@dataclass(frozen=True,slots=True)
class MarkerPolicy:
    confidence:float
    margin:float
    always_abstain:bool=False
    def __post_init__(self):
        a,b=_float(self.confidence),_float(self.margin)
        if not 0<=a<=1 or not 0<=b<=1 or type(self.always_abstain) is not bool:raise ValueError("Invalid marker policy")
        object.__setattr__(self,"confidence",a);object.__setattr__(self,"margin",b)
    def decide(self,scores,lexical):
        if (not isinstance(scores,dict) or set(scores)!=set(LABELS) or type(lexical) is not bool
            or any(not 0<=_float(v)<=1 for v in scores.values()) or abs(fsum(scores.values())-1)>1e-6):
            raise ValueError("Invalid marker scores")
        ranked=sorted(LABELS,key=lambda k:-scores[k]);k=ranked[0];q=scores[k];margin=q-scores[ranked[1]]
        if not lexical or self.always_abstain or k=="unsupported" or margin<=0 or q<self.confidence or margin<self.margin:
            return None,q,margin
        return k,q,margin
    def to_object(self):return {"confidence":self.confidence,"margin":self.margin,"always_abstain":self.always_abstain}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"confidence","margin","always_abstain"}:raise ValueError("Invalid marker policy schema")
        return cls(o["confidence"],o["margin"],o["always_abstain"])


@dataclass(frozen=True,slots=True)
class TreePolicy:
    minimum_product:float
    learned_abstain:bool=False
    def __post_init__(self):
        p=_float(self.minimum_product)
        if not 0<=p<=1 or type(self.learned_abstain) is not bool:raise ValueError("Invalid tree policy")
        object.__setattr__(self,"minimum_product",p)
    def decide(self,values):
        values=tuple(_float(x) for x in values)
        if any(not 0<=x<=1 for x in values):raise ValueError("Invalid marker confidence")
        score=prod(values)
        return (not values or (not self.learned_abstain and score>=self.minimum_product)),score
    def to_object(self):return {"minimum_product":self.minimum_product,"learned_abstain":self.learned_abstain}
    @classmethod
    def from_object(cls,o):
        if not isinstance(o,dict) or set(o)!={"minimum_product","learned_abstain"}:raise ValueError("Invalid tree policy schema")
        return cls(o["minimum_product"],o["learned_abstain"])


@dataclass(frozen=True,slots=True)
class OperatorProposer:
    model:MarkerNet
    marker_policy:MarkerPolicy
    tree_policy:TreePolicy
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.model,MarkerNet) or not isinstance(self.marker_policy,MarkerPolicy) or not isinstance(self.tree_policy,TreePolicy)
            or not isinstance(self.grammar_sha256,str) or len(self.grammar_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.grammar_sha256)):
            raise ValueError("Invalid operator proposer checkpoint")
    def to_object(self):
        return {"schema":1,"kind":"operator_tree_proposer","model":self.model.to_object(),
                "marker_policy":self.marker_policy.to_object(),"tree_policy":self.tree_policy.to_object(),"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","marker_policy","tree_policy","grammar_sha256"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="operator_tree_proposer"):raise ValueError("Invalid operator proposer schema")
        return cls(MarkerNet.from_object(o["model"]),MarkerPolicy.from_object(o["marker_policy"]),TreePolicy.from_object(o["tree_policy"]),o["grammar_sha256"])
    def propose(self,grammar,text):
        if not isinstance(grammar,OperatorGrammar) or _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError("Operator grammar fingerprint mismatch")
        details=[]
        def resolve(words):
            phrase=" ".join(words);scores,known=self.model.scores(phrase);k,q,m=self.marker_policy.decide(scores,known)
            details.append({"marker":phrase,"label":k,"confidence":q,"margin":m,"scores":scores})
            return k
        try:
            tree=parse_scope(grammar,text,resolver=resolve)
            ok,score=self.tree_policy.decide(d["confidence"] for d in details)
            if not ok:raise ScopeError("tree_policy_rejected")
            return {"status":"proposed","scope":"experimental_operator_tree_proposal_only","tree":tree.to_object(),
                    "reason":None,"learned_markers":details,"tree_score":score}
        except ScopeError as e:
            return {"status":"abstained","scope":"experimental_operator_tree_proposal_only","tree":None,
                    "reason":str(e),"learned_markers":details,"tree_score":None}
