"""One-block pre-norm causal Transformer. Standard library, manual gradient."""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, log, sqrt, tanh
import json
from operator import mul
from random import Random

from .attention import _attention, _backward
from .language_model import Completion, ContextDataset, ContextGroup, EpochResult, _integer
from .ngram import LanguageMetrics
from .numerics import _scalar, _result
from .tokenization import BOS, EOS, Tokenizer


def _layer_norm(x,gamma,beta):
    mean=fsum(x)/len(x)
    centered=[a-mean for a in x]
    scale=1/sqrt(_result(fsum(a*a for a in centered)/len(x))+1e-5)
    normalized=[a*scale for a in centered]
    return [_result(a*g+b) for a,g,b in zip(normalized,gamma,beta)],(normalized,scale)


def _norm_backward(cache,upstream,gamma):
    n,scale=cache
    dxhat=[g*w for g,w in zip(upstream,gamma)]
    a=fsum(dxhat)/len(n); b=fsum(x*y for x,y in zip(dxhat,n))/len(n)
    return ([scale*(g-a-x*b) for g,x in zip(dxhat,n)],
            [g*x for g,x in zip(upstream,n)],list(upstream))


class CausalTransformer:
    """Learned positions, single causal head, two residual paths and final LayerNorm.

    Only the last position's vocabulary distribution contributes to each grouped
    training example. Individual prefix outputs are exposed for causal tests.
    Uniform mode is a separately trained ablation with fixed causal weights.
    """
    def __init__(self,tokenizer:Tokenizer,*,window=4,width=12,ff_width=24,
                 seed=20261225,uniform=False,parameters=None):
        if not isinstance(tokenizer,Tokenizer):
            raise TypeError("Expected Tokenizer")
        self.tokenizer=tokenizer
        self.window=_integer(window,1,32,"window")
        self.width=_integer(width,2,64,"width")
        self.ff_width=_integer(ff_width,1,256,"ff_width")
        if type(seed) is not int or type(uniform) is not bool:
            raise ValueError("Invalid seed or uniform flag")
        self.uniform=uniform
        self.classes=tokenizer.vocab_size-1
        rng=Random(seed)
        d,f,k=self.width,self.ff_width,self.classes
        layout={}
        values=[]
        def block(name,rows,cols,kind):
            layout[name]=(len(values),rows,cols)
            count=rows*cols
            if kind=="embedding":
                s=sqrt(3/cols); values.extend(rng.uniform(-s,s) for _ in range(count))
            elif kind=="matrix":
                s=sqrt(6/(rows+cols)); values.extend(rng.uniform(-s,s) for _ in range(count))
            else:
                values.extend([1.0 if kind=="one" else 0.0]*count)
        block("embedding",tokenizer.vocab_size,d,"embedding")
        block("position",window,d,"embedding")
        for norm in ("norm1","norm2","norm3"):
            block(norm+"g",1,d,"one");block(norm+"b",1,d,"zero")
        for mat in ("query","key","value","output"):
            block(mat,d,d,"matrix")
        block("ff1",f,d,"matrix");block("ff1b",1,f,"zero")
        block("ff2",d,f,"matrix");block("ff2b",1,d,"zero")
        block("head",k,d,"matrix");block("headb",1,k,"zero")
        self._layout=layout
        self.parameter_count=len(values)
        self._weights=values if parameters is None else list(map(_scalar,parameters))
        if len(self._weights)!=self.parameter_count:
            raise ValueError("Incorrect parameter count")

    @property
    def parameters(self):
        return tuple(self._weights)

    @property
    def parameter_blocks(self):
        return dict(self._layout)

    def _copy(self,parameters):
        return CausalTransformer(self.tokenizer,window=self.window,width=self.width,
                                 ff_width=self.ff_width,uniform=self.uniform,parameters=parameters)

    def _row(self,name,index=0):
        offset,rows,cols=self._layout[name]
        return self._weights[offset+index*cols:offset+(index+1)*cols]

    def _linear(self,x,name,bias=None):
        offset,rows,cols=self._layout[name]; p=self._weights
        b=self._row(bias) if bias else [0.0]*rows
        return [_result(a+sum(map(mul,p[offset+i*cols:offset+(i+1)*cols],x))) for i,a in enumerate(b)]

    def _add_row(self,grad,name,index,values):
        offset,_,cols=self._layout[name]; start=offset+index*cols
        grad[start:start+cols]=[a+b for a,b in zip(grad[start:start+cols],values)]

    def _linear_back(self,x,dy,name,grad,bias=None):
        offset,rows,cols=self._layout[name]; p=self._weights
        dx=[0.0]*cols
        for i,g in enumerate(dy):
            if g==0:
                continue
            start=offset+i*cols
            grad[start:start+cols]=[a+g*b for a,b in zip(grad[start:start+cols],x)]
            dx=[a+g*b for a,b in zip(dx,p[start:start+cols])]
        if bias:
            self._add_row(grad,bias,0,dy)
        return dx

    def _norm(self,x,name):
        return _layer_norm(x,self._row(name+"g"),self._row(name+"b"))

    def _norm_back(self,cache,dy,name,grad):
        dx,dg,db=_norm_backward(cache,dy,self._row(name+"g"))
        self._add_row(grad,name+"g",0,dg);self._add_row(grad,name+"b",0,db)
        return dx

    def _class(self,token):
        if type(token) is not int or not 0<=token<self.tokenizer.vocab_size or token==BOS:
            raise ValueError("Invalid target")
        return token-int(token>BOS)

    def _token(self,k):
        return k+int(k>=BOS)

    def _check_context(self,context,full=False):
        if not isinstance(context,tuple) or not 1<=len(context)<=self.window or (full and len(context)!=self.window):
            raise ValueError("Invalid context length")
        seen=False
        for t in context:
            if type(t) is not int or not 0<=t<self.tokenizer.vocab_size or t==EOS or (seen and t==BOS):
                raise ValueError("Invalid context token")
            seen=seen or t!=BOS

    def _block(self,context):
        self._check_context(context)
        x=[[a+b for a,b in zip(self._row("embedding",t),self._row("position",i))]
           for i,t in enumerate(context)]
        first=[self._norm(a,"norm1") for a in x]
        n=[a for a,_ in first]
        q=[self._linear(a,"query") for a in n]
        k=[self._linear(a,"key") for a in n]
        v=[self._linear(a,"value") for a in n]
        att,weights=_attention(q,k,v,uniform=self.uniform)
        residual=[[a+b for a,b in zip(xi,self._linear(ai,"output"))] for xi,ai in zip(x,att)]
        return first,n,q,k,v,att,weights,residual

    def _tail(self,residual):
        norm,cache2=self._norm(residual,"norm2")
        hidden=[tanh(a) for a in self._linear(norm,"ff1","ff1b")]
        residual2=[a+b for a,b in zip(residual,self._linear(hidden,"ff2","ff2b"))]
        last,cache3=self._norm(residual2,"norm3")
        return norm,cache2,hidden,last,cache3

    def _distribution(self,last):
        z=self._linear(last,"head","headb")
        mx=max(z)
        shifted=[a-mx for a in z]
        exps=[exp(a) for a in shifted]; denom=fsum(exps)
        ld=log(denom)
        return [_result(a-ld) for a in shifted],[a/denom for a in exps]

    def prefix_log_probabilities(self,context):
        """Return output at every position: future suffix cannot change a prefix."""
        block=self._block(context)
        out=[]
        for residual in block[-1]:
            last=self._tail(residual)[3]
            logs=self._distribution(last)[0]
            out.append(tuple(logs[:BOS]+[float("-inf")]+logs[BOS:]))
        return tuple(out)

    def attention_weights(self,context):
        return tuple(map(tuple,self._block(context)[6]))

    def log_probabilities(self,context):
        self._check_context(context,full=True)
        logs=self._distribution(self._tail(self._block(context)[-1][-1])[3])[0]
        return tuple(logs[:BOS]+[float("-inf")]+logs[BOS:])

    def _forward_last(self,context):
        self._check_context(context,full=True)
        block=self._block(context)
        tail=self._tail(block[-1][-1])
        logs,probs=self._distribution(tail[3])
        return block,tail,logs,probs

    def _backprop(self,context,block,tail,dz,grad):
        first,n,q,k,v,att,weights,residual=block
        norm,cache2,h,last,cache3=tail
        dlast=self._linear_back(last,dz,"head",grad,"headb")
        dr2=self._norm_back(cache3,dlast,"norm3",grad)
        dh=self._linear_back(h,dr2,"ff2",grad,"ff2b")
        ds=[g*(1-a*a) for g,a in zip(dh,h)]
        dn=self._linear_back(norm,ds,"ff1",grad,"ff1b")
        dr=[a+b for a,b in zip(dr2,self._norm_back(cache2,dn,"norm2",grad))]
        dat=[ [0.0]*self.width for _ in context]
        dat[-1]=self._linear_back(att[-1],dr,"output",grad)
        dq,dk,dv=_backward(q,k,v,weights,dat,uniform=self.uniform)
        for i,t in enumerate(context):
            # All earlier keys and values can affect the last prediction.
            da=self._linear_back(n[i],dq[i],"query",grad)
            db=self._linear_back(n[i],dk[i],"key",grad)
            dc=self._linear_back(n[i],dv[i],"value",grad)
            dx=self._norm_back(first[i][1],[a+b+c for a,b,c in zip(da,db,dc)],"norm1",grad)
            if i==len(context)-1:
                dx=[a+b for a,b in zip(dx,dr)]
            self._add_row(grad,"embedding",t,dx)
            self._add_row(grad,"position",i,dx)

    def _batch(self,groups,gradient):
        grad=[0.0]*self.parameter_count if gradient else None
        total=0; losses=[]
        for group in groups:
            if not isinstance(group,ContextGroup) or not group.targets:
                raise ValueError("Expected nonempty ContextGroup")
            block,tail,logs,probs=self._forward_last(group.context)
            counts={}
            for t,count in group.targets:
                k=self._class(t)
                if type(count) is not int or count<=0 or k in counts:
                    raise ValueError("Invalid target count")
                counts[k]=count
            m=sum(counts.values());total+=m
            losses.append(fsum(-logs[k]*count for k,count in counts.items()))
            if gradient:
                dz=[m*p for p in probs]
                for k,count in counts.items():
                    dz[k]-=count
                self._backprop(group.context,block,tail,dz,grad)
        if not total:
            raise ValueError("Empty batch")
        return _result(fsum(losses)/total),tuple(_result(g/total) for g in grad) if gradient else None

    def loss_and_gradient(self,groups):
        return self._batch(groups,True)

    def _check_data(self,data):
        if not isinstance(data,ContextDataset) or data.tokenizer!=self.tokenizer or data.window!=self.window:
            raise ValueError("Dataset mismatch")
        if type(data.documents) is not int or data.documents<1 or type(data.utf8_bytes) is not int or data.utf8_bytes<0:
            raise ValueError("Invalid dataset counts")

    def evaluate(self,data):
        self._check_data(data)
        ce,_=self._batch(data.groups,False)
        n=data.predicted_tokens
        return LanguageMetrics(data.documents,n,data.utf8_bytes,ce,_result(exp(ce)),
                               ce*n/(log(2)*data.utf8_bytes) if data.utf8_bytes else None)

    def complete(self,prompt,*,max_tokens=64,temperature=0.0,seed=0):
        _integer(max_tokens,1,1024,"max_tokens")
        temp=_scalar(temperature)
        if temp<0 or (temp!=0 and temp<1e-6) or type(seed) is not int:
            raise ValueError("Invalid generation options")
        rng=Random(seed)
        context=(*((BOS,)*self.window),*self.tokenizer.encode(prompt))[-self.window:]
        generated=[];ended=False
        for _ in range(max_tokens):
            logs=self._forward_last(context)[2]
            if temp==0:
                k=max(range(self.classes),key=logs.__getitem__)
            else:
                mx=max(logs)
                k=rng.choices(range(self.classes),weights=[exp((z-mx)/temp) for z in logs])[0]
            t=self._token(k)
            if t==EOS:
                ended=True;break
            generated.append(t);context=(*context[1:],t)
        payload=b"".join(self.tokenizer.token_bytes(t) for t in generated)
        try:
            text=payload.decode("utf-8");valid=True
        except UnicodeDecodeError:
            text=payload.decode("utf-8",errors="replace");valid=False
        return Completion(text,tuple(generated),ended,valid)

    def to_json(self):
        header={"schema":1,"kind":"causal_transformer_single_block","tokenizer":json.loads(self.tokenizer.to_json()),
                "window":self.window,"width":self.width,"ff_width":self.ff_width,"uniform":self.uniform}
        rows=[",".join(repr(v) for v in self._weights[i:i+8]) for i in range(0,len(self._weights),8)]
        return json.dumps(header,separators=(",",":"))[:-1]+',"parameters":[\n'+",\n".join(rows)+"]}\n"

    @classmethod
    def from_json(cls,text):
        def unique(pairs):
            out={}
            for key,value in pairs:
                if key in out:raise ValueError("Duplicate checkpoint key")
                out[key]=value
            return out
        obj=json.loads(text,object_pairs_hook=unique)
        if (not isinstance(obj,dict) or obj.keys()!={"schema","kind","tokenizer","window","width","ff_width","uniform","parameters"}
            or type(obj["schema"]) is not int or obj["schema"]!=1 or obj["kind"]!="causal_transformer_single_block"
            or not isinstance(obj["parameters"],list)):
            raise ValueError("Invalid checkpoint schema")
        return cls(Tokenizer.from_json(json.dumps(obj["tokenizer"])),window=obj["window"],width=obj["width"],
                   ff_width=obj["ff_width"],uniform=obj["uniform"],parameters=obj["parameters"])


