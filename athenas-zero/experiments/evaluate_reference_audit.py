"""E-056 independent explicit phase-table oracle and paired evaluation."""
from itertools import product
from pathlib import Path
import json

from athenas_zero.portuguese import _digest
from athenas_zero.reference_audit import prepare, assess, MODES
from athenas_zero.shared_bias_controls import assess as assess_e055
from evaluate_partial_property_certification import load, run

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'/'reference_audit_v1'
OUT = ROOT/'experiments'/'results'/'reference_audit_v1.json'
PHASES = ('discovery','validation')
GUARDS = ('control_truth_verified','independence_verified','error_bounds_verified','model_complete_verified',
          'source_fault_attributed','stable_target_verified','policy_chronology_verified','reserved_outcomes_used',
          'observations_acquired','prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted')


def category(b, r):
    return {(False,False):'neither',(True,False):'bias_only',(False,True):'reference_only',(True,True):'both'}[
        (b!='no_bias',r!='valid_reference')]


def check_plan(case, mode, plan):
    c, d = case['contract'], case['design']; base = d['base_design']; pol = case['policies'][mode]
    assert plan['binding_sha256'] == _digest(plan['binding'])
    assert plan['binding']['design_sha256'] == _digest(d) and plan['binding']['policy_sha256'] == _digest(pol)
    assert plan['binding']['contract_sha256'] == _digest(c)
    selected = sorted(a['target'] for a in d['checks'] if a['role']=='shared')
    ctrl = {a['id']:a for a in base['controls']}
    expected = []
    for phase in PHASES:
        for pt in sorted(p['id'] for p in c['points'] if p['role']==phase):
            for s in sorted(base['sources'],key=lambda z:z['id']):
                expected.append((phase,s['id'],'point',pt,s['point_cost']))
        for t in selected:
            r = ctrl[t]
            if r['phase']==phase: expected.append((phase,r['source'],'control',t,r['cost']))
        for a in sorted(d['checks'],key=lambda z:z['id']):
            if a['role']==mode and ctrl[a['target']]['phase']==phase:
                expected.append((phase,a['mechanism'],'verification',a['id'],a['cost']))
    schedule = [{'id':f'm{i:03d}','phase':p,'source':s,'kind':k,'target':t,'cost':cost}
                for i,(p,s,k,t,cost) in enumerate(expected)]
    assert plan['binding']['schedule']==schedule
    assert plan['total_cost']==sum(r['cost'] for r in schedule)
    assert plan['verification_cost']==sum(r['cost'] for r in schedule if r['kind']=='verification')
    assert plan['assumed_reference_profile_ids']==(['valid_reference'] if mode=='trusted' else sorted(r['id'] for r in d['reference_profiles']))


