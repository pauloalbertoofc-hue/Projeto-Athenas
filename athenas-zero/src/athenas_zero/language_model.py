"""Own causal fixed-window neural language model; no external dependencies.

Embedding lookup -> concatenation -> tanh affine layer -> full vocabulary softmax.
All weights start from a seeded random initializer; gradients are analytical.
Repeated identical contexts are counted, an exact compression of the loss.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import exp, fsum, isfinite, log, sqrt, tanh
import json
from operator import mul
from random import Random
from typing import Iterable

from .ngram import LanguageMetrics
from .numerics import _scalar, _result
from .tokenization import BOS, EOS, Tokenizer


def _integer(value, low, high, name):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{name} must be an integer in [{low}, {high}]")
    return value


@dataclass(frozen=True, slots=True)
class ContextGroup:
    context: tuple[int, ...]
    targets: tuple[tuple[int, int], ...]

    @property
    def count(self):
        return sum(n for _, n in self.targets)


@dataclass(frozen=True, slots=True)
class ContextDataset:
    tokenizer: Tokenizer
    window: int
    groups: tuple[ContextGroup, ...]
    documents: int
    utf8_bytes: int

    @classmethod
    def from_texts(cls, tokenizer: Tokenizer, texts: Iterable[str], window: int):
        if not isinstance(tokenizer, Tokenizer) or isinstance(texts, str):
            raise TypeError("Expected Tokenizer and iterable of documents")
        _integer(window, 1, 32, "window")
        groups = {}
        documents = byte_count = 0
        for text in texts:
            ids = tokenizer.encode(text, boundaries=True)
            documents += 1
            byte_count += len(text.encode("utf-8"))
            context = (BOS,) * window
            for target in ids[1:]:
                groups.setdefault(context, Counter())[target] += 1
                context = (*context[1:], target)
        if not documents:
            raise ValueError("Empty corpus")
        return cls(tokenizer, window, tuple(ContextGroup(c, tuple(sorted(v.items())))
                   for c,v in sorted(groups.items())), documents, byte_count)

    @property
    def predicted_tokens(self):
        return sum(g.count for g in self.groups)


@dataclass(frozen=True, slots=True)
class Completion:
    text: str
    generated_ids: tuple[int, ...]
    stopped_by_eos: bool
    valid_utf8: bool


class NeuralLanguageModel:
    """Fixed-window MLP. Flat parameter blocks: E, W1, b1, W2, b2.

    BOS is a context-only token: class indices omit it. The input embedding
    has vocab_size rows, while the output has vocab_size - 1 classes.
    """
    def __init__(self, tokenizer: Tokenizer, *, window: int = 4,
                 embedding: int = 8, hidden: int = 16, seed: int = 20261225,
                 parameters: Iterable[float] | None = None):
        if not isinstance(tokenizer, Tokenizer):
            raise TypeError("Expected Tokenizer")
        self.tokenizer = tokenizer
        self.window = _integer(window, 1, 32, "window")
        self.embedding = _integer(embedding, 1, 128, "embedding")
        self.hidden = _integer(hidden, 1, 256, "hidden")
        if type(seed) is not int:
            raise TypeError("seed must be int")
        v, d, h = tokenizer.vocab_size, self.embedding, self.hidden
        self.inputs = window*d
        self.classes = v-1
        self.w1 = v*d
        self.b1 = self.w1+h*self.inputs
        self.w2 = self.b1+h
        self.b2 = self.w2+self.classes*h
        self.parameter_count = self.b2+self.classes
        if parameters is None:
            rng = Random(seed)
            def block(n, scale):
                return [rng.uniform(-scale, scale) for _ in range(n)]
            self._weights = (block(v*d, sqrt(3/d))
                             + block(h*self.inputs, sqrt(6/(self.inputs+h)))
                             + [0.0]*h
                             + block(self.classes*h, sqrt(6/(h+self.classes)))
                             + [0.0]*self.classes)
        else:
            self._weights = [_scalar(p) for p in parameters]
            if len(self._weights) != self.parameter_count:
                raise ValueError("Incorrect parameter count")

    @property
    def parameters(self):
        return tuple(self._weights)

    def _class(self, token):
        if type(token) is not int or not 0 <= token < self.tokenizer.vocab_size or token == BOS:
            raise ValueError("Invalid target; BOS cannot be predicted")
        return token-int(token > BOS)

    def _token(self, cls):
        return cls+int(cls >= BOS)

    def _check_context(self, context):
        if not isinstance(context, tuple) or len(context) != self.window:
            raise ValueError("Wrong context length (tuple required)")
        seen_text = False
        for t in context:
            if type(t) is not int or not 0 <= t < self.tokenizer.vocab_size or t == EOS:
                raise ValueError("Invalid context token")
            if t == BOS and seen_text:
                raise ValueError("BOS padding must precede text")
            seen_text |= t != BOS

    def _forward(self, context):
        self._check_context(context)
        p, d, h, n = self._weights, self.embedding, self.hidden, self.inputs
        x = [value for t in context for value in p[t*d:(t+1)*d]]
        a = [tanh(_result(p[self.b1+j]+sum(map(mul, p[self.w1+j*n:self.w1+(j+1)*n],x))))
             for j in range(h)]
        z = [_result(p[self.b2+k]+sum(map(mul, p[self.w2+k*h:self.w2+(k+1)*h],a)))
             for k in range(self.classes)]
        max_z = max(z)
        shift = [value-max_z for value in z]
        weights = [exp(value) for value in shift]
        denom = fsum(weights)
        log_denom = log(denom)
        # Subtract before log: avoids overflow and catastrophic cancellation.
        logs = [_result(value-log_denom) for value in shift]
        return x, a, logs, [value/denom for value in weights]

    def log_probabilities(self, context: tuple[int, ...]):
        """Log probabilities by token ID; BOS is -inf by construction."""
        logs = self._forward(context)[2]
        return tuple(logs[:BOS]+[float("-inf")]+logs[BOS:])

    def _batch(self, groups, gradient):
        p, d, h, n = self._weights, self.embedding, self.hidden, self.inputs
        grad = [0.0]*self.parameter_count if gradient else None
        total = 0
        losses = []
        for group in groups:
            if not isinstance(group, ContextGroup) or not group.targets:
                raise ValueError("Expected nonempty ContextGroup")
            x,a,lp,probs = self._forward(group.context)
            targets = {}
            for t,count in group.targets:
                k = self._class(t)
                if type(count) is not int or count <= 0 or k in targets:
                    raise ValueError("Invalid or repeated target count")
                targets[k] = count
            count = sum(targets.values())
            total += count
            losses.append(fsum(-lp[k]*c for k,c in targets.items()))
            if not gradient:
                continue
            dz = [count*prob for prob in probs]
            for k,c in targets.items():
                dz[k] -= c
            da = [0.0]*h
            for k,g in enumerate(dz):
                grad[self.b2+k] += g
                offset = self.w2+k*h
                row = p[offset:offset+h]
                grad[offset:offset+h] = [v+g*u for v,u in zip(grad[offset:offset+h],a)]
                da = [v+g*u for v,u in zip(da,row)]
            dx = [0.0]*n
            for j,(u,s) in enumerate(zip(da,a)):
                g = u*(1-s*s)
                grad[self.b1+j] += g
                offset = self.w1+j*n
                row = p[offset:offset+n]
                grad[offset:offset+n] = [v+g*u for v,u in zip(grad[offset:offset+n],x)]
                dx = [v+g*u for v,u in zip(dx,row)]
            # Scatter-add: repeated token IDs have shared embedding parameters.
            for i,t in enumerate(group.context):
                offset=t*d
                grad[offset:offset+d] = [v+u for v,u in zip(grad[offset:offset+d],dx[i*d:(i+1)*d])]
        if not total:
            raise ValueError("Empty batch")
        loss = _result(fsum(losses)/total)
        return loss, (tuple(_result(g/total) for g in grad) if gradient else None)

    def loss_and_gradient(self, groups: Iterable[ContextGroup]):
        return self._batch(groups, True)

    def evaluate(self, data: ContextDataset) -> LanguageMetrics:
        self._check_data(data)
        ce,_ = self._batch(data.groups, False)
        count=data.predicted_tokens
        return LanguageMetrics(data.documents,count,data.utf8_bytes,ce,_result(exp(ce)),
                               ce*count/(log(2)*data.utf8_bytes) if data.utf8_bytes else None)

    def _check_data(self, data):
        if not isinstance(data, ContextDataset) or data.tokenizer != self.tokenizer or data.window != self.window:
            raise ValueError("Dataset tokenizer/window mismatch")
        if type(data.documents) is not int or data.documents < 1 or type(data.utf8_bytes) is not int or data.utf8_bytes < 0:
            raise ValueError("Invalid dataset counts")

    def complete(self, prompt: str, *, max_tokens: int = 64, temperature: float = 0.0,
                 seed: int = 0) -> Completion:
        _integer(max_tokens, 1, 1024, "max_tokens")
        temp = _scalar(temperature)
        if temp < 0 or (temp != 0 and temp < 1e-6) or type(seed) is not int:
            raise ValueError("Invalid temperature or seed")
        rng = Random(seed)
        context = (*((BOS,)*self.window), *self.tokenizer.encode(prompt))[-self.window:]
        generated = []
        ended = False
        for _ in range(max_tokens):
            logs = self._forward(context)[2]
            if temp == 0:
                k = max(range(self.classes), key=logs.__getitem__)
            else:
                mx = max(logs)
                k = rng.choices(range(self.classes), weights=[exp((s-mx)/temp) for s in logs])[0]
            t = self._token(k)
            if t == EOS:
                ended = True
                break
            generated.append(t)
            context = (*context[1:],t)
        payload = b"".join(self.tokenizer.token_bytes(t) for t in generated)
        try:
            text = payload.decode("utf-8")
            valid = True
        except UnicodeDecodeError:
            text = payload.decode("utf-8",errors="replace")
            valid = False
        return Completion(text,tuple(generated),ended,valid)

    def to_json(self):
        """Exact float round-trip; tokenizer bound into checkpoint."""
        header = {"schema":1,"kind":"causal_mlp","tokenizer":json.loads(self.tokenizer.to_json()),
                  "window":self.window,"embedding":self.embedding,"hidden":self.hidden}
        # Wrap array for readable diffs and bounded-line file tools.
        rows = [",".join(repr(v) for v in self._weights[i:i+8])
                for i in range(0,len(self._weights),8)]
        return json.dumps(header,ensure_ascii=False,separators=(",",":"))[:-1]+',"parameters":[\n'+",\n".join(rows)+"]}\n"

    @classmethod
    def from_json(cls, text: str):
        def unique(pairs):
            obj={}
            for key,val in pairs:
                if key in obj:
                    raise ValueError("Duplicate checkpoint key")
                obj[key]=val
            return obj
        obj=json.loads(text,object_pairs_hook=unique)
        if (not isinstance(obj,dict) or obj.keys() != {"schema","kind","tokenizer","window","embedding","hidden","parameters"}
                or type(obj["schema"]) is not int or obj["schema"] != 1 or obj["kind"] != "causal_mlp"
                or not isinstance(obj["parameters"],list)):
            raise ValueError("Invalid checkpoint schema")
        return cls(Tokenizer.from_json(json.dumps(obj["tokenizer"])),window=obj["window"],
                   embedding=obj["embedding"],hidden=obj["hidden"],parameters=obj["parameters"])


@dataclass(frozen=True, slots=True)
class EpochResult:
    epoch: int
    training_ce: float
    validation_ce: float


@dataclass(frozen=True, slots=True)
class LanguageTrainingResult:
    model: NeuralLanguageModel
    history: tuple[EpochResult, ...]
    selected_epoch: int


def train_language_model(model: NeuralLanguageModel, train: ContextDataset,
                         validation: ContextDataset, *, epochs: int = 20,
                         batch_groups: int = 32, learning_rate: float = 0.01,
                         seed: int = 20261225, on_epoch=None) -> LanguageTrainingResult:
    """Mini-batch Adam from zero moments; keep lowest validation CE (including epoch zero).

    Each batch's exact count-weighted mean gradient uses all its transitions.
    The supplied model is not mutated; test data are never passed here.
    """
    model._check_data(train)
    model._check_data(validation)
    _integer(epochs,1,10000,"epochs")
    _integer(batch_groups,1,100000,"batch_groups")
    lr=_scalar(learning_rate)
    if lr <= 0 or type(seed) is not int:
        raise ValueError("Invalid learning rate or seed")
    model=NeuralLanguageModel(model.tokenizer,window=model.window,embedding=model.embedding,
                              hidden=model.hidden,parameters=model.parameters)
    rng=Random(seed)
    m=[0.0]*model.parameter_count
    v=m.copy()
    history=[]
    best=model.parameters
    best_ce=float("inf")
    best_epoch=0
    step=0
    order=list(train.groups)
    for epoch in range(epochs+1):
        if epoch:
            rng.shuffle(order)
            for i in range(0,len(order),batch_groups):
                _,g=model.loss_and_gradient(order[i:i+batch_groups])
                step+=1
                m=[_result(0.9*a+0.1*b) for a,b in zip(m,g)]
                v=[_result(0.999*a+0.001*b*b) for a,b in zip(v,g)]
                c1,c2=1-0.9**step,1-0.999**step
                model._weights=[_result(w-lr*(a/c1)/(sqrt(b/c2)+1e-8))
                                for w,a,b in zip(model._weights,m,v)]
        tc=model.evaluate(train).cross_entropy_nats
        vc=model.evaluate(validation).cross_entropy_nats
        entry=EpochResult(epoch,tc,vc)
        history.append(entry)
        if vc < best_ce:
            best_ce,best,best_epoch=vc,model.parameters,epoch
        if on_epoch is not None:
            on_epoch(entry)
    chosen=NeuralLanguageModel(model.tokenizer,window=model.window,embedding=model.embedding,
                               hidden=model.hidden,parameters=best)
    return LanguageTrainingResult(chosen,tuple(history),best_epoch)
