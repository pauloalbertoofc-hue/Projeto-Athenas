"""E-049: prospective repartitioning with immutable reserved points and fixed acquisition."""
from __future__ import annotations

from collections import Counter
from copy import deepcopy
from functools import lru_cache
from itertools import combinations
from math import comb

from .guarded_discovery import read_design
from .induction import read_contract,compile_candidates
from .portuguese import _digest
from .residual_abstention import _encode


def _schedule(points,costs,budget):
    """Maximal affordable schedule under E-045 fixed cheapest/ID policy."""
    result=[]
    for p in sorted(points,key=lambda p:(costs[p],p)):
        if costs[p]>budget:break
        result.append(p);budget-=costs[p]
    return tuple(result)


def _ball(size,radius):
    return sum(comb(size,j) for j in range(min(size,radius)+1))


class _Pairs:
    """Bit position i*K+j represents ordered internal tables (i,j)."""
    def __init__(self,words,n):
        self.words=words;self.k=k=len(words);self.all=(1<<(k*k))-1
        self.equal=[]
        block=(1<<k)-1
        for i in range(n):
            one=sum(1<<j for j,w in enumerate(words) if w&(1<<i))
            self.equal.append(sum((one if w&(1<<i) else block^one)<<(j*k) for j,w in enumerate(words)))
        self.near=lru_cache(None)(self._near)

    def _near(self,subset,radius):
        if radius<0:return 0
        if subset.bit_count()<=radius:return self.all
        bit=subset&-subset;rest=subset^bit
        same=self.equal[bit.bit_length()-1]
        return (self.near(rest,radius)&same)|(self.near(rest,radius-1)&(self.all^same))

    def close(self):self.near.cache_clear()


def _mask(points,positions):
    return sum(1<<positions[p] for p in points)


def _score(row):
    return (-row['guarded_robust_candidate_count'],row['confusable_internal_external_pairs'])


def _key(row):
    return (*_score(row),row['total_cost'],tuple(row['discovery_point_ids']))


class _Portfolio:
    def __init__(self,contract,cp,design,dp):
        fs,points,bases=read_contract(contract,cp)
        roles,patterns=read_design(design,dp,cp,points)
        self.contract=contract;self.design=design;self.roles=roles
        self.ids=tuple(sorted(points));self.index={p:i for i,p in enumerate(self.ids)}
        self.n=len(self.ids);self.visible=tuple(sorted(roles['discovery']+roles['validation']))
        self.costs={**design['discovery']['costs'],**design['validation']['costs']}
        self.family=compile_candidates(fs,points,bases,{},contract['max_degree'],contract['max_terms'],'structured')
        self.words=tuple(_encode(c['predictions'],self.ids) for c in self.family)
        self.known=set(self.words);self.k=len(self.words)
        self.pairs=_Pairs(self.words,self.n)
        self.patterns=tuple((_mask([p for p,y in pat.items() if y is not None],self.index),_encode(pat,self.ids),name)
                            for name,pat in sorted(patterns.items()))
        self.dc=design['discovery']['max_errors'];self.vc=design['validation']['max_errors']
        self.db=design['discovery']['budget'];self.vb=design['validation']['budget']
        self.metrics=lru_cache(None)(self._metrics)

    def _metrics(self,dm,vm):
        d,v=dm.bit_count(),vm.bit_count()
        volume=(1<<(self.n-d-v))*_ball(d,2*self.dc)*_ball(v,2*self.vc)
        pairs=self.pairs.near(dm,2*self.dc)&self.pairs.near(vm,2*self.vc)
        total=self.k*volume-pairs.bit_count()
        if total<0:raise ValueError('Invalid pair count')
        pure=[];guarded=[]
        if volume<=self.k:
            block=(1<<self.k)-1
            for i,word in enumerate(self.words):
                if ((pairs>>(i*self.k))&block).bit_count()!=volume:continue
                name=self.family[i]['id'];pure.append(name)
                if not any(((word^pat)&dm&mask).bit_count()<=2*self.dc and
                           ((word^pat)&vm&mask).bit_count()<=2*self.vc for mask,pat,_ in self.patterns):
                    guarded.append(name)
        return total,volume,tuple(pure),tuple(guarded)

    def row(self,dids):
        dids=tuple(sorted(dids));v_ids=tuple(p for p in self.visible if p not in dids)
        ds=_schedule(dids,self.costs,self.db);vs=_schedule(v_ids,self.costs,self.vb)
        dm,vm=_mask(ds,self.index),_mask(vs,self.index)
        total,volume,pure,guarded=self.metrics(dm,vm)
        dcost=sum(self.costs[p] for p in ds);vcost=sum(self.costs[p] for p in vs)
        return {'discovery_point_ids':list(dids),'validation_point_ids':list(v_ids),
                'discovery_schedule':list(ds),'validation_schedule':list(vs),'discovery_cost':dcost,'validation_cost':vcost,
                'total_cost':dcost+vcost,'confusion_ball_table_count_per_internal':volume,
                'confusable_internal_external_pairs':total,'class_pure_robust_candidate_count':len(pure),
                'guarded_robust_candidate_count':len(guarded),'class_pure_candidate_ids':list(pure),
                'guarded_robust_candidate_ids':list(guarded),'universal_class_discrimination_possible':total==0,
                'universal_guarded_discrimination_possible':len(guarded)==self.k}

    def witness(self,row):
        if not row['confusable_internal_external_pairs']:return None
        ds,vs=row['discovery_schedule'],row['validation_schedule']
        dm,vm=_mask(ds,self.index),_mask(vs,self.index)
        # First find a candidate whose confusable full-table ball isn't filled by the family.
        pure=set(row['class_pure_candidate_ids'])
        i=next(i for i,c in enumerate(self.family) if c['id'] not in pure);word=self.words[i]
        outside=next(w for w in range(1<<self.n) if w not in self.known and
                     ((w^word)&dm).bit_count()<=2*self.dc and ((w^word)&vm).bit_count()<=2*self.vc)
        def table(w):return {p:(w>>self.index[p])&1 for p in self.ids}
        def common(schedule,cap):
            result={p:(word>>self.index[p])&1 for p in schedule}
            difference=[p for p in schedule if (word^outside)&(1<<self.index[p])]
            # Switch at most cap disagreements to the external table, leaving at most cap for it.
            for p in difference[:cap]:result[p]^=1
            return result
        return {'internal_candidate_id':self.family[i]['id'],'internal_table':table(word),'external_table':table(outside),
                'hypothetical_discovery_responses':common(ds,self.dc),'hypothetical_validation_responses':common(vs,self.vc)}

    def derive(self,row):
        c=deepcopy(self.contract);d=deepcopy(self.design);dis=set(row['discovery_point_ids'])
        for p in c['points']:
            if p['role']!='reserved':p['role']='discovery' if p['id'] in dis else 'validation'
        cp=_digest(c);d['contract_sha256']=cp
        for role in ('discovery','validation'):
            d[role]['strategy']='fixed'
            d[role]['costs']={p:self.costs[p] for p in row[role+'_point_ids']}
        dp=_digest(d)
        _,points,_=read_contract(c,cp);read_design(d,dp,cp,points)
        return {'contract':c,'contract_sha256':cp,'design':d,'design_sha256':dp}

    def close(self):self.metrics.cache_clear();self.pairs.close()


