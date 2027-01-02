"""E-057 independent direct phase-table and provenance response oracle."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.dependency_audit import prepare, assess, MODES, GUARDS
from athenas_zero.reference_audit import prepare as reference_prepare, assess as reference_assess
from evaluate_partial_property_certification import load,run
from evaluate_reference_audit import category

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'dependency_audit_v1';OUT=ROOT/'experiments'/'results'/'dependency_audit_v1.json'
PHASES=('discovery','validation')


@lru_cache(None)
def optimal(probe_spec,top_spec,cap_spec,budget):
    probes={p:(phase,m,cost) for p,phase,m,cost in probe_spec};tops={t:dict(sig) for t,sig in top_spec}
    caps={(p,m):k for p,m,k in cap_spec};pairs=[]
    for a,b in combinations(sorted(tops),2):
        diffs={p for p in probes if tops[a][p]!=tops[b][p]}
        pairs.append(('nominal' in (a,b),[{p for p in diffs if probes[p][:2]==lane} for lane in caps]))
    best=None;chosen=None
    for count in range(len(probes)+1):
        for sel in combinations(sorted(probes),count):
            cost=sum(probes[p][2] for p in sel)
            if cost>budget:continue
            selected=set(sel);flags=[(nom,any(len(selected&diff)>2*k for diff,k in zip(parts,caps.values()))) for nom,parts in pairs]
            key=(-sum(nom and flag for nom,flag in flags),-sum(flag for _,flag in flags),cost,sel)
            if best is None or key<best:best=key;chosen=sel
    return list(chosen)


def check_plan(case,mode,plan):
    c,d=case['contract'],case['design'];rd=d['reference_design'];bd=rd['base_design']
    ctrl={x['id']:x for x in bd['controls']};checks={a['id']:a for a in rd['checks'] if a['role']=='diverse'}
    probes={p['id']:p for p in d['probes']};tops={t['id']:t for t in d['topologies']}
    caps={(phase,m['id']):m['max_errors'][phase] for phase in PHASES for m in sorted(d['probe_mechanisms'],key=lambda x:x['id'])}
    selected=plan['selected_probe_ids']
    if mode=='ordinary_fixed':want=sorted(p['id'] for p in probes.values() if p['role']=='ordinary')
    elif mode=='discriminant_optimal':want=optimal(tuple((p,x['phase'],x['mechanism'],x['cost']) for p,x in sorted(probes.items())),
        tuple((t,tuple(sorted(x['probe_predictions'].items()))) for t,x in sorted(tops.items())),
        tuple((p,m,k) for (p,m),k in caps.items()),d['probe_budget'])
    else:want=[]
    assert selected==want
    assert plan['probe_cost']==sum(probes[p]['cost'] for p in selected)<=d['probe_budget']
    assert plan['binding_sha256']==_digest(plan['binding'])
    assert plan['binding']['design_sha256']==_digest(d) and plan['binding']['policy_sha256']==_digest(case['policies'][mode])
    assert plan['binding']['contract_sha256']==_digest(c)
    assert plan['assumed_topology_ids']==(['nominal'] if mode=='nominal_only' else sorted(tops))
    def overlap(a,b,sel):
        for lane,k in caps.items():
            xs=[p for p in sel if (probes[p]['phase'],probes[p]['mechanism'])==lane]
            if not any(sum(y!=tops[a]['probe_predictions'][p] for p,y in zip(xs,ys))<=k and
                       sum(y!=tops[b]['probe_predictions'][p] for p,y in zip(xs,ys))<=k
                       for ys in product((0,1),repeat=len(xs))):return False
        return True
    pair_ids=list(combinations(sorted(tops),2));assert len(plan['pair_diagnostics'])==len(pair_ids)
    nominal_count=all_count=0
    for (a,b),r in zip(pair_ids,plan['pair_diagnostics']):
        assert (r['left'],r['right'])==(a,b)
        sep=not overlap(a,b,selected);assert r['separated_under_caps']==sep
        distances=[{'phase':phase,'mechanism':m,'cap':k,'distance':sum(tops[a]['probe_predictions'][p]!=tops[b]['probe_predictions'][p]
                     for p in selected if (probes[p]['phase'],probes[p]['mechanism'])==(phase,m))} for (phase,m),k in caps.items()]
        assert r['lane_distances']==distances
        if sep:
            all_count+=1;nominal_count+=int('nominal' in (a,b));assert r['overlap_response_witness'] is None
        else:
            w=r['overlap_response_witness'];assert set(w)==set(selected)
            for t in (a,b):
                for lane,k in caps.items():
                    assert sum(y!=tops[t]['probe_predictions'][p] for p,y in w.items() if (probes[p]['phase'],probes[p]['mechanism'])==lane)<=k
    assert (plan['nominal_separated_count'],plan['separated_pair_count'])==(nominal_count,all_count)
    assert plan['nominal_not_separable_even_with_all_probes']==sorted(t for t in tops if t!='nominal' and overlap('nominal',t,sorted(probes)))
    events=[]
    for phase in PHASES:
        for p in sorted(x['id'] for x in c['points'] if x['role']==phase):
            for s in sorted(bd['sources'],key=lambda x:x['id']):events.append((phase,s['id'],'point',p,s['point_cost']))
        for t in sorted(a['target'] for a in checks.values() if ctrl[a['target']]['phase']==phase):
            r=ctrl[t];events.append((phase,r['source'],'control',t,r['cost']))
        for a in sorted(checks.values(),key=lambda x:x['id']):
            if ctrl[a['target']]['phase']==phase:events.append((phase,a['mechanism'],'verification',a['id'],a['cost']))
        for p in selected:
            r=probes[p]
            if r['phase']==phase:events.append((phase,r['mechanism'],'provenance',p,r['cost']))
    schedule=[{'id':f'm{i:03d}','phase':phase,'source':source,'kind':kind,'target':target,'cost':cost}
              for i,(phase,source,kind,target,cost) in enumerate(events)]
    assert schedule==plan['binding']['schedule'] and plan['total_cost']==sum(e['cost'] for e in schedule)
    return len(pair_ids)


def base_oracle(case,topology,events):
    """Enumerate true point tables by phase; no bitsets, no E-056 engine."""
    c,d=case['contract'],case['design'];rd=d['reference_design'];bd=rd['base_design']
    ctrl={x['id']:x for x in bd['controls']};checks={a['id']:a for a in rd['checks']}
    pts={p['id']:p['role'] for p in c['points'] if p['role']!='reserved'}
    pos={p:i for i,p in enumerate(sorted(pts))};reserved=len(c['points'])-len(pts)
    caps={(phase,s['id']):s['max_errors'][phase] for phase in PHASES for s in bd['sources']+rd['mechanisms']}
    by_phase={phase:[(e,y) for e,y in events if e['phase']==phase] for phase in PHASES}
    possible={p:set() for p in pts};rows=[]
    for b in sorted(bd['profiles'],key=lambda x:x['id']):
        for r in sorted(rd['reference_profiles'],key=lambda x:x['id']):
            phase_results={}
            for phase in PHASES:
                ids=sorted(p for p,v in pts.items() if v==phase)
                static={s:0 for p,s in caps if p==phase};point_events=[]
                for e,y in by_phase[phase]:
                    target=e['target'];kind=e['kind'];source=e['source']
                    if kind=='point':point_events.append((source,target,y));continue
                    if kind=='control':
                        pred=ctrl[target]['expected'] ^ (target in r['control_flips']) ^ (target in b['control_flips'])
                    else:
                        a=checks[target];ct=a['target']
                        exposure=b['id'] in a['bias_profiles'] or b['id'] in topology['verification_additions'].get(target,())
                        pred=ctrl[ct]['expected'] ^ (ct in r['control_flips']) ^ exposure
                    static[source]+=pred!=y
                accepted=[]
                if all(k<=caps[phase,s] for s,k in static.items()):
                    for values in product((0,1),repeat=len(ids)):
                        table=dict(zip(ids,values));errors=dict(static)
                        for s,target,y in point_events:errors[s]+=y!=(table[target] ^ (target in b['point_flips']))
                        if all(k<=caps[phase,s] for s,k in errors.items()):
                            word=sum((table[p] ^ (p in b['point_flips'])) << pos[p] for p in ids)
                            accepted.append((word,table,not any(errors.values())))
                phase_results[phase]=accepted
            num=len(phase_results['discovery'])*len(phase_results['validation'])
            if not num:continue
            witness={}
            for phase,accepted in phase_results.items():
                witness.update(min(accepted,key=lambda x:x[0])[1])
                for _,table,_ in accepted:
                    for p,y in table.items():possible[p].add(y)
            zero=all(any(x[2] for x in phase_results[phase]) for phase in PHASES)
            rows.append({'bias_id':b['id'],'reference_id':r['id'],'category':category(b['id'],r['id']),
                         'compatible':True,'zero_local_errors_possible':zero,'compatible_observable_assignment_count':num,
                         'compatible_full_table_count':num*(1<<reserved),'observable_truth_witness':witness})
    values={p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()} if rows else None
    return rows,values


def oracle(case,plan,t,result,cache):
    c,d=case['contract'],case['design'];events=[(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    base=[(e,y) for e,y in events if e['kind']!='provenance']
    marker=[(e,y) for e,y in events if e['kind']=='provenance']
    cache_key=tuple((e['phase'],e['source'],e['kind'],e['target'],y) for e,y in base)
    tops={a['id']:a for a in d['topologies']};caps={(p,m['id']):m['max_errors'][p] for p in PHASES
                                                   for m in sorted(d['probe_mechanisms'],key=lambda x:x['id'])}
    expected=[];triples=[];possible={p['id']:set() for p in c['points'] if p['role']!='reserved'}
    checks=0
    for tid in plan['assumed_topology_ids']:
        top=tops[tid];details=[{'phase':p,'mechanism':m,'cap':k,'discrepancies':sum(y!=top['probe_predictions'][e['target']]
                    for e,y in marker if (e['phase'],e['source'])==(p,m))} for (p,m),k in caps.items()]
        ok=all(z['discrepancies']<=z['cap'] for z in details);exact=not any(z['discrepancies'] for z in details)
        rows=[];values=None
        if ok:
            key=(tid,cache_key)
            if key not in cache:
                cache[key]=base_oracle(case,top,base)
                checks+=len(d['reference_design']['base_design']['profiles'])*len(d['reference_design']['reference_profiles'])
            pairs,values=cache[key]
            rows=[{**row,'zero_local_errors_possible':row['zero_local_errors_possible'] and exact} for row in pairs]
            if rows:
                for p,y in values.items():possible[p].update((0,1) if y is None else (y,))
                triples.extend((tid,row) for row in rows)
        expected.append({'topology_id':tid,'probe_compatible':ok,'probe_lanes':details,
                         'compatible_pairs':rows,'conditional_observable_consensus':values})
    assert result['topologies']==expected
    top_ids=sorted({tid for tid,_ in triples});cats=sorted({r['category'] for _,r in triples})
    complete=len(events)==len(plan['binding']['schedule']);active=complete and bool(triples)
    conclusion={'conditional_hidden_dependency_required':active and 'nominal' not in top_ids,
                'conditional_unique_topology':top_ids[0] if active and len(top_ids)==1 else None,
                'conditional_unique_category':cats[0] if active and len(cats)==1 else None,
                'conditional_bias_required':active and all(r['bias_id']!='no_bias' for _,r in triples),
                'conditional_reference_corruption_required':active and all(r['reference_id']!='valid_reference' for _,r in triples),
                'conditional_local_measurement_error_required':active and not any(r['zero_local_errors_possible'] for _,r in triples),
                'conditional_unique_triple':[triples[0][0],triples[0][1]['bias_id'],triples[0][1]['reference_id']]
                if active and len(triples)==1 else None}
    assert all(result[k]==v for k,v in conclusion.items())
    assert result['compatible_topology_ids']==top_ids and result['compatible_categories']==cats and result['complete']==complete
    assert result['conditional_observable_consensus']=={p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()}
    assert result['spent']==sum(e['cost'] for e,_ in events) and result['observation_count']==len(events)
    assert result['next_observation']==(None if complete else plan['binding']['schedule'][len(events)])
    status='await_measurements' if not complete else 'no_declared_triple_compatible' if not triples else 'topology_identified_conditionally' if len(top_ids)==1 else 'topology_ambiguous'
    assert result['status']==status and not any(result[k] for k in GUARDS)
    pins={'contract_sha256':_digest(c),'design_sha256':_digest(d),'policy_sha256':plan['binding']['policy_sha256'],
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(t)}
    assert result['conditional_audit_sha256']==(_digest({'schema':1,'kind':'dependency_audit_terminal',**pins,
                                                        'topologies':expected,'conclusion':conclusion}) if complete else None)
    return checks,len(expected)


def replay(case,plans,values,scenario,prefix):
    c,d=case['contract'],case['design'];rd=d['reference_design'];methods={};cache={};prefix_checks=direct_pair_checks=topology_checks=0
    for mode,plan in plans.items():
        policy=case['policies'][mode];schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if prefix:
            for k in (0,sum(e['phase']=='discovery' for e in schedule)):
                pref={**t,'observations':obs[:k]};z=run(assess,c,d,policy,pref)
                n,q=oracle(case,plan,pref,z,cache);direct_pair_checks+=n;topology_checks+=q;prefix_checks+=1
        z=run(assess,c,d,policy,t);n,q=oracle(case,plan,t,z,cache);direct_pair_checks+=n;topology_checks+=q
        triples=[[row['topology_id'],r['bias_id'],r['reference_id']] for row in z['topologies'] for r in row['compatible_pairs']]
        if mode=='nominal_only':
            rp={'schema':1,'kind':'reference_audit_policy','design_sha256':_digest(rd),'mode':'diverse'}
            refplan=run(reference_prepare,c,rd,rp)
            rt={'schema':1,'binding_sha256':refplan['binding_sha256'],'observations':obs}
            prior=run(reference_assess,c,rd,rp,rt)
            assert [a[1:] for a in triples]==[[r['bias_id'],r['reference_id']] for r in prior['pairs'] if r['compatible']]
            for key in ('conditional_bias_required','conditional_reference_corruption_required','conditional_local_measurement_error_required',
                        'conditional_unique_category','conditional_observable_consensus'):
                assert z[key]==prior[key]
        methods[mode]={'triples':triples,'topologies':z['compatible_topology_ids'],'categories':z['compatible_categories'],
            **{k:z[k] for k in ('conditional_hidden_dependency_required','conditional_unique_topology','conditional_unique_category',
                                'conditional_bias_required','conditional_reference_corruption_required',
                                'conditional_local_measurement_error_required','conditional_unique_triple')},
            'consensus':z['conditional_observable_consensus'],'cost':z['spent'],'observations':z['observation_count']}
    assert methods['nominal_only']['cost']==methods['open_topologies']['cost']
    assert methods['ordinary_fixed']['cost']==methods['discriminant_optimal']['cost']
    return {'case':case['id'],'scenario':scenario,'methods':methods,'direct_pair_checks':direct_pair_checks,
            'topology_checks':topology_checks,'prefix_checks':prefix_checks}


def summarize(rows):
    summary={'histories':len(rows),'methods':{}}
    for mode in MODES:
        ms=[r['methods'][mode] for r in rows]
        summary['methods'][mode]={
            'dependency_required':sum(m['conditional_hidden_dependency_required'] for m in ms),
            'false_dependency_required':sum(m['conditional_hidden_dependency_required'] and r['actual_triple'][0]=='nominal' for r,m in zip(rows,ms)),
            'correct_unique_topology':sum(m['conditional_unique_topology']==r['actual_triple'][0] for r,m in zip(rows,ms)),
            'wrong_unique_topology':sum(m['conditional_unique_topology'] not in (None,r['actual_triple'][0]) for r,m in zip(rows,ms)),
            'topology_ambiguous':sum(len(m['topologies'])>1 for m in ms),'no_triple':sum(not m['topologies'] for m in ms),
            'correct_unique_category':sum(m['conditional_unique_category']==r['category'] for r,m in zip(rows,ms)),
            'wrong_unique_category':sum(m['conditional_unique_category'] not in (None,r['category']) for r,m in zip(rows,ms)),
            'category_ambiguous':sum(len(m['categories'])>1 for m in ms),
            'correct_unique_triple':sum(m['conditional_unique_triple']==r['actual_triple'] for r,m in zip(rows,ms)),
            'bias_required':sum(m['conditional_bias_required'] for m in ms),
            'false_bias_required':sum(m['conditional_bias_required'] and r['actual_triple'][1]=='no_bias' for r,m in zip(rows,ms)),
            'reference_required':sum(m['conditional_reference_corruption_required'] for m in ms),
            'false_reference_required':sum(m['conditional_reference_corruption_required'] and r['actual_triple'][2]=='valid_reference' for r,m in zip(rows,ms)),
            'local_error_required':sum(m['conditional_local_measurement_error_required'] for m in ms),
            'cost':sum(m['cost'] for m in ms),'observations':sum(m['observations'] for m in ms)}
    return summary


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[];schedules={};designs={};plan_checks=0
    for case in cases:
        plans={m:run(prepare,case['contract'],case['design'],case['policies'][m]) for m in MODES}
        for m,p in plans.items():plan_checks+=check_plan(case,m,p)
        designs[case['id']]={m:{k:p[k] for k in ('selected_probe_ids','probe_cost','nominal_separated_count','separated_pair_count',
                                                 'nominal_not_separable_even_with_all_probes')} for m,p in plans.items()}
        schedules[case['id']]={m:p['binding']['schedule'] for m,p in plans.items()}
        for scenario,values in sorted(outcomes[case['id']].items()):
            prefix=case['id'].endswith('w00') and scenario in ('masked_hidden_dependency','hidden_shared__bias_a__valid_reference__clean')
            rows.append(replay(case,plans,values,scenario,prefix))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for r in rows:
        ref=refs[r['case']];lab=ref['scenarios'][r['scenario']]
        r['actual_triple']=[lab['topology_id'],lab['bias_id'],lab['reference_id']]
        r['category']=category(*r['actual_triple'][1:]);r['within_model']=lab['within_model']
        for mode,m in r['methods'].items():
            covered=r['within_model'] and (mode!='nominal_only' or lab['topology_id']=='nominal')
            if covered:
                assert r['actual_triple'] in m['triples']
                assert m['conditional_unique_topology'] in (None,lab['topology_id'])
                assert m['conditional_unique_category'] in (None,r['category'])
                assert m['conditional_unique_triple'] in (None,r['actual_triple'])
                assert not m['conditional_hidden_dependency_required'] or lab['topology_id']!='nominal'
                assert not m['conditional_bias_required'] or lab['bias_id']!='no_bias'
                assert not m['conditional_reference_corruption_required'] or lab['reference_id']!='valid_reference'
                if m['conditional_local_measurement_error_required']:
                    assert set(lab['local_error_events'])&{f"{e['kind']}:{e['source']}:{e['target']}" for e in schedules[r['case']][mode]}
                assert all(y is None or y==ref['observable_truth'][p] for p,y in m['consensus'].items())
    valid=[r for r in rows if r['within_model']]
    return {'worlds':len(cases),'terminal_checks':len(rows)*len(MODES),'prefix_checks':sum(r['prefix_checks'] for r in rows),
            'design_pair_checks':plan_checks,'direct_pair_checks':sum(r['direct_pair_checks'] for r in rows),
            'topology_checks':sum(r['topology_checks'] for r in rows),'nominal_e056_equivalence_checks':len(rows),
            'designs':designs,'valid':summarize(valid),
            'nominal':summarize([r for r in valid if r['actual_triple'][0]=='nominal']),
            'dependent':summarize([r for r in valid if r['actual_triple'][0]!='nominal']),
            'by_topology':{top:summarize([r for r in valid if r['actual_triple'][0]==top]) for top in sorted({r['actual_triple'][0] for r in valid})},
            'hidden_a_valid_ref':summarize([r for r in valid if r['actual_triple']==['hidden_shared','bias_a','valid_reference']]),
            'stress':{s:summarize([r for r in rows if r['scenario']==s]) for s in ('masked_hidden_dependency','false_dependency_marker','point_overflow')},
            'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-057','scope':'conditional_dependency_audit_only','calibration':evaluate('calibration'),
            'test':evaluate('test'),**dict.fromkeys(GUARDS,False)}
    # Small, digest-bound replay shards: one file per world-size pair.
    for split in ('calibration','test'):
        rows=report[split].pop('rows');report[split]['row_artifacts']=[]
        for size in (2,3,4):
            subset=[r for r in rows if r['case'].startswith(f'n{size}_')]
            for i in range(0,len(subset),62):
                name=f'dependency_audit_{split}_n{size}_part{i//62:02d}_v1.json'
                payload={'schema':1,'experiment':'E-057','split':split,'features':size,'rows':subset[i:i+62]}
                (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
                report[split]['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for key in ('valid','nominal','dependent','hidden_a_valid_ref','by_topology','stress'):
            print(split,key,json.dumps(report[split][key],sort_keys=True))
