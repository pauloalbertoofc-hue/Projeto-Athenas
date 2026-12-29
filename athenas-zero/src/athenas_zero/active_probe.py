"""E-034 advisory finite binary-query planning, never acquisition or truth proof."""
from __future__ import annotations
from functools import lru_cache
from fractions import Fraction
from .portuguese import _digest
from .provenance import valid_id,valid_sha

MAX_HYPOTHESES=16
MAX_PROBES=8
MAX_BUDGET=64
MODES=('fixed','greedy','optimal')

def read_contract(obj,pin):
    if not valid_sha(pin):raise ValueError('Invalid probe contract pin')
    if not isinstance(obj,dict) or set(obj)!={'schema','kind','budget','probes','hypotheses'} or type(obj['schema']) is not int or obj['schema']!=1 or obj['kind']!='finite_binary_probe' or type(obj['budget']) is not int or not 0<=obj['budget']<=MAX_BUDGET or not isinstance(obj['probes'],list) or not 1<=len(obj['probes'])<=MAX_PROBES or not isinstance(obj['hypotheses'],list) or not 1<=len(obj['hypotheses'])<=MAX_HYPOTHESES:raise ValueError('Invalid probe contract schema')
    probes={};hypotheses={}
    for p in obj['probes']:
        if not isinstance(p,dict) or set(p)!={'id','cost','available'} or not valid_id(p['id']) or p['id'] in probes or type(p['cost']) is not int or not 1<=p['cost']<=MAX_BUDGET or type(p['available']) is not bool:raise ValueError('Invalid probe')
        probes[p['id']]=p
    for h in obj['hypotheses']:
        if not isinstance(h,dict) or set(h)!={'id','predictions'} or not valid_id(h['id']) or h['id'] in hypotheses or not isinstance(h['predictions'],dict) or set(h['predictions'])!=set(probes) or any(type(y) is not int or y not in (0,1) for y in h['predictions'].values()):raise ValueError('Invalid hypothesis predictions')
        hypotheses[h['id']]=h['predictions']
    if _digest(obj)!=pin:raise ValueError('Probe contract pin mismatch')
    return probes,hypotheses

def read_transcript(obj,pin,contract_pin,probes,budget):
    if not valid_sha(pin):raise ValueError('Invalid transcript pin')
    if not isinstance(obj,dict) or set(obj)!={'schema','contract_sha256','observations'} or type(obj['schema']) is not int or obj['schema']!=1 or not valid_sha(obj['contract_sha256']) or not isinstance(obj['observations'],list) or len(obj['observations'])>MAX_PROBES:raise ValueError('Invalid transcript schema')
    if _digest(obj)!=pin:raise ValueError('Transcript pin mismatch')
    if obj['contract_sha256']!=contract_pin:raise ValueError('Transcript contract mismatch')
    seen={};spent=0
    for o in obj['observations']:
        if not isinstance(o,dict) or set(o)!={'probe','observed'} or not valid_id(o['probe']) or o['probe'] not in probes or not probes[o['probe']]['available'] or o['probe'] in seen or type(o['observed']) is not int or o['observed'] not in (0,1):raise ValueError('Invalid or repeated observation')
        seen[o['probe']]=o['observed'];spent+=probes[o['probe']]['cost']
    if spent>budget:raise ValueError('Observation budget exceeded')
    return seen,spent

