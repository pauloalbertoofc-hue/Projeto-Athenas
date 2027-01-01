"""E-054 independent phase-factorized direct enumeration; truth opened after audit."""
from itertools import product
from pathlib import Path
import json
from athenas_zero.replication_audit import assess
from athenas_zero.portuguese import _digest
from evaluate_partial_property_certification import load,run

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'replication_audit_v1'
OUT=ROOT/'experiments'/'results'/'replication_audit_v1.json'
PHASES=('discovery','validation')
VIEWS=('primary_points_only','replicated_points','replicated_with_controls')
SCENARIOS=('clean','within_caps','primary_discovery_overflow','secondary_validation_overflow',
           'control_overflow','mixed_overflow','common_mode_point_bias','invalid_control_reference')


def independent_view(c,d,rows):
    roles={p['id']:p['role'] for p in c['points']}
    ids=sorted(p for p in roles if roles[p] in PHASES);positions={p:i for i,p in enumerate(ids)}
    reserved=sum(r=='reserved' for r in roles.values())
    caps={(phase,s['id']):s['max_errors'][phase] for s in d['sources'] for phase in PHASES}
    lanes=sorted(caps);rows_by={lane:[r for r in rows if (r['phase'],r['source'])==lane] for lane in lanes}
    active=[lane for lane in lanes if rows_by[lane]]
    controls={r['id']:r['expected'] for r in d['controls']}
    phase_rows={};witness={};witness_discrepancies={};total_min=excess_min=best_total=0
    def ref(lane):return {'phase':lane[0],'source':lane[1]}
    for phase in PHASES:
        points=[p for p in ids if roles[p]==phase];phase_lanes=[lane for lane in lanes if lane[0]==phase]
        enumerated=[]
        for bits in product((0,1),repeat=len(points)):
            table=dict(zip(points,bits))
            errs={lane:sum(int((table[r['target']] if r['kind']=='point' else controls[r['target']])!=r['observed'])
                           for r in rows_by[lane]) for lane in phase_lanes}
            total=sum(errs.values());excess=sum(max(0,v-caps[lane]) for lane,v in errs.items())
            word=sum(y<<positions[p] for p,y in table.items())
            failed={lane for lane,v in errs.items() if v>caps[lane]}
            enumerated.append((excess,total,word,table,errs,failed))
        phase_rows[phase]=enumerated
        best=min(enumerated,key=lambda r:r[:3]);excess_min+=best[0];best_total+=best[1];witness.update(best[3]);witness_discrepancies.update(best[4])
        total_min+=min(x[1] for x in enumerated)
    def compatible(subset):
        return {phase:[row for row in phase_rows[phase] if not row[5].intersection(subset)] for phase in PHASES}
    def count(subset):
        matched=compatible(subset)
        return len(matched['discovery'])*len(matched['validation'])
    n=count(set(lanes));core=[]
    if not n:
        core=list(active)
        for lane in tuple(core):
            rest=[x for x in core if x!=lane]
            if count(set(rest))==0:core=rest
    details=[]
    for lane in lanes:
        phase=lane[0];matched=compatible(set(lanes)-{lane})
        minimum=min(x[4][lane] for x in phase_rows[phase])
        conditional=min(x[4][lane] for x in matched[phase]) if all(matched[p] for p in PHASES) else None
        details.append({**ref(lane),'cap':caps[lane],'measurements':len(rows_by[lane]),
                        'control_discrepancies':sum(r['kind']=='control' and r['observed']!=controls[r['target']] for r in rows_by[lane]),
                        'minimum_discrepancies':minimum,'minimum_discrepancies_given_other_bounds':conditional,
                        'conditionally_conflicting_given_other_bounds':conditional is not None and conditional>caps[lane],
                        'minimum_relaxation_witness_discrepancies':witness_discrepancies[lane],
                        'minimum_relaxation_witness_excess':max(0,witness_discrepancies[lane]-caps[lane])})
    pools={phase:{'cap_sum':sum(caps[lane] for lane in active if lane[0]==phase),
                  'minimum_total_discrepancies':min(x[1] for x in phase_rows[phase])} for phase in PHASES}
    cap_sum=sum(caps[lane] for lane in active)
    return {'measurement_count':len(rows),'cost':sum(r['cost'] for r in rows),
            'compatible_observable_assignment_count':n,'compatible_full_table_count':n*(1<<reserved),
            'contradiction':not bool(n),'minimum_total_cap_excess':excess_min,
            'minimum_relaxation_witness':witness,'minimum_relaxation_witness_total_discrepancies':best_total,
            'conflict_core_kind':'deletion_minimal_not_unique_or_minimum_cardinality' if core else None,
            'conflict_core':[ref(lane) for lane in core],'lanes':details,'phase_pooled_diagnostic':pools,
            'phase_pooled_diagnostic_consistent':all(r['minimum_total_discrepancies']<=r['cap_sum'] for r in pools.values()),
            'global_pooled_diagnostic_consistent':total_min<=cap_sum,'global_pooled_cap_sum':cap_sum,
            'global_minimum_discrepancies':total_min,'pooling_authorized':False}