def oracle(case, plan, t, result):
    """Independent direct enumeration. Factor by phase, not bitset/layer recurrence."""
    c,d = case['contract'],case['design']; bd=d['base_design']
    ctrl={x['id']:x for x in bd['controls']}; checks={a['id']:a for a in d['checks']}
    pts={p['id']:p['role'] for p in c['points'] if p['role']!='reserved'}
    pos={p:i for i,p in enumerate(sorted(pts))}
    reserved=len(c['points'])-len(pts)
    caps={(phase,s['id']):s['max_errors'][phase] for phase in PHASES for s in bd['sources']+d['mechanisms']}
    events=[(event,o['observed']) for event,o in zip(plan['binding']['schedule'],t['observations'])]
    events_by_phase={phase:[(e,y) for e,y in events if e['phase']==phase] for phase in PHASES}
    expected=[]; possible={p:set() for p in pts}
    for b in sorted(bd['profiles'],key=lambda x:x['id']):
        for r in sorted(d['reference_profiles'],key=lambda x:x['id']):
            if plan['mode']=='trusted' and r['id']!='valid_reference':continue
            phase_results={}
            for phase in PHASES:
                ids=sorted(p for p,p_phase in pts.items() if p_phase==phase)
                static_errors={s:0 for p,s in caps if p==phase}
                point_events=[]
                for e,y in events_by_phase[phase]:
                    target=e['target']; kind=e['kind']; source=e['source']
                    if kind=='point':
                        point_events.append((source,target,y));continue
                    if kind=='control':
                        pred=ctrl[target]['expected'] ^ (target in r['control_flips']) ^ (target in b['control_flips'])
                    else:
                        a=checks[target];target=a['target']
                        pred=ctrl[target]['expected'] ^ (target in r['control_flips']) ^ (b['id'] in a['bias_profiles'])
                    static_errors[source]+=pred!=y
                accepted=[]
                if all(k<=caps[phase,s] for s,k in static_errors.items()):
                    for values in product((0,1),repeat=len(ids)):
                        table=dict(zip(ids,values));errors=dict(static_errors)
                        for s,target,y in point_events:
                            errors[s]+=y!=(table[target] ^ (target in b['point_flips']))
                        if all(k<=caps[phase,s] for s,k in errors.items()):
                            # Canonical witness minimizes effective observed table word.
                            word=sum((table[p] ^ (p in b['point_flips'])) << pos[p] for p in ids)
                            accepted.append((word,table,not any(errors.values())))
                phase_results[phase]=accepted
            num=len(phase_results['discovery'])*len(phase_results['validation'])
            witness=None
            if num:
                witness={}
                for phase, accepted in phase_results.items():
                    witness.update(min(accepted,key=lambda z:z[0])[1])
                    for _,table,_ in accepted:
                        for p,y in table.items():possible[p].add(y)
            zero=all(any(row[2] for row in phase_results[phase]) for phase in PHASES)
            expected.append({'bias_id':b['id'],'reference_id':r['id'],'category':category(b['id'],r['id']),
                             'compatible':bool(num),'zero_local_errors_possible':zero,
                             'compatible_observable_assignment_count':num,'compatible_full_table_count':num*(1<<reserved),
                             'observable_truth_witness':witness})
    assert result['pairs']==expected
    survivors=[r for r in expected if r['compatible']]
    cats=sorted({r['category'] for r in survivors});complete=len(events)==len(plan['binding']['schedule'])
    active=complete and bool(survivors)
    conclusion={'conditional_unique_category':cats[0] if active and len(cats)==1 else None,
                'conditional_bias_required':active and all(r['bias_id']!='no_bias' for r in survivors),
                'conditional_reference_corruption_required':active and all(r['reference_id']!='valid_reference' for r in survivors),
                'conditional_local_measurement_error_required':active and not any(r['zero_local_errors_possible'] for r in survivors),
                'conditional_unique_pair':[survivors[0]['bias_id'],survivors[0]['reference_id']] if active and len(survivors)==1 else None}
    assert all(result[k]==v for k,v in conclusion.items())
    assert result['compatible_categories']==cats and result['complete']==complete
    assert result['conditional_observable_consensus']=={p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()}
    assert result['spent']==sum(e['cost'] for e,_ in events) and result['observation_count']==len(events)
    assert result['next_observation']==(None if complete else plan['binding']['schedule'][len(events)])
    status='await_measurements' if not complete else 'no_declared_pair_compatible' if not survivors else 'category_identified_conditionally' if len(cats)==1 else 'cause_ambiguous'
    assert result['status']==status
    pins={'contract_sha256':_digest(c),'design_sha256':_digest(d),'policy_sha256':plan['binding']['policy_sha256'],
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(t)}
    assert result['conditional_audit_sha256']==(_digest({'schema':1,'kind':'reference_audit_terminal',
                                                         **pins,'pairs':expected,'conclusion':conclusion}) if complete else None)
    assert not any(result[k] for k in GUARDS)
    return len(expected)


def simulate(case, plans, values, scenario, prefix):
    c,d=case['contract'],case['design']; methods={}; checks=prefix_checks=0
    for mode,plan in plans.items():
        pol=case['policies'][mode]; schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if prefix:
            for k in (0,sum(e['phase']=='discovery' for e in schedule)):
                pref={**t,'observations':obs[:k]};res=run(assess,c,d,pol,pref);checks+=oracle(case,plan,pref,res);prefix_checks+=1
        res=run(assess,c,d,pol,t);checks+=oracle(case,plan,t,res)
        survivors=[[r['bias_id'],r['reference_id']] for r in res['pairs'] if r['compatible']]
        if mode=='trusted':
            # Reuse E-055 only for the baseline equivalence check, never the oracle.
            bt={'schema':1,'binding_sha256':plan['binding']['base_binding_sha256'],'observations':obs}
            prev=run(assess_e055,c,d['base_design'],d['base_policy'],bt)
            assert prev['compatible_profile_ids']==[p[0] for p in survivors]
            assert prev['conditional_bias_required']==res['conditional_bias_required']
            assert prev['conditional_observable_consensus']==res['conditional_observable_consensus']
        methods[mode]={'pairs':survivors,'categories':res['compatible_categories'],
            **{k:res[k] for k in ('conditional_unique_category','conditional_bias_required','conditional_reference_corruption_required',
                                 'conditional_local_measurement_error_required','conditional_unique_pair')},
            'consensus':res['conditional_observable_consensus'],'cost':res['spent'],'observations':res['observation_count']}
    assert methods['trusted']['cost']==methods['joint']['cost']
    assert methods['shared']['cost']==methods['diverse']['cost']
    return {'case':case['id'],'scenario':scenario,'methods':methods,'pair_checks':checks,'prefix_checks':prefix_checks}


