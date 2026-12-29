"""E-035 bounded-error advisory planning; no observations acquired or truth certified."""
from __future__ import annotations
from functools import lru_cache
from fractions import Fraction
from math import comb
from .active_probe import read_contract as read_ideal,read_transcript
from .portuguese import _digest
from .provenance import valid_sha

MAX_ERRORS=2
MODES=('fixed','greedy','optimal')

def ideal_contract(contract):
    return {**{k:v for k,v in contract.items() if k!='max_errors'},'kind':'finite_binary_probe'}

def read_contract(obj,pin):
    if not valid_sha(pin):raise ValueError('Invalid noisy contract pin')
    if not isinstance(obj,dict) or set(obj)!={'schema','kind','budget','probes','hypotheses','max_errors'} or obj['kind']!='finite_noisy_binary_probe' or type(obj['max_errors']) is not int or not 0<=obj['max_errors']<=MAX_ERRORS:raise ValueError('Invalid noisy probe contract')
    plain=ideal_contract(obj);p,h=read_ideal(plain,_digest(plain))
    if _digest(obj)!=pin:raise ValueError('Noisy contract pin mismatch')
    return p,h,obj['max_errors']

@lru_cache(None)
def ball_volume(n,r):
    if r<0:return 0
    return sum(comb(n,k) for k in range(min(n,r)+1))

class RobustPlanner:
    def __init__(self,probes,hypotheses):
        self.ids=tuple(sorted(hypotheses));self.probes=tuple(sorted(p for p,v in probes.items() if v['available']))
        self.costs=tuple(probes[p]['cost'] for p in self.probes)
        self.patterns=tuple(sum(hypotheses[h][p]<<i for i,p in enumerate(self.probes)) for h in self.ids)
        self.full=(1<<len(self.probes))-1
        self.worst=lru_cache(None)(self._worst);self.guarantee=lru_cache(None)(self._guarantee)
    def count(self,s):return sum(r>=0 for r in s)
    def names(self,s):return [h for h,r in zip(self.ids,s) if r>=0]
    def transition(self,s,i,y):
        return tuple(max(-1,r-int((pattern>>i&1)!=y)) if r>=0 else -1 for r,pattern in zip(s,self.patterns))
    def pair_overlaps(self,s,t):
        out=[]
        for j,r in enumerate(s):
            if r<0:continue
            for k in range(j+1,len(s)):
                if s[k]<0:continue
                d=((self.patterns[j]^self.patterns[k])&t).bit_count()
                if d<=r+s[k]:out.append((j,k,d,r+s[k]))
        return out
    def equivalence(self,s,t):
        n=t.bit_count();groups={}
        for j,r in enumerate(s):
            if r<0:continue
            key=('all',) if r>=n else (self.patterns[j]&t,r)
            groups.setdefault(key,[]).append(self.ids[j])
        return sorted(groups.values())
    def indices(self,t):
        return [i for i in range(len(self.probes)) if t>>i&1]
    def branches(self,s,t,i):
        return [(q,t^(1<<i)) for y in (0,1) if self.count(q:=self.transition(s,i,y))]
    def useful(self,s,t):
        return [i for i in self.indices(t) if len(self.branches(s,t,i))==2]
    def volume(self,s,t):
        return sum(ball_volume(t.bit_count(),r) for r in s)
    def _worst(self,s,t,b):
        n=self.count(s)
        if n<=1 or not t or len(self.equivalence(s,t))==1:return n
        best=n
        for i in self.useful(s,t):
            if self.costs[i]>b:continue
            best=min(best,max(self.worst(q,u,b-self.costs[i]) for q,u in self.branches(s,t,i)))
            if best==1:break
        return best
    def _guarantee(self,s,t):
        n=self.count(s)
        if n<=1:return 0
        if self.pair_overlaps(s,t):return None
        costs=[]
        for i in self.useful(s,t):
            subs=[self.guarantee(q,u) for q,u in self.branches(s,t,i)]
            if all(x is not None for x in subs):costs.append(self.costs[i]+max(subs))
        return min(costs) if costs else None
    def greedy_key(self,s,t,i):
        reduction=self.volume(s,t)-max(self.volume(q,u) for q,u in self.branches(s,t,i))
        return (-Fraction(reduction,self.costs[i]),self.costs[i],self.probes[i])
    def select(self,s,t,b,mode):
        feasible=[i for i in self.useful(s,t) if self.costs[i]<=b]
        if not feasible:return None
        if mode=='fixed':return feasible[0]
        if mode=='greedy':return min(feasible,key=lambda i:self.greedy_key(s,t,i))
        return min(feasible,key=lambda i:(max(self.worst(q,u,b-self.costs[i]) for q,u in self.branches(s,t,i)),*self.greedy_key(s,t,i)))

