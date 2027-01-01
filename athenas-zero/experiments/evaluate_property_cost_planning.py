"""E-053 independent oracle: maximize guaranteed coverage as a function of cost allowance."""
from functools import lru_cache
from itertools import product
from pathlib import Path
import json
from athenas_zero.property_validation_planning import prepare as prior_prepare,plan as prior_plan
from athenas_zero.property_cost_planning import prepare,plan
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.portuguese import _digest
from evaluate_partial_property_certification import load,run,truth_on_table
from evaluate_property_validation_planning import Oracle

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'property_cost_planning_v1'
OUT=ROOT/'experiments'/'results'/'property_cost_planning_v1.json'


class CostOracle:
    """Dual recurrence by allowance, not production per-target minimum cost vectors."""
    def __init__(self,history):
        self.h=history;self.n=len(history.o.props)
        self.capacity=lru_cache(None)(self._capacity)
        self.prior_worst_cost=lru_cache(None)(self._prior_worst_cost)
        self.frontier=lru_cache(None)(self._frontier)

    def balance(self,h):return self.h.budget-sum(self.h.costs[p] for p,y in h)
    def count(self,h):return self.n-self.h.state(h)[1][0]

    def _capacity(self,h,allowance):
        best=self.count(h)
        for p in self.h.options(h):
            c=self.h.costs[p]
            if c<=allowance:
                best=max(best,min(self.capacity(self.h.child(h,p,y),allowance-c) for y in (0,1)))
        return best

    def _frontier(self,h):
        rows=[]
        for c in range(self.balance(h)+1):
            q=self.capacity(h,c)
            if not rows or q>rows[-1]['guaranteed_certified_count']:
                rows.append({'worst_additional_cost':c,'guaranteed_certified_count':q})
        return rows

    def floor_cost(self,h,target):
        return next((r['worst_additional_cost'] for r in self.frontier(h) if r['guaranteed_certified_count']>=target),None)

    def _prior_worst_cost(self,h):
        p=self.h.choose(h,True)
        return 0 if p is None else self.h.costs[p]+max(self.prior_worst_cost(self.h.child(h,p,y)) for y in (0,1))

    def candidate(self,h,p,target):
        children=[self.floor_cost(self.h.child(h,p,y),target) for y in (0,1)]
        return None if None in children else self.h.costs[p]+max(children)

    def choose(self,h,target):
        if self.count(h)>=target:return None
        options=[p for p in self.h.options(h) if self.candidate(h,p,target) is not None]
        assert options
        return min(options,key=lambda p:(self.candidate(h,p,target),
                    max(self.h.score(self.h.child(h,p,y),True) for y in (0,1)),self.h.costs[p],p))

    def check(self,h,r,target):
        u,s=self.h.state(h);picked=self.choose(h,target);nxt=r['next_observation']
        assert (nxt['point'] if nxt else None)==picked
        assert r['remaining_cost_coverage_frontier']==self.frontier(h)
        assert r['minimum_worst_additional_cost']==self.floor_cost(h,target)
        assert r['maximum_guaranteed_certified_count_from_prefix']==self.frontier(h)[-1]['guaranteed_certified_count']
        assert r['target_count']==target and r['current_invariant_count']==self.count(h)
        assert r['target_reached']==(self.count(h)>=target)
        assert r['compatible_table_count']==u.bit_count()
        assert [r[k] for k in ('outside_family_compatible_count','residual_compatible_count','outside_survivor_count','internal_compatible_count')]==list(s[1:])
        assert r['spent']==self.h.budget-self.balance(h) and r['balance']==self.balance(h)
        voluntary=picked is None and bool(self.h.options(h))
        assert r['voluntary_stop']==voluntary
        assert r['candidate_observations_are_hypothetical_after_target']==voluntary
        assert (r['status']=='property_target_reached')==voluntary
        accept=picked is None and not voluntary and bool(s[4]) and not(s[1] or s[2] or s[3])
        assert r['conditional_membership_accepted_by_rule']==accept
        assert r['decision']==('await_observation' if picked is not None else 'conditional_membership_supported' if accept else 'abstain')
        assert [x['point'] for x in r['candidate_observations']]==self.h.options(h)
        for row in r['candidate_observations']:
            p=row['point'];assert row['cost']==self.h.costs[p]
            assert row['worst_additional_cost_for_target']==self.candidate(h,p,target)
            for y,branch in enumerate(row['branches']):
                child=self.h.child(h,p,y)
                assert branch=={'observed':y,'immediate_certified_count':self.count(child),
                                'minimum_worst_additional_cost_after_observation':self.floor_cost(child,target)}
        return picked

    def clear(self):
        self.capacity.cache_clear();self.prior_worst_cost.cache_clear();self.frontier.cache_clear();self.h.clear()