@dataclass(frozen=True,slots=True)
class TransformerTrainingResult:
    model:CausalTransformer
    history:tuple[EpochResult,...]
    selected_epoch:int


def train_transformer(model,train,validation,*,epochs=22,batch_groups=32,learning_rate=.01,
                      seed=20261225,on_epoch=None):
    """Same count-weighted minibatch Adam/validation protocol as the MLP."""
    if not isinstance(model,CausalTransformer):
        raise TypeError("Expected transformer")
    model._check_data(train);model._check_data(validation)
    _integer(epochs,1,10000,"epochs");_integer(batch_groups,1,100000,"batch_groups")
    lr=_scalar(learning_rate)
    if lr<=0 or type(seed) is not int:
        raise ValueError("Invalid learning rate or seed")
    model=model._copy(model.parameters)
    rng=Random(seed)
    m=[0.0]*model.parameter_count;v=m.copy()
    history=[];best=model.parameters;best_ce=float("inf");best_epoch=0;step=0
    groups=list(train.groups)
    for epoch in range(epochs+1):
        if epoch:
            rng.shuffle(groups)
            for i in range(0,len(groups),batch_groups):
                _,g=model.loss_and_gradient(groups[i:i+batch_groups])
                step+=1
                m=[_result(.9*a+.1*b) for a,b in zip(m,g)]
                v=[_result(.999*a+.001*b*b) for a,b in zip(v,g)]
                c1,c2=1-.9**step,1-.999**step
                model._weights=[_result(w-lr*(a/c1)/(sqrt(b/c2)+1e-8)) for w,a,b in zip(model._weights,m,v)]
        tc=model.evaluate(train).cross_entropy_nats;vc=model.evaluate(validation).cross_entropy_nats
        entry=EpochResult(epoch,tc,vc);history.append(entry)
        if vc<best_ce:
            best_ce,best,best_epoch=vc,model.parameters,epoch
        if on_epoch is not None:on_epoch(entry)
    return TransformerTrainingResult(model._copy(best),tuple(history),best_epoch)
