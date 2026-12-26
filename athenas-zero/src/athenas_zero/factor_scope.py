"""E-027 local invariance and factorized frame licensing for controlled spans.

This is a deliberately closed operational vocabulary. The frame support is
learned from annotated positive event spans, not a Portuguese dictionary.
"""
from __future__ import annotations
from dataclasses import dataclass
from math import sqrt
from .implicit_scope import CONNECTORS,MAX_SPAN,MAX_WORDS,flat_tokens,declared_roles,valid_role,chart
from .operator_scope import ScopeError
from .structured_scope import MAX_GROUPS,SetNet,SetPolicy,group_trees,subset_options,declared_result,reviewed_result,result
from .recovery import LABELS,RoleNet,role_features
from .completeness import CompletenessNet,GuardPolicy,sigmoid,guard_features
from .semantic import _float
from .portuguese import _digest

ARTICLES=frozenset(("a","o","as","os","um","uma"))
RELATIONS=frozenset(("no","na","nos","nas","do","da","dos","das","em","de"))
FRAME_LIMIT=3000
MODES=("context","local","score","factor")


def local_features(tokens,i,j):
    if not isinstance(tokens,tuple) or not 0<=i<j<=len(tokens) or j-i>MAX_SPAN:raise ValueError("Invalid local span")
    w=tokens[i:j]
    return tuple(k for k in role_features(w,0,len(w)) if not k.startswith(("edge:","left:","right:","leftfirst:","lastright:")))


def frame_key(words):
    """Syntactic hypothesis: prefix + article/object/relation/place.

    A report compound may contain que; use the first word after the last que
    as the inner nucleus and preserve the outer prefix separately. No list of
    known event verbs or licensed objects is hard-coded.
    """
    if (not isinstance(words,tuple) or not 5<=len(words)<=MAX_SPAN or words[-4] not in ARTICLES
            or words[-2] not in RELATIONS or any(w in CONNECTORS for w in words)):return None
    front=words[:-4];cuts=[i for i,w in enumerate(front) if w=="que"]
    z=cuts[-1]+1 if cuts else 0
    if z>=len(front):return None
    return (front[0][:4],front[z][:4],words[-4],words[-3],words[-2])


def frame_features(words):
    key=frame_key(words)
    if key is None:return None
    outer,inner,det,obj,rel=key;front=words[:-4]
    return tuple(sorted({"bias","outer:"+outer,"inner:"+inner,"article:"+det,"object:"+obj,"relation:"+rel,
                         "object_prefix:"+obj[:4],"object_suffix:"+obj[-4:],"outer_inner:"+outer+"|"+inner,
                         "pair:"+inner+"|"+obj,"compound_pair:"+outer+"|"+inner+"|"+obj,
                         "frame:"+"|".join(key),"length:"+str(len(words)),"prefix_length:"+str(len(front)),
                         "has_que:"+str("que" in front)}))


def build_support(positive_words):
    return tuple(sorted({k for w in positive_words for k in (frame_key(w),) if k is not None}))


@dataclass(frozen=True,slots=True)
class FrameGate:
    model:CompletenessNet
    support:tuple[tuple[str,...],...]
    threshold:float
    def __post_init__(self):
        if (not isinstance(self.model,CompletenessNet) or self.model.mode!="competitive"
            or not isinstance(self.support,tuple) or not 1<=len(self.support)<=FRAME_LIMIT
            or any(not isinstance(k,tuple) or len(k)!=5 or any(not isinstance(x,str) or not x or len(x)>100 for x in k)
                   or k[2] not in ARTICLES or k[4] not in RELATIONS for k in self.support)
            or tuple(sorted(set(self.support)))!=self.support or not 0<=_float(self.threshold)<=1):raise ValueError("Invalid frame gate")
        object.__setattr__(self,"threshold",float(self.threshold))
    def evidence(self,words,support=None):
        key=frame_key(words);features=frame_features(words)
        if key is None:return None,None,False
        return key,self.model.score(features),key in (set(self.support) if support is None else support)
    def to_object(self):return {"schema":1,"kind":"learned_frame_gate","model":self.model.to_object(),"support":[list(k) for k in self.support],"threshold":self.threshold}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","model","support","threshold"} or type(o["schema"]) is not int
            or o["schema"]!=1 or o["kind"]!="learned_frame_gate" or not isinstance(o["support"],list)
            or not all(isinstance(k,list) for k in o["support"])):raise ValueError("Invalid frame gate schema")
        return cls(CompletenessNet.from_object(o["model"]),tuple(tuple(k) for k in o["support"]),o["threshold"])