def simulate(case,ans,oracle,df,v_error_point,scenario):
    c,d,vp,pp,ap,cp=[case[k] for k in ('contract','design','validation_policy','property_policy','planner_policy','cost_policy')]
    dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
    while True:
        dr=run(discovery,c,d,dt)
        if not dr['next_observation']:break
        p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':ans[p]^int(len(dt['observations'])<df)})
    proposal=dr['proposal'];history=oracle.history(dt);ref=CostOracle(history)
    frontier=ref.frontier(());target=frontier[-1]['guaranteed_certified_count']
    # With a nonempty monotonic compatible universe, allowing stop cannot increase
    # the maximin floor beyond the same forced-continuation E-052 policy optimum.
    assert target==len(oracle.props)-history.best((),True)[0]
    prior_worst_cost=ref.prior_worst_cost(())
    root_min=ref.floor_cost((),target);assert root_min<=prior_worst_cost
    rows={};prefix_checks=0;plan_checks=0;frontier_checks=0;frontier_points=0
    for method in ('property','cost'):
        cost=(method=='cost')
        prepared=run(prepare,c,d,dt,proposal,vp,pp,ap,cp) if cost else run(prior_prepare,c,d,dt,proposal,vp,pp,ap)
        if cost:
            assert prepared['root_frontier']==frontier and prepared['maximum_guaranteed_certified_count']==target
            assert prepared['target_count']==target and prepared['minimum_worst_case_cost']==root_min
            frontier_checks+=1;frontier_points+=len(frontier)
        vt={'schema':1,'design_sha256':prepared['binding_sha256'],'observations':[]}
        while True:
            h=tuple(sorted((x['point'],x['observed']) for x in vt['observations']))
            output=run(plan,c,d,dt,proposal,vp,pp,ap,cp,vt) if cost else run(prior_plan,c,d,dt,proposal,vp,pp,ap,vt)
            vr=output['planning'];r=output['property_assessment']
            p=ref.check(h,vr,target) if cost else history.check_plan(h,vr,True);plan_checks+=1
            if cost:
                assert output['root_frontier']==frontier and output['root_minimum_worst_case_cost']==root_min
                frontier_checks+=1;frontier_points+=len(vr['remaining_cost_coverage_frontier'])
                assert vr['spent']+vr['minimum_worst_additional_cost']<=root_min
            vals=history.check_properties(h,vr,r,True,case,(('cost_policy_sha256','cost_policy'),) if cost else ())
            if p is None:break
            prefix_checks+=len(vals)
            vt['observations'].append({'point':p,'observed':ans[p]^int(p==v_error_point)})
        de=sum(ans[o['point']]!=o['observed'] for o in dt['observations'])
        ve=sum(ans[o['point']]!=o['observed'] for o in vt['observations'])
        over=de>d['discovery']['max_errors'] or ve>d['validation']['max_errors']
        assert scenario!='within_bounds' or not over
        assert sum(x is not None for x in vals)>=target
        assert vr['spent']<=(root_min if cost else prior_worst_cost)
        rows[method]={'validation':vt['observations'],'cost':vr['spent'],'v_errors':ve,'over_bound':over,
                      'membership':vr['decision'],'properties':vals,'voluntary_stop':cost and vr['voluntary_stop']}
    ref.clear()
    return {'case':case['id'],'size':case['size'],'scenario':scenario,'d_errors':de,'v_error_point':v_error_point,
            'discovery':dt['observations'],'target_count':target,'root_frontier':frontier,'prior_worst_case_cost':prior_worst_cost,
            'minimum_worst_case_cost':root_min,'methods':rows,'prefix_property_checks':prefix_checks,'plan_checks':plan_checks,
            'frontier_checks':frontier_checks,'frontier_breakpoint_checks':frontier_points}