class Planner:
    """Exact worst residual and separate minimum guaranteed identification cost.

    A previously observed or nondiscriminating probe is constant on survivors,
    so it will never partition that subset. This eliminates history from DP state.
    """
    def __init__(self,probes,hypotheses):
        self.probes=probes;self.ids=tuple(sorted(hypotheses));self.full=(1<<len(self.ids))-1
        self.masks={p:sum(1<<i for i,h in enumerate(self.ids) if hypotheses[h][p]) for p in sorted(probes)}
        self.available=tuple(p for p in sorted(probes) if probes[p]['available'])
        self.costs={p:probes[p]['cost'] for p in probes}
        self.worst=lru_cache(maxsize=None)(self._worst)
        self.guarantee=lru_cache(maxsize=None)(self._guarantee)
    def parts(self,s,p):
        one=s&self.masks[p];return s^one,one
    def discriminants(self,s):
        return [p for p in self.available if all(self.parts(s,p))]
    def names(self,s):
        return [h for i,h in enumerate(self.ids) if s>>i&1]
    def _worst(self,s,budget):
        n=s.bit_count()
        if n<=1:return n
        best=n
        for p in self.discriminants(s):
            if self.costs[p]>budget:continue
            x,y=self.parts(s,p);b=budget-self.costs[p]
            best=min(best,max(self.worst(x,b),self.worst(y,b)))
            if best==1:break
        return best
    def _guarantee(self,s):
        if s.bit_count()<=1:return 0
        costs=[]
        for p in self.discriminants(s):
            x,y=self.parts(s,p);a,b=self.guarantee(x),self.guarantee(y)
            if a is not None and b is not None:costs.append(self.costs[p]+max(a,b))
        return min(costs) if costs else None
    def select(self,s,budget,mode):
        feasible=[p for p in self.discriminants(s) if self.costs[p]<=budget]
        if not feasible:return None
        def worst_child(p):
            a,b=self.parts(s,p);remaining=budget-self.costs[p]
            return max(self.worst(a,remaining),self.worst(b,remaining))
        if mode=='fixed':return feasible[0]
        if mode=='greedy':
            return min(feasible,key=lambda p:(-Fraction(s.bit_count()-max(x.bit_count() for x in self.parts(s,p)),self.costs[p]),self.costs[p],p))
        return min(feasible,key=lambda p:(worst_child(p),self.costs[p],p))

def plan(contract,contract_pin,transcript,transcript_pin,mode='optimal'):
    if mode not in MODES:raise ValueError('Invalid planning mode')
    probes,hypotheses=read_contract(contract,contract_pin)
    observations,spent=read_transcript(transcript,transcript_pin,contract_pin,probes,contract['budget'])
    engine=Planner(probes,hypotheses);s=engine.full;remaining=contract['budget']-spent
    for p,y in observations.items():s&=engine.masks[p] if y else engine.full^engine.masks[p]
    candidates=engine.names(s);discriminants=engine.discriminants(s);feasible=[p for p in discriminants if engine.costs[p]<=remaining]
    guaranteed=engine.guarantee(s) if s else None
    rec=None
    if not s:status='inconsistent_observations'
    elif len(candidates)==1:status='identified_relative_to_contract'
    elif not discriminants:status='indistinguishable'
    elif not feasible:status='budget_limited'
    else:
        status='request_observation';selected=engine.select(s,remaining,mode);zero,one=engine.parts(s,selected);cost=engine.costs[selected]
        rec={'probe':selected,'cost':cost,'if_0':engine.names(zero),'if_1':engine.names(one),
             'worst_immediate_residual':max(zero.bit_count(),one.bit_count()),
             'optimal_residual_after_request':max(engine.worst(zero,remaining-cost),engine.worst(one,remaining-cost))}
    # Equivalence classes expose indistinguishability even before a terminal node.
    groups={}
    for i,h in enumerate(engine.ids):
        if s>>i&1:groups.setdefault(tuple(hypotheses[h][p] for p in engine.available),[]).append(h)
    return {'scope':'experimental_advisory_probe_planning_only','mode':mode,'status':status,'contract_sha256':contract_pin,'transcript_sha256':transcript_pin,
            'survivors':candidates,'observation_count':len(observations),'spent':spent,'remaining_budget':remaining,
            'minimum_guaranteed_identification_cost':guaranteed,'optimal_worst_residual':engine.worst(s,remaining),
            'guaranteed_identification_within_budget':guaranteed is not None and guaranteed<=remaining,
            'accessible_equivalence_classes':sorted(groups.values()),'available_discriminants':discriminants,
            'inaccessible_discriminants':[p for p in sorted(probes) if not probes[p]['available'] and all(engine.parts(s,p))],
            'recommendation':rec,'observations_acquired':False,'hypothesis_truth_verified':False}