def factor_cache(tokens,declared,model,gate,*,context=False):
    idx={k:i for i,k in enumerate(model.features)};support=set(gate.support);out={}
    for i in range(len(tokens)):
        for j in range(i+1,min(len(tokens),i+MAX_SPAN)+1):
            w=tokens[i:j]
            if w[-1] in CONNECTORS:break
            if w in declared:out[i,j]=(declared[w],None,False,None,None,False);continue
            keys=role_features(tokens,i,j) if context else local_features(tokens,i,j)
            known=any(k.startswith(("stem:","firstchar:","first:")) and k in idx for k in keys)
            p=dict(zip(LABELS,map(sigmoid,model.logits(keys,idx))))
            key,f,supported=gate.evidence(w,support)
            out[i,j]=((),p,known,key,f,supported)
    return out


def factor_roles(tokens,cache,threshold,gate_threshold,mode):
    if mode not in MODES or not 0<=_float(threshold)<=1 or not 0<=_float(gate_threshold)<=1:raise ValueError("Invalid factor policy")
    roles={}
    for (i,j),(decl,p,known,key,f,supported) in cache.items():
        if decl:roles[i,j]=decl;continue
        if not known:continue
        event_ok=(mode in ("context","local") or (f is not None and f>=gate_threshold and (mode=="score" or supported)))
        rs=tuple(k for k in LABELS if p[k]>=threshold and valid_role(tokens[i:j],k) and (k!="event" or event_ok))
        if rs:roles[i,j]=rs
    return roles


def factor_envelope(tokens,cache,threshold,gate_threshold,mode):
    roles=factor_roles(tokens,cache,threshold,gate_threshold,mode)
    # Old group descriptors require a cache, but these independent sigmoid
    # scores are not a softmax with a reject class. Supply them separately.
    info={"roles":roles,"core":roles,"cache":{ij:(z[0],None,z[2]) for ij,z in cache.items()},
          "merged":{},"fusion_added":frozenset(),"factor_cache":cache}
    try:
        trees,ops=chart(tokens,roles);groups=group_trees(trees)
        if len(groups)>MAX_GROUPS:raise ScopeError("review_group_limit")
    except ScopeError as e:return {**info,"trees":(),"groups":(),"reason":str(e),"operations":None}
    return {**info,"trees":trees,"groups":groups,"reason":None if trees else "no_complete_parse","operations":ops}


def factor_group_keys(group,env):
    keys=set()
    for i,j,k in group[0]:
        decl,p,known,key,f,supported=env["factor_cache"].get((i,j),((),None,False,None,None,False))
        if decl:keys.add(k+":declared");continue
        if p is not None:keys.add(k+":role_score:"+str(min(9,int(p[k]*10))))
        if k=="event":
            keys.add("frame:known_pair:"+str(supported))
            if f is not None:keys.add("frame:score:"+str(min(9,int(f*10))))
            if key is not None:keys.update(("frame:object:"+key[3],"frame:pair:"+key[1]+"|"+key[3],"frame:outer:"+key[0]))
    return keys


def factor_options(tokens,env):
    out=[]
    for sigs,v in subset_options(tokens,env,"structured"):
        selected=set(sigs);keys={"group_count:"+str(len(env["groups"]))}
        for g in env["groups"]:
            flag="chosen" if any(t.signature in selected for t in g[1]) else "omitted"
            keys.update(flag+":"+k for k in factor_group_keys(g,env))
        scale=1/sqrt(len(keys));out.append((sigs,{**v,**{"factor:"+k:scale for k in sorted(keys)}}))
    return tuple(out)