def summarize(rows):
    result={'pairs':len(rows),'queries_per_method':sum(len(x['truth']) for x in rows),
            'guaranteed_target_total_each':sum(x['target_count'] for x in rows),
            'prior_worst_case_cost_total':sum(x['prior_worst_case_cost'] for x in rows),
            'minimum_worst_case_cost_total':sum(x['minimum_worst_case_cost'] for x in rows),
            'worst_cost_strict_improvement':sum(x['minimum_worst_case_cost']<x['prior_worst_case_cost'] for x in rows)}
    for method in ('property','cost'):
        decisions=[(q,t) for x in rows for q,t in zip(x['methods'][method]['properties'],x['truth']) if q is not None]
        result[method]={'certified':len(decisions),'wrong':sum(q!=t for q,t in decisions),
                        'abstained':result['queries_per_method']-len(decisions),
                        'cost':sum(x['methods'][method]['cost'] for x in rows),
                        'observations':sum(len(x['methods'][method]['validation']) for x in rows),
                        'membership_supported':sum(x['methods'][method]['membership']=='conditional_membership_supported' for x in rows),
                        'membership_wrong':sum(x['methods'][method]['membership']=='conditional_membership_supported' and x['reference_class']!='representable' for x in rows),
                        'voluntary_stops':sum(x['methods'][method]['voluntary_stop'] for x in rows)}
    cov_delta=[sum(q is not None for q in x['methods']['cost']['properties'])-sum(q is not None for q in x['methods']['property']['properties']) for x in rows]
    cost_delta=[x['methods']['cost']['cost']-x['methods']['property']['cost'] for x in rows]
    for key,delta in [('realized_coverage',cov_delta),('realized_cost',cost_delta)]:
        result[key+'_higher']=sum(x>0 for x in delta);result[key+'_equal']=sum(x==0 for x in delta);result[key+'_lower']=sum(x<0 for x in delta)
    result['different_sequences']=sum([o['point'] for o in x['methods']['cost']['validation']]!=[o['point'] for o in x['methods']['property']['validation']] for x in rows)
    result['zero_guarantee_targets']=sum(x['target_count']==0 for x in rows)
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    for case in cases:
        oracle=Oracle(case);d=case['design'];ans=outcomes[case['id']]
        assert set(ans)==set(d['discovery']['costs'])|set(d['validation']['costs'])
        for df,ve in ([(0,None)] if case['size']==2 else product((0,1),(None,case['focus']))):
            rows.append(simulate(case,ans,oracle,df,ve,'within_bounds'))
        rows.append(simulate(case,ans,oracle,d['discovery']['max_errors']+1,None,'over_bound_probe'))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json');by_id={c['id']:c for c in cases}
    for row in rows:
        ref=refs[row['case']];t=ref['truth'];row['reference_class']=ref['class']
        row['truth']=[truth_on_table(p,t) for p in by_id[row['case']]['property_policy']['properties']]
        for m in row['methods'].values():
            if not m['over_bound']:
                assert all(q is None or q==truth for q,truth in zip(m['properties'],row['truth']))
                assert m['membership']!='conditional_membership_supported' or ref['class']=='representable'
    within=[r for r in rows if r['scenario']=='within_bounds']
    stress=[r for r in rows if r['scenario']=='over_bound_probe']
    violated=[r for r in stress if all(m['over_bound'] for m in r['methods'].values())]
    assert len(violated)==sum(any(m['over_bound'] for m in r['methods'].values()) for r in stress)
    return {'worlds':len(cases),'within_bounds':summarize(within),'stress_all':summarize(stress),
            'stress_effective_violation':summarize(violated),'stress_not_effective_count':len(stress)-len(violated),
            'by_size':{str(n):summarize([r for r in within if r['size']==n]) for n in (2,3,4)},
            **{k:sum(x[k] for x in rows) for k in ('prefix_property_checks','plan_checks','frontier_checks','frontier_breakpoint_checks')},
            'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-053','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_property_cost_frontier_only','scientific_acceptance':False,'reserved_outcomes_used_by_module':False,
            'new_hypothesis_promoted':False,'property_promoted_to_fact':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for key in ('within_bounds','stress_effective_violation','by_size'):
            print(split,key,json.dumps(report[split][key],sort_keys=True))