def summarize(rows):
    result={'histories':len(rows),'methods':{}}
    for mode in MODES:
        ms=[r['methods'][mode] for r in rows]
        result['methods'][mode]={
            'correct_unique_category':sum(m['conditional_unique_category']==r['category'] for r,m in zip(rows,ms)),
            'wrong_unique_category':sum(m['conditional_unique_category'] not in (None,r['category']) for r,m in zip(rows,ms)),
            'ambiguous':sum(len(m['categories'])>1 for m in ms),'no_pair':sum(not m['categories'] for m in ms),
            'correct_unique_pair':sum(m['conditional_unique_pair']==r['actual_pair'] for r,m in zip(rows,ms)),
            'bias_required':sum(m['conditional_bias_required'] for m in ms),
            'false_bias_required':sum(m['conditional_bias_required'] and r['actual_pair'][0]=='no_bias' for r,m in zip(rows,ms)),
            'reference_required':sum(m['conditional_reference_corruption_required'] for m in ms),
            'false_reference_required':sum(m['conditional_reference_corruption_required'] and r['actual_pair'][1]=='valid_reference' for r,m in zip(rows,ms)),
            'local_error_required':sum(m['conditional_local_measurement_error_required'] for m in ms),
            'cost':sum(m['cost'] for m in ms),'observations':sum(m['observations'] for m in ms)}
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    schedules={}
    for case in cases:
        plans={m:run(prepare,case['contract'],case['design'],case['policies'][m]) for m in MODES}
        for mode,plan in plans.items():check_plan(case,mode,plan)
        schedules[case['id']]={m:p['binding']['schedule'] for m,p in plans.items()}
        for scenario,values in sorted(outcomes[case['id']].items()):
            prefix=case['id'].endswith('w00') and scenario in ('hidden_dependency','no_bias__bad_a__clean')
            rows.append(simulate(case,plans,values,scenario,prefix))
        print(split,case['id'],flush=True)
    # Unseal evaluator ground truth only after the policy runs and independent oracle checks.
    refs=load(DATA/f'references_{split}.json')
    for row in rows:
        ref=refs[row['case']]; lab=ref['scenarios'][row['scenario']]
        row['actual_pair']=[lab['bias_id'],lab['reference_id']];row['category']=category(*row['actual_pair'])
        row['within_model']=lab['within_model']
        for mode,m in row['methods'].items():
            covered=lab['within_model'] and (mode!='trusted' or lab['reference_id']=='valid_reference')
            if covered:
                assert row['actual_pair'] in m['pairs']
                assert m['conditional_unique_category'] in (None,row['category'])
                assert m['conditional_unique_pair'] in (None,row['actual_pair'])
                assert not m['conditional_bias_required'] or lab['bias_id']!='no_bias'
                assert not m['conditional_reference_corruption_required'] or lab['reference_id']!='valid_reference'
                if m['conditional_local_measurement_error_required']:
                    assert set(lab['local_error_events']) & {f"{e['kind']}:{e['source']}:{e['target']}" for e in schedules[row['case']][mode]}
                assert all(v is None or v==ref['observable_truth'][p] for p,v in m['consensus'].items())
    valid=[r for r in rows if r['within_model']]
    return {'worlds':len(cases),'terminal_checks':len(rows)*len(MODES),'prefix_checks':sum(r['prefix_checks'] for r in rows),
            'pair_checks':sum(r['pair_checks'] for r in rows),'trusted_e055_equivalence_checks':len(rows),
            'valid':summarize(valid),'categories':{cat:summarize([r for r in valid if r['category']==cat]) for cat in
                                                 ('neither','bias_only','reference_only','both')},
            'stress':{s:summarize([r for r in rows if r['scenario']==s]) for s in ('hidden_dependency','point_overflow')},
            'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-056','scope':'conditional_reference_audit_only','calibration':evaluate('calibration'),
            'test':evaluate('test'),'control_truth_verified':False,'independence_verified':False,
            'scientific_acceptance':False,'reserved_outcomes_used':False,'new_hypothesis_promoted':False}
    # Keep replay rows in digest-bound size strata instead of a monolithic report.
    for split in ('calibration','test'):
        rows=report[split].pop('rows')
        report[split]['row_artifacts']=[]
        for size in (2,3,4):
            subset=[r for r in rows if r['case'].startswith(f'n{size}_')]
            name=f'reference_audit_{split}_n{size}_v1.json'
            payload={'schema':1,'experiment':'E-056','split':split,'features':size,'rows':subset}
            (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
            report[split]['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(subset)})
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for k in ('valid','categories','stress'):
            print(split,k,json.dumps(report[split][k],sort_keys=True))