def propose(contract,contract_pin,design,design_pin):
    """Compare fresh templates only. No observed answers may be supplied."""
    p=_Portfolio(contract,contract_pin,design,design_pin)
    try:
        base=p.row(p.roles['discovery']);best=base;count=0
        strict_better=equal=worse=0
        for dis in combinations(p.visible,len(p.roles['discovery'])):
            row=p.row(dis);count+=1
            if _score(row)<_score(base):strict_better+=1
            elif _score(row)==_score(base):equal+=1
            else:worse+=1
            if _key(row)<_key(best):best=row
        if count!=comb(len(p.visible),len(p.roles['discovery'])):raise ValueError('Incomplete portfolio')
        groups=Counter(w&_mask(p.visible,p.index) for w in p.words)
        completions=1<<len(p.roles['reserved'])
        floor=sum(k*(completions-k) for k in groups.values())
        fixed=sum(k for k in groups.values() if k<completions)
        if best['confusable_internal_external_pairs']<floor:raise ValueError('Impossible structural bound')
        base={**base,'mixed_witness':p.witness(base)}
        best={**best,'mixed_witness':p.witness(best)}
        status=('scientific_objective_improved' if _score(best)<_score(base) else
                'cost_reduced_only' if best['total_cost']<base['total_cost'] else 'no_scientific_or_cost_improvement')
        return {'scope':'experimental_advisory_discriminating_design_only','status':status,
                'source_contract_sha256':contract_pin,'source_design_sha256':design_pin,
                'universe_table_count':1<<p.n,'grammar_candidate_count':p.k,'reserved_point_ids':p.roles['reserved'],
                'costs_per_observable_point':p.costs,'discovery_budget':p.db,'validation_budget':p.vb,
                'max_discovery_errors':p.dc,'max_validation_errors':p.vc,
                'assignments_evaluated':count,'fixed_schedule_pairs_evaluated':p.metrics.cache_info().currsize,
                'assignments_scientifically_better_than_baseline':strict_better,'assignments_scientifically_equal_to_baseline':equal,
                'assignments_scientifically_worse_than_baseline':worse,
                'irreducible_same_observable_pairs':floor,'irreducibly_ambiguous_candidate_count':fixed,
                'baseline':base,'recommended':best,'baseline_fixed_template':p.derive(base),'recommended_new_template':p.derive(best),
                'fixed_policy_comparison':True,'adaptive_policies_compared':False,'reserved_partition_preserved':True,
                'operational_policy_changed':False,'experiment_activated':False,'scientific_acceptance':False,
                'conditional_membership_accepted_by_rule':False,'observations_acquired':False,'discovery_outcomes_used':False,
                'validation_outcomes_used':False,'reserved_outcomes_used':False,'outside_coverage_verified':False,
                'unknown_probability_estimated':False,'policy_chronology_verified':False,'validation_independence_verified':False,
                'error_bounds_verified':False,'hypothesis_truth_verified':False,'new_hypothesis_promoted':False}
    finally:p.close()