def check(case,transcript,result):
    c,d=case['contract'],case['design']
    rows=[{**a,'observed':o['observed']} for a,o in zip(d['schedule'],transcript['observations'])]
    subsets=([r for r in rows if r['kind']=='point' and r['source']==d['primary_source']],
             [r for r in rows if r['kind']=='point'],rows)
    for label,z in zip(VIEWS,subsets):
        want=independent_view(c,d,z)
        assert result['views'][label]==want,(case['id'],label)
    complete=len(rows)==len(d['schedule']);full=result['views'][VIEWS[-1]]
    assert result['complete']==complete
    assert result['status']==('await_measurements' if not complete else 'premises_contested_conditionally' if full['contradiction'] else 'no_contradiction_detected')
    assert result['next_observation']==(None if complete else d['schedule'][len(rows)])
    assert result['conditional_conflict_detected']==full['contradiction']
    assert result['observation_count']==len(rows) and result['spent']==sum(x['cost'] for x in rows)
    assert result['balance']==d['budget']-result['spent']
    pins={'contract_sha256':_digest(c),'audit_design_sha256':_digest(d),'audit_transcript_sha256':_digest(transcript)}
    assert all(result[k]==v for k,v in pins.items())
    expected=_digest({'schema':1,'kind':'conditional_replication_conflict',**pins,'view':full}) if complete and full['contradiction'] else None
    assert result['terminal_conflict_certificate_sha256']==expected
    assert not any(result[k] for k in ('source_fault_attributed','error_bounds_verified','control_truth_verified','source_independence_verified',
                  'stable_target_verified','policy_chronology_verified','reserved_outcomes_used','observations_acquired',
                  'previous_contract_reclassified','prior_membership_decision_changed','scientific_acceptance','new_hypothesis_promoted'))
    return {label:{'contradiction':z['contradiction'],'compatible':z['compatible_observable_assignment_count'],
                   'minimum_excess':z['minimum_total_cap_excess'],'core':z['conflict_core'],
                   'phase_pooled_consistent':z['phase_pooled_diagnostic_consistent'],'global_pooled_consistent':z['global_pooled_diagnostic_consistent'],
                   'control_overflow_lanes':sum(x['control_discrepancies']>x['cap'] for x in z['lanes']),
                   'cost':z['cost'],'measurements':z['measurement_count']} for label,z in result['views'].items()}


def simulate(case,answers,scenario,check_prefix):
    c,d=case['contract'],case['design']
    assert set(answers)=={r['id'] for r in d['schedule']}
    transcript={'schema':1,'design_sha256':_digest(d),'observations':[]}
    prefix_count=0
    if check_prefix:
        for k in (0,sum(x['phase']=='discovery' for x in d['schedule'])):
            prefix={**transcript,'observations':[{'measurement_id':r['id'],'observed':answers[r['id']]} for r in d['schedule'][:k]]}
            result=run(assess,c,d,prefix)
            check(case,prefix,result);prefix_count+=1
    transcript['observations']=[{'measurement_id':r['id'],'observed':answers[r['id']]} for r in d['schedule']]
    result=run(assess,c,d,transcript)
    views=check(case,transcript,result)
    return {'case':case['id'],'size':case['size'],'scenario':scenario,'views':views,'prefix_checks':prefix_count,
            'terminal_conflict_certificate_sha256':result['terminal_conflict_certificate_sha256']}


