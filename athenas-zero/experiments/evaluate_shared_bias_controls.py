"""E-055 independent subset enumeration and direct phase-factorized profile oracle."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.shared_bias_controls import prepare,assess
from athenas_zero.portuguese import _digest
from evaluate_partial_property_certification import load,run

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'shared_bias_controls_v1';OUT=ROOT/'experiments'/'results'/'shared_bias_controls_v1.json'
PHASES=('discovery','validation');MODES=('ordinary_fixed','discriminant_optimal');NULL='no_bias'


@lru_cache(None)
def independent_optimum(control_spec,profile_spec,lane_spec,budget):
    # Direct enumeration of subsets and lane-specific differing signatures.
    controls={i:(phase,source,cost) for i,phase,source,cost in control_spec}
    profiles=dict(profile_spec);caps={(phase,source):k for phase,source,k in lane_spec}
    pairs=[]
    for a,b in combinations(sorted(profiles),2):
        differences=set(profiles[a])^set(profiles[b])
        partitions=[{i for i in differences if controls[i][:2]==lane} for lane in caps]
        pairs.append((NULL in (a,b),partitions))
    best=None;chosen=None
    for count in range(len(controls)+1):
        for selected in combinations(sorted(controls),count):
            cost=sum(controls[i][2] for i in selected)
            if cost>budget:continue
            subset=set(selected);flags=[(nu,any(len(subset&diff)>2*cap for diff,cap in zip(parts,caps.values())))
                                        for nu,parts in pairs]
            key=(-sum(nu and flag for nu,flag in flags),-sum(flag for _,flag in flags),cost,selected)
            if best is None or key<best:best=key;chosen=selected
    return list(chosen)


def check_plan(case,mode,p):
    c,d,pol=case['contract'],case['design'],case['policies'][mode]
    controls={r['id']:r for r in d['controls']};profiles={r['id']:r for r in d['profiles']}
    sources={r['id']:r for r in d['sources']};caps={(phase,s):sources[s]['max_errors'][phase] for phase in PHASES for s in sorted(sources)}
    ids=sorted(controls);selected=p['selected_control_ids']
    want=sorted(x['id'] for x in controls.values() if x['role']=='ordinary') if mode=='ordinary_fixed' else independent_optimum(
        tuple((i,controls[i]['phase'],controls[i]['source'],controls[i]['cost']) for i in ids),
        tuple((i,tuple(r['control_flips'])) for i,r in sorted(profiles.items())),
        tuple((phase,s,k) for (phase,s),k in caps.items()),d['control_budget'])
    assert selected==want
    assert p['control_cost']==sum(controls[i]['cost'] for i in want)<=d['control_budget']
    assert p['binding_sha256']==_digest(p['binding'])
    assert p['binding']['design_sha256']==_digest(d) and p['binding']['policy_sha256']==_digest(pol)
    def predict(name,i):return controls[i]['expected']^int(i in profiles[name]['control_flips'])
    def overlap(a,b,sel):
        for lane,cap in caps.items():
            xs=[i for i in sel if (controls[i]['phase'],controls[i]['source'])==lane]
            # Explicit enumeration of a common response instead of distance threshold.
            feasible=any(sum(y!=predict(a,i) for i,y in zip(xs,ys))<=cap and
                         sum(y!=predict(b,i) for i,y in zip(xs,ys))<=cap for ys in product((0,1),repeat=len(xs)))
            if not feasible:return False
        return True
    null_sep=[];sep_count=0
    expected_pairs=list(combinations(sorted(profiles),2))
    for (a,b),row in zip(expected_pairs,p['pair_diagnostics']):
        assert (row['left'],row['right'])==(a,b)
        separated=not overlap(a,b,selected)
        assert row['separated_under_caps']==separated
        distance=[{'phase':phase,'source':s,'distance':sum(predict(a,i)!=predict(b,i) for i in selected
                  if (controls[i]['phase'],controls[i]['source'])==(phase,s)),'cap':cap}
                  for (phase,s),cap in caps.items()]
        assert row['lane_distances']==distance
        assert row['same_selected_control_signature']==all(z['distance']==0 for z in distance)
        witness=row['overlap_response_witness']
        if separated:
            assert witness is None;sep_count+=1
            if NULL in (a,b):null_sep.append(b if a==NULL else a)
        else:
            assert set(witness['control_responses'])==set(selected)
            assert witness['common_point_responses_all_zero']
            assert witness['left_observable_truth_one_ids']==profiles[a]['point_flips']
            assert witness['right_observable_truth_one_ids']==profiles[b]['point_flips']
            for name in (a,b):
                for lane,cap in caps.items():
                    assert sum(y!=predict(name,i) for i,y in witness['control_responses'].items()
                               if (controls[i]['phase'],controls[i]['source'])==lane)<=cap
    assert len(p['pair_diagnostics'])==len(expected_pairs)
    assert p['null_separated_profiles']==sorted(null_sep)
    assert p['null_separated_count']==len(null_sep) and p['separated_profile_pair_count']==sep_count
    assert p['null_not_separable_even_with_all_controls']==sorted(i for i in profiles if i!=NULL and overlap(NULL,i,ids))
    schedule=[]
    for phase in PHASES:
        for pt in sorted(x['id'] for x in c['points'] if x['role']==phase):
            for s in sorted(sources):
                schedule.append({'id':f'm{len(schedule):03d}','source':s,'phase':phase,'kind':'point','target':pt,'cost':sources[s]['point_cost']})
        for i in selected:
            r=controls[i]
            if r['phase']==phase:schedule.append({'id':f'm{len(schedule):03d}','source':r['source'],'phase':phase,'kind':'control','target':i,'cost':r['cost']})
    assert p['binding']['schedule']==schedule
    return len(expected_pairs)


def truth_oracle(case,plan,transcript,result):
    c,d=case['contract'],case['design'];ctrl={r['id']:r for r in d['controls']}
    roles={p['id']:p['role'] for p in c['points'] if p['role']!='reserved'}
    ids=sorted(roles);pos={p:i for i,p in enumerate(ids)};reserved=len(c['points'])-len(ids)
    caps={(phase,s['id']):s['max_errors'][phase] for phase in PHASES for s in sorted(d['sources'],key=lambda x:x['id'])}
    rows=[{**r,'observed':o['observed']} for r,o in zip(plan['binding']['schedule'],transcript['observations'])]
    grouped={lane:[r for r in rows if (r['phase'],r['source'])==lane] for lane in caps}
    expected=[];possible={p:set() for p in ids}
    for profile in sorted(d['profiles'],key=lambda p:p['id']):
        point_flips=set(profile['point_flips']);control_flips=set(profile['control_flips'])
        details=[];control_errors={}
        for lane,cap in caps.items():
            z=sum(r['observed']!=(ctrl[r['target']]['expected']^int(r['target'] in control_flips))
                  for r in grouped[lane] if r['kind']=='control');control_errors[lane]=z
            details.append({'phase':lane[0],'source':lane[1],'cap':cap,'control_discrepancies':z,
                            'remaining_point_cap':cap-z if z<=cap else None})
        feasible={}
        for phase in PHASES:
            pts=[p for p in ids if roles[p]==phase];accepted=[]
            for ys in product((0,1),repeat=len(pts)):
                table=dict(zip(pts,ys))
                if all(control_errors[lane]+sum(r['observed']!=(table[r['target']]^int(r['target'] in point_flips))
                        for r in grouped[lane] if r['kind']=='point')<=cap
                        for lane,cap in caps.items() if lane[0]==phase):
                    word=sum((table[p]^int(p in point_flips))<<pos[p] for p in pts)
                    accepted.append((word,table))
            feasible[phase]=accepted
        num=len(feasible['discovery'])*len(feasible['validation']);witness=None
        if num:
            witness={}
            for phase in PHASES:
                witness.update(min(feasible[phase],key=lambda x:x[0])[1])
                for _,table in feasible[phase]:
                    for p,y in table.items():possible[p].add(y)
        expected.append({'id':profile['id'],'compatible':bool(num),'compatible_observable_assignment_count':num,
                         'compatible_full_table_count':num*(1<<reserved),'observable_truth_witness':witness,'lanes':details})
    assert result['profiles']==expected
    survivors=[r['id'] for r in expected if r['compatible']];null_ok=NULL in survivors
    complete=len(rows)==len(plan['binding']['schedule'])
    bias_required=bool(survivors) and not null_ok
    status=('await_measurements' if not complete else 'no_declared_profile_compatible' if not survivors else
            'declared_shared_bias_required_conditionally' if bias_required else 'only_no_bias_compatible_conditionally'
            if survivors==[NULL] else 'bias_and_no_bias_both_compatible')
    assert result['status']==status and result['complete']==complete and result['plan']==plan
    assert result['compatible_profile_ids']==survivors and result['null_compatible']==null_ok
    assert result['conditional_bias_required']==(complete and bias_required)
    assert result['provisional_null_excluded']==(not null_ok)
    assert result['conditional_unique_profile']==(survivors[0] if complete and len(survivors)==1 else None)
    assert result['conditional_observable_consensus']=={p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()}
    assert result['spent']==sum(r['cost'] for r in rows) and result['observation_count']==len(rows)
    assert result['next_observation']==(None if complete else plan['binding']['schedule'][len(rows)])
    pins={'contract_sha256':_digest(c),'design_sha256':_digest(d),'policy_sha256':plan['binding']['policy_sha256'],
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(transcript)}
    assert all(result[k]==v for k,v in pins.items())
    assert result['conditional_bias_requirement_sha256']==(_digest({'schema':1,'kind':'declared_shared_bias_requirement',**pins,
                                                                   'compatible_profiles':expected}) if complete and bias_required else None)
    assert not any(result[k] for k in ('source_fault_attributed','source_independence_verified','control_truth_verified','bias_model_complete_verified',
                  'stable_target_verified','error_bounds_verified','policy_chronology_verified','reserved_outcomes_used','observations_acquired',
                  'prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted'))


def simulate(case,scenario,answers,plans,check_prefix):
    c,d=case['contract'],case['design'];rows={};checks=0
    for mode,plan in plans.items():
        pol=case['policies'][mode];schedule=plan['binding']['schedule']
        obs=[{'measurement_id':r['id'],'observed':answers[f"p:{r['source']}:{r['target']}" if r['kind']=='point' else f"c:{r['target']}"]} for r in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if check_prefix:
            for k in (0,sum(r['phase']=='discovery' for r in schedule)):
                pref={**t,'observations':obs[:k]};r=run(assess,c,d,pol,pref);truth_oracle(case,plan,pref,r);checks+=1
        r=run(assess,c,d,pol,t);truth_oracle(case,plan,t,r)
        rows[mode]={'survivors':r['compatible_profile_ids'],'status':r['status'],'required':r['conditional_bias_required'],
                    'unique':r['conditional_unique_profile'],'cost':r['spent'],'observations':r['observation_count'],
                    'consensus':r['conditional_observable_consensus'],'certificate':r['conditional_bias_requirement_sha256']}
    return {'case':case['id'],'size':case['size'],'scenario':scenario,'methods':rows,'prefix_checks':checks}


def summarize(rows):
    info={'histories':len(rows),'methods':{}}
    for mode in MODES:
        ms=[r['methods'][mode] for r in rows]
        info['methods'][mode]={'required':sum(r['required'] for r in ms),'null_excluded':sum(NULL not in r['survivors'] for r in ms),
                               'no_profile':sum(not r['survivors'] for r in ms),'unique_non_null':sum(r['unique'] not in (None,NULL) for r in ms),
                               'correct_unique':sum(m['unique'] is not None and m['unique']==r['actual_profile'] for r,m in zip(rows,ms)),
                               'cost':sum(r['cost'] for r in ms),'observations':sum(r['observations'] for r in ms)}
    return info


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[];designs={};pair_checks=0
    for case in cases:
        plans={m:run(prepare,case['contract'],case['design'],case['policies'][m]) for m in MODES}
        for mode,p in plans.items():pair_checks+=check_plan(case,mode,p)
        designs[case['id']]={m:{k:p[k] for k in ('selected_control_ids','control_cost','null_separated_profiles','null_not_separable_even_with_all_controls',
                                               'null_separated_count','separated_profile_pair_count')} for m,p in plans.items()}
        for scenario,answers in sorted(outcomes[case['id']].items()):
            rows.append(simulate(case,scenario,answers,plans,case['id'].endswith('w00') and scenario in ('bias_a_clean','bias_unanchored_clean')))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for r in rows:
        ref=refs[r['case']]['scenarios'][r['scenario']];truth=refs[r['case']]['observable_truth'];r['actual_profile']=ref['actual_profile'];r['within_model']=ref['within_assumed_model']
        for mode,m in r['methods'].items():
            if r['within_model']:
                assert r['actual_profile'] in m['survivors']
                assert m['unique'] is None or m['unique']==r['actual_profile']
                assert all(y is None or y==truth[p] for p,y in m['consensus'].items())
                if r['actual_profile']==NULL:assert not m['required']
                if r['actual_profile'] in designs[r['case']][mode]['null_separated_profiles']:assert m['required']
                if r['actual_profile']=='bias_unanchored':assert not m['required']
    valid=[r for r in rows if r['within_model']]
    bias=[r for r in valid if r['actual_profile']!=NULL];null=[r for r in valid if r['actual_profile']==NULL]
    return {'worlds':len(cases),'designs':designs,'design_pair_checks':pair_checks,'terminal_checks':len(rows)*2,
            'prefix_checks':sum(r['prefix_checks'] for r in rows),'valid_bias':summarize(bias),'valid_null':summarize(null),
            'outside_model':summarize([r for r in rows if r['scenario']=='outside_model']),
            'invalid_reference':summarize([r for r in rows if r['scenario']=='invalid_reference']),
            'by_profile':{p:summarize([r for r in bias if r['actual_profile']==p]) for p in sorted({r['actual_profile'] for r in bias})},
            'design_summary':{mode:{'null_separated_total':sum(p[mode]['null_separated_count'] for p in designs.values()),
                                     'all_separated_pairs_total':sum(p[mode]['separated_profile_pair_count'] for p in designs.values()),
                                     'control_cost_total':sum(p[mode]['control_cost'] for p in designs.values())} for mode in MODES},
            'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-055','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'declared_shared_bias_discrimination_only','scientific_acceptance':False,'source_independence_verified':False,
            'reserved_outcomes_used':False,'new_hypothesis_promoted':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for k in ('design_summary','valid_bias','valid_null','outside_model','invalid_reference','by_profile'):
            print(split,k,json.dumps(report[split][k],sort_keys=True))