def factor_guard_features(tokens,env,options,p,i,policy):
    keys=set(guard_features(tokens,env,env,options,p,i,policy));chosen=set(options[i][0])
    for g in env["groups"]:
        flag="chosen" if any(t.signature in chosen for t in g[1]) else "omitted"
        keys.update("factor:"+flag+":"+k for k in factor_group_keys(g,env))
    return tuple(sorted(keys))


def factor_result(tokens,env,options,p,review_policy,guard,guard_policy):
    upstream=reviewed_result(tokens,env,options,p,review_policy);i=review_policy.decide(p);score=None;res=upstream
    if i and upstream["signatures"]:
        score=guard.score(factor_guard_features(tokens,env,options,p,i,review_policy))
        if not guard_policy.accepts(score):res=result(tokens,(),"factor_guard_rejected",source="factor",envelope_count=len(env["trees"]),group_count=len(env["groups"]),confidence=upstream["review_confidence"])
    return {**res,"source":"factor","upstream_status":upstream["status"],"guard_score":score,
        "lexical_role_count":sum(len(x) for x in env["roles"].values()),
        "frame_supported_spans":sum(bool(z[5]) for z in env["factor_cache"].values())}


@dataclass(frozen=True,slots=True)
class FactorScopeProposer:
    role_model:RoleNet
    role_threshold:float
    gate:FrameGate
    reviewer:SetNet
    review_policy:SetPolicy
    guard:CompletenessNet
    guard_policy:GuardPolicy
    grammar_sha256:str
    def __post_init__(self):
        if (not isinstance(self.role_model,RoleNet) or not 0<=_float(self.role_threshold)<=1
            or not isinstance(self.gate,FrameGate) or not isinstance(self.reviewer,SetNet) or self.reviewer.mode!="structured"
            or not isinstance(self.review_policy,SetPolicy) or not isinstance(self.guard,CompletenessNet) or self.guard.mode!="competitive"
            or not isinstance(self.guard_policy,GuardPolicy)
            or not isinstance(self.grammar_sha256,str) or len(self.grammar_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.grammar_sha256)):
            raise ValueError("Invalid factor proposer")
        object.__setattr__(self,"role_threshold",float(self.role_threshold))
    def to_object(self):return {"schema":1,"kind":"factor_scope_proposer","role_model":self.role_model.to_object(),"role_threshold":self.role_threshold,
        "gate":self.gate.to_object(),"reviewer":self.reviewer.to_object(),"review_policy":self.review_policy.to_object(),
        "guard":self.guard.to_object(),"guard_policy":self.guard_policy.to_object(),"grammar_sha256":self.grammar_sha256}
    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","role_model","role_threshold","gate","reviewer","review_policy","guard","guard_policy","grammar_sha256"}
            or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="factor_scope_proposer"):raise ValueError("Invalid factor checkpoint")
        return cls(RoleNet.from_object(o["role_model"]),o["role_threshold"],FrameGate.from_object(o["gate"]),SetNet.from_object(o["reviewer"]),
            SetPolicy.from_object(o["review_policy"]),CompletenessNet.from_object(o["guard"]),GuardPolicy.from_object(o["guard_policy"]),o["grammar_sha256"])
    def propose(self,grammar,contract,text):
        decl=declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:raise ValueError("Factor grammar mismatch")
        try:
            t=flat_tokens(text);known=declared_result(t,decl)
            if known["signatures"] or known["reason"]!="no_complete_parse":
                res={**known,"upstream_status":known["status"],"guard_score":None,"lexical_role_count":None,"frame_supported_spans":None}
            else:
                c=factor_cache(t,decl,self.role_model,self.gate);e=factor_envelope(t,c,self.role_threshold,self.gate.threshold,"factor")
                o=factor_options(t,e);res=factor_result(t,e,o,self.reviewer.scores(o),self.review_policy,self.guard,self.guard_policy)
        except ScopeError as e:
            t=();res={**result(t,(),str(e),source="factor"),"upstream_status":"abstained","guard_score":None,"lexical_role_count":None,"frame_supported_spans":None}
        return {"scope":"experimental_factor_scope_proposal_only","tokens":list(t),**res}