def compare_truth(row,case,ans,ref):
    d=case['design'];ctrl_declared={c['id']:c['expected'] for c in d['controls']}
    ctr=ref['actual_control_truth'][row['scenario']];truth=ref['observable_truth']
    caps={(p,s['id']):s['max_errors'][p] for p in PHASES for s in d['sources']}
    actual={lane:0 for lane in caps};declared={lane:0 for lane in caps}
    for r in d['schedule']:
        lane=r['phase'],r['source'];y=ans[r['id']]
        actual[lane]+=int(y!=(truth[r['target']] if r['kind']=='point' else ctr[r['target']]))
        declared[lane]+=int(y!=(truth[r['target']] if r['kind']=='point' else ctrl_declared[r['target']]))
    actual_over=any(actual[k]>caps[k] for k in caps);control_invalid=ctr!=ctrl_declared
    row['actual_error_bound_violation']=actual_over;row['control_reference_invalid']=control_invalid
    row['joint_premises_violated']=actual_over or control_invalid
    row['true_observable_assignment_excluded_under_declared_controls']=any(declared[k]>caps[k] for k in caps)
    assert row['joint_premises_violated']==(row['scenario'] not in ('clean','within_caps'))
    if not row['joint_premises_violated']:
        assert not any(v['contradiction'] for v in row['views'].values())
        assert not row['true_observable_assignment_excluded_under_declared_controls']
    if row['views']['replicated_with_controls']['contradiction']:
        assert row['true_observable_assignment_excluded_under_declared_controls']


def summarize(rows):
    return {'histories':len(rows),'actual_error_bound_violations':sum(r['actual_error_bound_violation'] for r in rows),
            'invalid_control_references':sum(r['control_reference_invalid'] for r in rows),
            'joint_premises_violated':sum(r['joint_premises_violated'] for r in rows),
            'true_assignment_excluded':sum(r['true_observable_assignment_excluded_under_declared_controls'] for r in rows),
            'views':{label:{'flagged':sum(r['views'][label]['contradiction'] for r in rows),
                            'flags_with_valid_premises':sum(r['views'][label]['contradiction'] and not r['joint_premises_violated'] for r in rows),
                            'undetected_violated_premises':sum(not r['views'][label]['contradiction'] and r['joint_premises_violated'] for r in rows),
                            'phase_pooled_flags':sum(not r['views'][label]['phase_pooled_consistent'] for r in rows),
                            'global_pooled_flags':sum(not r['views'][label]['global_pooled_consistent'] for r in rows),
                            'at_least_one_control_overflow':sum(r['views'][label]['control_overflow_lanes']>0 for r in rows),
                            'cost':sum(r['views'][label]['cost'] for r in rows),
                            'measurements':sum(r['views'][label]['measurements'] for r in rows)}
                     for label in VIEWS}}


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    for case in cases:
        for scenario in SCENARIOS:
            rows.append(simulate(case,outcomes[case['id']][scenario],scenario,case['id'].endswith('w00')))
        print(split,case['id'],flush=True)
    # No reference truth was used in any audit or oracle replay.
    refs=load(DATA/f'references_{split}.json');by_id={c['id']:c for c in cases}
    for row in rows:compare_truth(row,by_id[row['case']],outcomes[row['case']][row['scenario']],refs[row['case']])
    return {'worlds':len(cases),'all':summarize(rows),'valid_premises':summarize([r for r in rows if not r['joint_premises_violated']]),
            'violated_premises':summarize([r for r in rows if r['joint_premises_violated']]),
            'by_scenario':{s:summarize([r for r in rows if r['scenario']==s]) for s in SCENARIOS},
            'prefix_checks':sum(r['prefix_checks'] for r in rows),'terminal_checks':len(rows),'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-054','calibration':evaluate('calibration'),'test':evaluate('test'),
            'scope':'conditional_premise_conflict_only','source_independence_verified':False,'source_fault_attributed':False,
            'scientific_acceptance':False,'reserved_outcomes_used':False,'new_hypothesis_promoted':False}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for name in ('valid_premises','violated_premises'):
            print(split,name,json.dumps(report[split][name],sort_keys=True))
        for scenario,s in report[split]['by_scenario'].items():
            print(split,scenario,'histories',s['histories'],'flags',{k:v['flagged'] for k,v in s['views'].items()})