def plan(contract,contract_pin,transcript,transcript_pin,mode='optimal'):
    if mode not in MODES:raise ValueError('Invalid noisy planning mode')
    probes,hypotheses,e=read_contract(contract,contract_pin)
    observations,spent=read_transcript(transcript,transcript_pin,contract_pin,probes,contract['budget'])
    engine=RobustPlanner(probes,hypotheses);s=(e,)*len(engine.ids);t=engine.full;b=contract['budget']-spent
    for p,y in observations.items():
        i=engine.probes.index(p);s=engine.transition(s,i,y);t^=1<<i
    survivors=engine.names(s);n=len(survivors);groups=engine.equivalence(s,t);overlaps=engine.pair_overlaps(s,t)
    g=engine.guarantee(s,t) if n else None;rec=None
    if not n:status='inconsistent_under_error_bound'
    elif n==1:status='identified_under_error_bound'
    elif len(groups)==1:status='indistinguishable_under_error_bound'
    elif not any(engine.costs[i]<=b for i in engine.useful(s,t)):status='budget_limited'
    else:
        status='request_observation';i=engine.select(s,t,b,mode);u=t^(1<<i);branches={}
        for y in (0,1):
            q=engine.transition(s,i,y);names=engine.names(q)
            branches[str(y)]={'survivors':names,'remaining_error_allowances':{h:r for h,r in zip(engine.ids,q) if r>=0},'possible_under_bound':bool(names)}
        rec={'probe':engine.probes[i],'cost':engine.costs[i],'branches':branches,
             'worst_immediate_residual':max(len(x['survivors']) for x in branches.values()),
             'optimal_residual_after_request':max(engine.worst(q,u,b-engine.costs[i]) for q,_ in engine.branches(s,t,i))}
    # Discrepancies are derived from the actual transcript even for eliminated hypotheses.
    counts={h:sum(hypotheses[h][p]!=y for p,y in observations.items()) for h in engine.ids}
    return {'scope':'experimental_advisory_bounded_error_planning_only','mode':mode,'status':status,'contract_sha256':contract_pin,'transcript_sha256':transcript_pin,
            'max_errors':e,'survivors':survivors,'discrepancies_by_hypothesis':counts,
            'remaining_error_allowances':{h:r for h,r in zip(engine.ids,s) if r>=0},
            'observation_count':len(observations),'spent':spent,'remaining_budget':b,
            'minimum_guaranteed_identification_cost':g,'guaranteed_identification_within_budget':g is not None and g<=b,
            'optimal_worst_residual':engine.worst(s,t,b),'accessible_response_equivalence_classes':groups,
            'overlapping_response_pairs':[{'hypotheses':[engine.ids[j],engine.ids[k]],'distance':d,'combined_remaining_allowance':r} for j,k,d,r in overlaps],
            'remaining_accessible_probes':[engine.probes[i] for i in engine.indices(t)],'two_answer_probes':[engine.probes[i] for i in engine.useful(s,t)],'recommendation':rec,
            'error_bound_verified':False,'observations_acquired':False,'hypothesis_truth_verified':False}
