"""E-052 independent minimax by explicit worlds, assignment cubes and arithmetic predicates."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.countermodel_planning import prepare as base_prepare,plan_validation
from athenas_zero.partial_property_certification import assess
from athenas_zero.property_validation_planning import prepare,plan
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.portuguese import _digest
from evaluate_partial_property_certification import load,run,truth_on_table
from evaluate_residual_abstention import oracle_family

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'property_validation_planning_v1'
OUT=ROOT/'experiments'/'results'/'property_validation_planning_v1.json'


def mask_from_pred(n,pred):
    raw=bytearray((1<<n)//8)
    for w in range(1<<n):
        if pred(w):raw[w//8]|=1<<(w%8)
    return int.from_bytes(raw,'little')


class Oracle:
    def __init__(self,case):
        self.c=case['contract'];self.d=case['design'];self.props=case['property_policy']['properties']
        self.ids=sorted(p['id'] for p in self.c['points']);n=len(self.ids);self.pos={p:i for i,p in enumerate(self.ids)}
        self.all=(1<<(1<<n))-1
        self.bits={p:mask_from_pred(n,lambda w,i=i:(w>>i)&1) for p,i in self.pos.items()}
        fam=oracle_family(self.c)
        self.known=sum(1<<sum(y<<i for i,y in enumerate(t)) for t in fam)
        self.external=[row['predictions'] for row in self.d['outside_patterns']]
        self.external_mask=0
        for t in self.external:self.external_mask|=self.cube(tuple(sorted((p,y) for p,y in t.items() if y is not None)))
        self.residual=self.all&~(self.known|self.external_mask)
        self.predicates=[]
        for prop in self.props:
            k=prop['kind']
            if k=='point_is':
                p=self.pos[prop['point']];v=prop['value'];pred=lambda w:((w>>p)&1)==v
            elif k=='implies':
                a=self.pos[prop['antecedent']];b=self.pos[prop['consequent']];pred=lambda w:not(w&(1<<a)) or bool(w&(1<<b))
            else:
                pm=sum(1<<self.pos[p] for p in prop['points'])
                if k=='parity_is':v=prop['value'];pred=lambda w:(w&pm).bit_count()%2==v
                else:lo,hi=prop['lower'],prop['upper'];pred=lambda w:lo<=(w&pm).bit_count()<=hi
            self.predicates.append(mask_from_pred(n,pred))

    def cube(self,h):
        m=self.all
        for p,y in h:m&=self.bits[p] if y else self.all^self.bits[p]
        return m

    def compatible(self,h,cap):
        # Enumerate the possible discrepancy subsets, independently of E-047's layers.
        union=0
        for k in range(min(len(h),cap)+1):
            for ix in combinations(range(len(h)),k):
                flips=set(ix);union|=self.cube(tuple((p,y^int(i in flips)) for i,(p,y) in enumerate(h)))
        return union

    def history(self,dt):
        return History(self,tuple(sorted((x['point'],x['observed']) for x in dt['observations'])))


class History:
    def __init__(self,o,dt):
        self.o=o;self.d=o.d
        self.dmask=o.compatible(dt,self.d['discovery']['max_errors'])
        self.external=[t for t in o.external if sum(t[p] is not None and t[p]!=y for p,y in dt)<=self.d['discovery']['max_errors']]
        self.costs=self.d['validation']['costs'];self.budget=self.d['validation']['budget']
        self.state=lru_cache(None)(self._state);self.best=lru_cache(None)(self._best)
        self.choose=lru_cache(None)(self._choose);self.baseline_worst=lru_cache(None)(self._baseline_worst)

    def _state(self,h):
        o=self.o
        u=self.dmask&o.compatible(h,self.d['validation']['max_errors'])
        known=(u&o.known).bit_count();residual=(u&o.residual).bit_count()
        outside=(u&~o.known).bit_count()
        patterns=sum(sum(t[p] is not None and t[p]!=y for p,y in h)<=self.d['validation']['max_errors'] for t in self.external)
        unresolved=len(o.predicates) if not u else sum(bool(u&m) and bool(u&~m) for m in o.predicates)
        return u,(unresolved,outside,residual,patterns,known)

    def options(self,h):
        _,s=self.state(h)
        if not(s[3] or s[4]):return []
        seen={p for p,_ in h};balance=self.budget-sum(self.costs[p] for p in seen)
        return [p for p in sorted(self.costs) if p not in seen and self.costs[p]<=balance]

    def child(self,h,p,y):return tuple(sorted(h+((p,y),)))
    def score(self,h,active):return self.state(h)[1] if active else self.state(h)[1][1:]
    def future(self,h,p,active):return max(self.best(self.child(h,p,y),active) for y in (0,1))
    def _best(self,h,active):
        options=self.options(h)
        return min(self.future(h,p,active) for p in options) if options else self.score(h,active)
    def _choose(self,h,active):
        options=self.options(h)
        return min(options,key=lambda p:(self.future(h,p,active),
                    max(self.score(self.child(h,p,y),active) for y in (0,1)),self.costs[p],p)) if options else None
    def _baseline_worst(self,h):
        p=self.choose(h,False)
        return self.state(h)[1][0] if p is None else max(self.baseline_worst(self.child(h,p,y)) for y in (0,1))

    def check_plan(self,h,replay,active):
        u,s=self.state(h);expected=self.choose(h,active);next_observation=replay['next_observation']
        assert (next_observation['point'] if next_observation else None)==expected
        assert replay['minimax_worst_terminal_score']==list(self.best(h,active))
        assert replay['compatible_table_count']==u.bit_count()
        assert [replay[k] for k in ('outside_family_compatible_count','residual_compatible_count','outside_survivor_count','internal_compatible_count')]==list(s[1:])
        assert replay['spent']==sum(self.costs[p] for p,y in h)
        assert replay['balance']==self.budget-replay['spent']
        accept=expected is None and bool(s[4]) and not(s[1] or s[2] or s[3])
        assert replay['decision']==('await_observation' if expected is not None else 'conditional_membership_supported' if accept else 'abstain')
        assert replay['conditional_membership_accepted_by_rule']==accept
        if active:
            assert replay['current_unresolved_properties']==s[0]
            assert replay['minimax_guaranteed_certified_count_under_model']==len(self.o.props)-self.best(h,True)[0]
            assert [r['point'] for r in replay['candidate_observations']]==self.options(h)
            for row in replay['candidate_observations']:
                p=row['point'];assert row['cost']==self.costs[p]
                for y,branch in enumerate(row['branches']):
                    child=self.child(h,p,y)
                    assert branch=={'observed':y,'immediate_score':list(self.score(child,True)),'optimal_terminal_score':list(self.best(child,True))}
                assert row['worst_terminal_score']==list(self.future(h,p,True))
        return expected

    def check_properties(self,h,replay,result,active,case,extra_pins=()):
        o=self.o;u,_=self.state(h);terminal=replay['next_observation'] is None
        groups={'internal':u&o.known,'declared_external':u&o.external_mask&~o.known,'residual':u&o.residual}
        assert result['compatible_class_counts']=={k:v.bit_count() for k,v in groups.items()}
        assert result['membership_decision_unchanged']==replay['decision']
        assert result['conditional_membership_accepted_by_rule']==replay['conditional_membership_accepted_by_rule']
        assert result['next_observation']==replay['next_observation']
        assert result['property_count']==len(o.props)
        def witness(m):
            if not m:return None
            w=(m&-m).bit_length()-1
            return {'classification':next(k for k,g in groups.items() if g&(1<<w)),
                    'table':{p:(w>>i)&1 for i,p in enumerate(o.ids)}}
        vals=[]
        for prop,pred,row in zip(o.props,o.predicates,result['properties']):
            a,b=u&pred,u&~pred
            val=1 if a and not b else 0 if b and not a else None
            counts={k:{'true':(a&g).bit_count(),'false':(b&g).bit_count()} for k,g in groups.items()}
            assert row['property']==prop and row['class_counts']==counts and row['invariant_value']==val
            assert row['true_table_count']==a.bit_count() and row['false_table_count']==b.bit_count()
            assert row['true_witness']==witness(a) and row['false_witness']==witness(b)
            expected='await_validation' if not terminal else 'conditional_property_supported' if val==1 else 'conditional_property_refuted' if val==0 else 'abstain'
            assert row['decision']==expected
            if terminal and val is not None:
                keys=['contract_sha256','joint_design_sha256','discovery_transcript_sha256','proposal_sha256',
                      'validation_policy_sha256','validation_binding_sha256','validation_transcript_sha256','property_policy_sha256']
                if active:keys.append('planner_policy_sha256');assert result[keys[-1]]==_digest(case['planner_policy'])
                for field,object_key in extra_pins:
                    keys.append(field);assert result[field]==_digest(case[object_key])
                data={k:row[k] for k in ('property','invariant_value','true_table_count','false_table_count','class_counts','true_witness','false_witness')}
                assert row['certificate_sha256']==_digest({'schema':1,'kind':'conditional_partial_property_certificate',
                                                          **{k:result[k] for k in keys},**data})
            else:assert row['certificate_sha256'] is None
            vals.append(val)
        assert result['terminal_certified_property_count']==(sum(x is not None for x in vals) if terminal else 0)
        assert not any(result[k] for k in ('membership_guard_changed','operational_policy_changed','scientific_acceptance',
                                          'observations_acquired','reserved_outcomes_used','new_hypothesis_promoted','property_promoted_to_fact'))
        return vals

    def clear(self):
        self.state.cache_clear();self.best.cache_clear();self.choose.cache_clear();self.baseline_worst.cache_clear()


def simulate(case,ans,oracle,df,v_error_point,scenario):
    c,d,vp,pp,ap=[case[k] for k in ('contract','design','validation_policy','property_policy','planner_policy')]
    dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
    while True:
        dr=run(discovery,c,d,dt)
        if not dr['next_observation']:break
        p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':ans[p]^int(len(dt['observations'])<df)})
    prop=dr['proposal'];history=oracle.history(dt)
    # Compare exact worst-case property coverage of both deterministic policies.
    active_bound=len(oracle.props)-history.best((),True)[0]
    baseline_bound=len(oracle.props)-history.baseline_worst(())
    assert active_bound>=baseline_bound
    rows={};prefix_checks=0;plan_checks=0
    for method in ('baseline','property'):
        active=method=='property'
        prepared=run(prepare,c,d,dt,prop,vp,pp,ap) if active else run(base_prepare,c,d,dt,prop,vp)
        vt={'schema':1,'design_sha256':prepared['binding_sha256'],'observations':[]}
        while True:
            h=tuple(sorted((x['point'],x['observed']) for x in vt['observations']))
            if active:
                output=run(plan,c,d,dt,prop,vp,pp,ap,vt);vr=output['planning'];r=output['property_assessment']
            else:
                vr=run(plan_validation,c,d,dt,prop,vp,vt)
                r=run(assess,c,d,dt,prop,vp,vt,pp) if vr['next_observation'] is None else None
            p=history.check_plan(h,vr,active);plan_checks+=1
            if r is not None:
                vals=history.check_properties(h,vr,r,active,case)
                if p is not None:prefix_checks+=len(vals)
            if p is None:break
            vt['observations'].append({'point':p,'observed':ans[p]^int(p==v_error_point)})
        de=sum(ans[o['point']]!=o['observed'] for o in dt['observations'])
        ve=sum(ans[o['point']]!=o['observed'] for o in vt['observations'])
        over=de>d['discovery']['max_errors'] or ve>d['validation']['max_errors']
        assert scenario!='within_bounds' or not over
        assert sum(x is not None for x in vals)>=(active_bound if active else baseline_bound)
        rows[method]={'validation':vt['observations'],'cost':vr['spent'],'v_errors':ve,'over_bound':over,
                      'membership':vr['decision'],'properties':vals}
    history.clear()
    return {'case':case['id'],'size':case['size'],'scenario':scenario,'d_errors':de,'v_error_point':v_error_point,
            'discovery':dt['observations'],'baseline_worst_certified':baseline_bound,'property_worst_certified':active_bound,
            'methods':rows,'prefix_property_checks':prefix_checks,'plan_checks':plan_checks}


def summarize(rows):
    result={'pairs':len(rows),'queries_per_method':sum(len(x['truth']) for x in rows),
            'worst_case_strict_improvement':sum(x['property_worst_certified']>x['baseline_worst_certified'] for x in rows),
            'worst_case_baseline_total':sum(x['baseline_worst_certified'] for x in rows),
            'worst_case_property_total':sum(x['property_worst_certified'] for x in rows)}
    for method in ('baseline','property'):
        decisions=[(q,t) for x in rows for q,t in zip(x['methods'][method]['properties'],x['truth']) if q is not None]
        result[method]={'certified':len(decisions),'wrong':sum(q!=t for q,t in decisions),
                        'abstained':result['queries_per_method']-len(decisions),
                        'cost':sum(x['methods'][method]['cost'] for x in rows),
                        'observations':sum(len(x['methods'][method]['validation']) for x in rows),
                        'membership_supported':sum(x['methods'][method]['membership']=='conditional_membership_supported' for x in rows),
                        'membership_wrong':sum(x['methods'][method]['membership']=='conditional_membership_supported' and x['reference_class']!='representable' for x in rows),
                        'membership_abstentions_with_partial':sum(x['methods'][method]['membership']=='abstain' and any(q is not None for q in x['methods'][method]['properties']) for x in rows)}
    delta=[sum(q is not None for q in x['methods']['property']['properties'])-sum(q is not None for q in x['methods']['baseline']['properties']) for x in rows]
    result['realized_improved']=sum(x>0 for x in delta);result['realized_tied']=sum(x==0 for x in delta);result['realized_worse']=sum(x<0 for x in delta)
    result['different_sequences']=sum([o['point'] for o in x['methods']['baseline']['validation']]!=[o['point'] for o in x['methods']['property']['validation']] for x in rows)
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    for case in cases:
        oracle=Oracle(case);d=case['design'];ans=outcomes[case['id']]
        assert set(ans)==set(d['discovery']['costs'])|set(d['validation']['costs'])
        # Same potential response at every point, including a fixed V error
        # location whether or not either policy elects to measure it.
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
            'prefix_property_checks':sum(x['prefix_property_checks'] for x in rows),'plan_checks':sum(x['plan_checks'] for x in rows),
            'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-052','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_property_minimax_only','scientific_acceptance':False,'reserved_outcomes_used_by_module':False,
            'new_hypothesis_promoted':False,'property_promoted_to_fact':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for key in ('within_bounds','stress_effective_violation','by_size'):
            print(split,key,json.dumps(report[split][key],sort_keys=True))
