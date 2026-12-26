"""Explicit single-head scaled dot-product attention and its adjoint."""
from __future__ import annotations

from dataclasses import dataclass
from math import exp, fsum, sqrt
from operator import mul

from .numerics import _result, _scalar


@dataclass(frozen=True, slots=True)
class AttentionResult:
    values: tuple[tuple[float, ...], ...]
    weights: tuple[tuple[float, ...], ...]


@dataclass(frozen=True, slots=True)
class AttentionGradient:
    query: tuple[tuple[float, ...], ...]
    key: tuple[tuple[float, ...], ...]
    value: tuple[tuple[float, ...], ...]


def _rows(matrix):
    rows = [list(map(_scalar, row)) for row in matrix]
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("Expected a nonempty rectangular matrix")
    return rows


def _validate(q,k,v):
    q,k,v = map(_rows,(q,k,v))
    if len(q)!=len(k) or len(q)!=len(v) or len(q[0])!=len(k[0]):
        raise ValueError("Incompatible self-attention shapes")
    return q,k,v


def _attention(q,k,v,*,uniform=False):
    """Only j<=i is visited; future entries are represented by literal zero."""
    n,d=len(q),len(q[0])
    scale=1/sqrt(d)
    weights,output=[],[]
    for i,qi in enumerate(q):
        if uniform:
            a=[1/(i+1)]*(i+1)
        else:
            scores=[_result(sum(map(mul,qi,k[j]))*scale) for j in range(i+1)]
            mx=max(scores)
            exps=[exp(s-mx) for s in scores]
            denom=fsum(exps)
            a=[e/denom for e in exps]
        output.append([_result(sum(a[j]*v[j][r] for j in range(i+1))) for r in range(len(v[0]))])
        weights.append(a+[0.0]*(n-i-1))
    return output,weights


def _backward(q,k,v,weights,dy,*,uniform=False):
    n,d,dv=len(q),len(q[0]),len(v[0])
    scale=1/sqrt(d)
    dq=[[0.0]*d for _ in q]; dk=[[0.0]*d for _ in k]; dval=[[0.0]*dv for _ in v]
    for i,up in enumerate(dy):
        if not any(up):
            continue
        a=weights[i]
        for j in range(i+1):
            dval[j]=[x+a[j]*g for x,g in zip(dval[j],up)]
        if uniform:
            continue
        da=[sum(map(mul,up,v[j])) for j in range(i+1)]
        mean=sum(a[j]*da[j] for j in range(i+1))
        for j in range(i+1):
            ds=a[j]*(da[j]-mean)*scale
            dq[i]=[x+ds*y for x,y in zip(dq[i],k[j])]
            dk[j]=[x+ds*y for x,y in zip(dk[j],q[i])]
    return dq,dk,dval


def causal_attention(query,key,value,*,uniform=False):
    """Attention on equal-length matrices; value width may differ from Q/K."""
    if type(uniform) is not bool:
        raise TypeError("uniform must be bool")
    q,k,v=_validate(query,key,value)
    o,a=_attention(q,k,v,uniform=uniform)
    return AttentionResult(tuple(map(tuple,o)),tuple(map(tuple,a)))


def causal_attention_backward(query,key,value,upstream,*,uniform=False):
    """Vector-Jacobian product wrt Q, K, V; recompute the trusted weights."""
    if type(uniform) is not bool:
        raise TypeError("uniform must be bool")
    q,k,v=_validate(query,key,value)
    dy=_rows(upstream)
    if len(dy)!=len(q) or len(dy[0])!=len(v[0]):
        raise ValueError("Invalid upstream shape")
    _,a=_attention(q,k,v,uniform=uniform)
    parts=_backward(q,k,v,a,dy,uniform=uniform)
    return AttentionGradient(*(tuple(tuple(_result(x) for x in row) for row in part) for part in parts))
