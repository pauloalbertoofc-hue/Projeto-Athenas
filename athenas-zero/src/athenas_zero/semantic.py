"""First learned semantic *relation proposer*, using explicit slots.

Original sparse MLP, sigmoid/BCE and backpropagation in the standard library.
A suggestion is not an interpretation certificate, proof or executable request.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from math import exp, fsum, isfinite, log1p, sqrt, tanh
from random import Random

from .knowledge import Literal
from .portuguese import PortugueseLexicon, _words
from .protocol import literal_to_object

MAX_PHRASE=160
MAX_WORDS=16
MAX_FEATURES=4096
MAX_HIDDEN=32
MAX_LABELS=16
MAX_PROPOSALS=16
MAX_PROPOSAL_COMBINATIONS=4096


def phrase_words(text):
    if not isinstance(text,str) or len(text)>MAX_PHRASE:
        raise ValueError("Invalid relation phrase length")
    words=_words(text)
    if len(words)>MAX_WORDS or "não" in words:
        raise ValueError("Use explicit polarity; relation phrase must contain 1..16 words")
    return words


def feature_keys(text,arity,*,mode='unordered'):
    """Binary word and word-internal character trigram indicators."""
    if type(arity) is not int or arity not in (1,2):
        raise ValueError("Arity must be 1 or 2")
    if mode not in ("unordered","ordered"):
        raise ValueError("Invalid feature mode")
    words=phrase_words(text)
    result={f"arity:{arity}"}
    for word in words:
        result.add("w:"+word)
        padded="^"+word+"$"
        result.update("c:"+padded[i:i+3] for i in range(len(padded)-2))
    if mode=="ordered":
        result.add("first:"+words[0])
        result.add("last:"+words[-1])
        result.update("bigram:"+a+" "+b for a,b in zip(words,words[1:]))
    return frozenset(result)


@dataclass(frozen=True,slots=True)
class SemanticLabel:
    predicate:str
    arity:int

    def __post_init__(self):
        if not isinstance(self.predicate,str) or not self.predicate.isidentifier():
            raise ValueError("Invalid predicate")
        if type(self.arity) is not int or self.arity not in (1,2):
            raise ValueError("Invalid arity")


@dataclass(frozen=True,slots=True)
class SemanticSample:
    phrase:str
    arity:int
    labels:tuple[str,...]

    def __post_init__(self):
        feature_keys(self.phrase,self.arity)
        if (not isinstance(self.labels,tuple) or not all(isinstance(x,str) and x.isidentifier() for x in self.labels)
                or len(set(self.labels))!=len(self.labels)):
            raise ValueError("Invalid semantic targets")


def _float(x):
    if type(x) not in (float,int) or not isfinite(x):
        raise ValueError("Expected finite numeric value")
    return float(x)


def _vector(v,n):
    if not isinstance(v,(list,tuple)) or len(v)!=n:
        raise ValueError("Invalid vector shape")
    return tuple(_float(x) for x in v)


def _matrix(v,rows,cols):
    if not isinstance(v,(list,tuple)) or len(v)!=rows:
        raise ValueError("Invalid matrix shape")
    return tuple(_vector(row,cols) for row in v)


def _sigmoid(x):
    if x>=0:return 1/(1+exp(-x))
    z=exp(x);return z/(1+z)


def _bce(logits,targets):
    return fsum(max(z,0)-y*z+log1p(exp(-abs(z))) for z,y in zip(logits,targets))/len(logits)


def _forward(w1,b1,w2,b2,active):
    h=tuple(tanh(fsum(row[j] for j in active)+b) for row,b in zip(w1,b1))
    z=tuple(fsum(w*a for w,a in zip(row,h))+b for row,b in zip(w2,b2))
    return h,z


def _deltas(w2,h,z,targets):
    d2=tuple((_sigmoid(x)-y)/len(z) for x,y in zip(z,targets))
    d1=tuple((1-a*a)*fsum(row[j]*d for row,d in zip(w2,d2)) for j,a in enumerate(h))
    return d1,d2


@dataclass(frozen=True,slots=True)
class SemanticMLP:
    features:tuple[str,...]
    labels:tuple[SemanticLabel,...]
    w1:tuple[tuple[float,...],...]
    b1:tuple[float,...]
    w2:tuple[tuple[float,...],...]
    b2:tuple[float,...]
    threshold:float=.5
    feature_mode:str='unordered'

    def __post_init__(self):
        if self.feature_mode not in ('unordered','ordered'):
            raise ValueError('Invalid feature mode')
        if (not isinstance(self.features,tuple) or not 2<=len(self.features)<=MAX_FEATURES
                or not all(isinstance(x,str) and x and len(x)<=MAX_PHRASE+7 for x in self.features)
                or tuple(sorted(set(self.features)))!=self.features):
            raise ValueError("Invalid ordered feature vocabulary")
        if (not isinstance(self.labels,tuple) or not 1<=len(self.labels)<=MAX_LABELS
                or not all(isinstance(x,SemanticLabel) for x in self.labels)
                or len({x.predicate for x in self.labels})!=len(self.labels)):
            raise ValueError("Invalid semantic labels")
        if not isinstance(self.b1,(list,tuple)) or not 1<=len(self.b1)<=MAX_HIDDEN:
            raise ValueError("Invalid hidden width")
        h=len(self.b1);d=len(self.features);k=len(self.labels)
        for key,val in (("w1",_matrix(self.w1,h,d)),("b1",_vector(self.b1,h)),
                        ("w2",_matrix(self.w2,k,h)),("b2",_vector(self.b2,k))):
            object.__setattr__(self,key,val)
        threshold=_float(self.threshold)
        if not 0<threshold<1:
            raise ValueError("Threshold must be strictly between 0 and 1")
        object.__setattr__(self,"threshold",threshold)

    @property
    def parameter_count(self):
        return len(self.b1)*(len(self.features)+1)+len(self.labels)*(len(self.b1)+1)

    @classmethod
    def initialized(cls,features,labels,*,hidden,seed,feature_mode='unordered'):
        if type(hidden) is not int or not 1<=hidden<=MAX_HIDDEN or type(seed) is not int:
            raise ValueError("Invalid initialization config")
        if not isinstance(features,tuple) or not 2<=len(features)<=MAX_FEATURES or not isinstance(labels,tuple) or not 1<=len(labels)<=MAX_LABELS:
            raise ValueError("Invalid dimensions")
        rng=Random(seed);d=len(features);k=len(labels)
        a=sqrt(6/(d+hidden));b=sqrt(6/(hidden+k))
        return cls(features,labels,tuple(tuple(rng.uniform(-a,a) for _ in features) for _ in range(hidden)),
                   (0.,)*hidden,tuple(tuple(rng.uniform(-b,b) for _ in range(hidden)) for _ in labels),(0.,)*k,feature_mode=feature_mode)

    def encode(self,phrase,arity):
        keys=feature_keys(phrase,arity,mode=self.feature_mode)
        active=tuple(i for i,x in enumerate(self.features) if x in keys)
        lexical=any(not self.features[i].startswith("arity:") for i in active)
        return active,lexical

    def scores(self,phrase,arity):
        active,lexical=self.encode(phrase,arity)
        _,z=_forward(self.w1,self.b1,self.w2,self.b2,active)
        scores=tuple((lab.predicate,_sigmoid(v)) for lab,v in zip(self.labels,z) if lab.arity==arity)
        return scores,lexical

    def predict(self,phrase,arity):
        scores,lexical=self.scores(phrase,arity)
        return frozenset(p for p,v in scores if lexical and v>=self.threshold)

    def to_object(self):
        result={"schema":1,"kind":"semantic_relation_mlp","features":list(self.features),
                "labels":[{"predicate":x.predicate,"arity":x.arity} for x in self.labels],
                "w1":[list(r) for r in self.w1],"b1":list(self.b1),"w2":[list(r) for r in self.w2],
                "b2":list(self.b2),"threshold":self.threshold}
        if self.feature_mode=="ordered":result.update(schema=2,feature_mode="ordered")
        return result

    @classmethod
    def from_object(cls,obj):
        base_fields={"schema","kind","features","labels","w1","b1","w2","b2","threshold"}
        if not isinstance(obj,dict) or type(obj.get("schema")) is not int:
            raise ValueError("Invalid semantic model schema")
        schema=obj["schema"]
        if (schema not in (1,2) or set(obj)!=base_fields|({"feature_mode"} if schema==2 else set())
                or obj["kind"]!="semantic_relation_mlp" or not isinstance(obj["features"],list)
                or not isinstance(obj["labels"],list) or (schema==2 and obj["feature_mode"]!="ordered")):
            raise ValueError("Invalid semantic model schema")
        labels=[]
        for row in obj["labels"]:
            if not isinstance(row,dict) or set(row)!={"predicate","arity"}:
                raise ValueError("Invalid semantic label schema")
            labels.append(SemanticLabel(row["predicate"],row["arity"]))
        return cls(tuple(obj["features"]),tuple(labels),obj["w1"],obj["b1"],obj["w2"],obj["b2"],obj["threshold"],obj.get("feature_mode","unordered"))


def _target(sample,labels):
    allowed={lab.predicate for lab in labels if lab.arity==sample.arity}
    if not set(sample.labels)<=allowed:
        raise ValueError("Target does not match declared label/arity")
    return tuple(float(lab.predicate in sample.labels) for lab in labels)


def sample_loss_and_gradient(model,sample):
    """Dense analytic derivative for inspection and finite differences."""
    active,_=model.encode(sample.phrase,sample.arity);target=_target(sample,model.labels)
    h,z=_forward(model.w1,model.b1,model.w2,model.b2,active)
    d1,d2=_deltas(model.w2,h,z,target);ids=set(active)
    return _bce(z,target),{"w1":tuple(tuple(d if j in ids else 0. for j in range(len(model.features))) for d in d1),
                         "b1":d1,"w2":tuple(tuple(d*a for a in h) for d in d2),"b2":d2}


def train_semantic(train,validation,labels,*,seed,epochs=60,hidden=12,rate=.10,feature_mode='unordered'):
    """SGD on BCE from random weights; choose checkpoint by validation BCE."""
    if type(epochs) is not int or not 1<=epochs<=500 or not 0<_float(rate)<=1:
        raise ValueError("Invalid SGD budget")
    train=tuple(train);validation=tuple(validation);labels=tuple(labels)
    if not train or not validation or not all(isinstance(x,SemanticSample) for x in (*train,*validation)):
        raise ValueError("Expected nonempty train and validation sets")
    features=tuple(sorted(set().union(*(feature_keys(x.phrase,x.arity,mode=feature_mode) for x in train))))
    initial=SemanticMLP.initialized(features,labels,hidden=hidden,seed=seed,feature_mode=feature_mode)
    def prepared(samples):
        return tuple((initial.encode(x.phrase,x.arity)[0],_target(x,labels)) for x in samples)
    tr=prepared(train);va=prepared(validation)
    w1=[list(r) for r in initial.w1];b1=list(initial.b1);w2=[list(r) for r in initial.w2];b2=list(initial.b2)
    def loss(data):
        return fsum(_bce(_forward(w1,b1,w2,b2,a)[1],y) for a,y in data)/len(data)
    def snapshot():
        return SemanticMLP(features,labels,w1,b1,w2,b2,feature_mode=feature_mode)
    history=[{"epoch":0,"train_bce":loss(tr),"validation_bce":loss(va)}]
    best=initial;best_loss=history[0]["validation_bce"];best_epoch=0
    rng=Random(seed+101);indices=list(range(len(tr)))
    for epoch in range(1,epochs+1):
        rng.shuffle(indices)
        for i in indices:
            active,target=tr[i]
            h,z=_forward(w1,b1,w2,b2,active)
            d1,d2=_deltas(w2,h,z,target)
            # Both deltas computed before any parameter update.
            for j,d in enumerate(d1):
                b1[j]-=rate*d
                for k in active:w1[j][k]-=rate*d
            for j,d in enumerate(d2):
                b2[j]-=rate*d
                for k,a in enumerate(h):w2[j][k]-=rate*d*a
        trloss,val=loss(tr),loss(va)
        history.append({"epoch":epoch,"train_bce":trloss,"validation_bce":val})
        if val<best_loss:
            best=snapshot();best_loss=val;best_epoch=epoch
    return best,best_epoch,tuple(history)


def propose(model:SemanticMLP,lexicon:PortugueseLexicon,subject,phrase,object_=None,*,negative=False):
    """Ground explicit aliases and type-filter learned candidates. No execution."""
    return _ground_proposal(model,lexicon,subject,phrase,object_,negative=negative)


def _ground_proposal(model,lexicon,subject,phrase,object_=None,*,negative=False,policy=None):
    if not isinstance(model,SemanticMLP) or not isinstance(lexicon,PortugueseLexicon):
        raise TypeError("Expected model and lexicon")
    if type(negative) is not bool:
        raise ValueError("Invalid polarity")
    def alias(text):
        if not isinstance(text,str) or len(text)>512:raise ValueError("Invalid entity alias")
        return " ".join(_words(text))
    subj=alias(subject);obj=alias(object_) if object_ is not None else None
    arity=1 if obj is None else 2
    scores,lexical=model.scores(phrase,arity)
    subjects=[e for e in lexicon.entities if subj in e.aliases]
    objects=[e for e in lexicon.entities if obj in e.aliases] if obj is not None else [None]
    relations={r.predicate:r for r in lexicon.relations}
    payload={"scope":"unverified_neural_suggestions_only","status":"abstained","reason":None,
        "subject":subj,"phrase":" ".join(phrase_words(phrase)),"object":obj,"negative":negative,
        "threshold":model.threshold,"scores":[{"predicate":p,"score":v} for p,v in scores],"candidates":[]}
    if policy is not None:
        payload["policy"]=policy.to_object()
        payload["threshold"]=policy.high
        payload["feature_mode"]=model.feature_mode
    if not subjects or not objects:
        payload["reason"]="unknown_entity_alias";return payload
    if not lexical:
        payload["reason"]="no_known_lexical_feature";return payload
    if policy is not None:
        selected,reason=policy.decide(scores,lexical)
        if not selected:
            payload["reason"]=reason
            return payload
    else:
        selected=frozenset(p for p,v in scores if v>=model.threshold)
    result=set();attempts=0
    for pred,score in scores:
        if pred not in selected:continue
        r=relations.get(pred)
        if r is None or r.arity!=arity:continue
        for s in subjects:
            for o in objects:
                attempts+=1
                if attempts>MAX_PROPOSAL_COMBINATIONS:
                    payload["reason"]="combination_limit";return payload
                if r.subject_type is not None and r.subject_type not in s.types:continue
                if o is not None and r.object_type is not None and r.object_type not in o.types:continue
                terms=(s.constant,) if o is None else (s.constant,o.constant)
                result.add(Literal(pred,terms,negative))
                if len(result)>MAX_PROPOSALS:
                    payload["reason"]="candidate_limit";return payload
    if not result:
        payload["reason"]="no_compatible_proposal";return payload
    payload["status"]="proposed"
    payload["candidates"]=[literal_to_object(q) for q in sorted(result,key=lambda x:(x.predicate,x.terms,x.negative))]
    return payload
