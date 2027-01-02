"""E-058 independent subset, response-overlap and direct phase-table oracle."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.provenance_integrity import prepare,assess,MODES,GUARDS
from athenas_zero.dependency_audit import prepare as dep_prepare,assess as dep_assess
from evaluate_partial_property_certification import load,run
from evaluate_dependency_audit import base_oracle

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'/'provenance_integrity_v1';OUT=ROOT/'experiments'/'results'/'provenance_integrity_v1.json'
PHASES=('discovery','validation')


def critical(a,b):
    return (a[0]=='nominal',a[1]=='intact')!=(b[0]=='nominal',b[1]=='intact')


def predict(top,chan,probe,contrasts):
    if probe in contrasts:
        a=contrasts[probe]
        y=a['expected'] if a['kind']=='challenge' else top['probe_predictions'][a['target']]
        return y^(probe in chan['contrast_flips'])
    return top['probe_predictions'][probe]^(probe in chan['marker_flips'])


def caps_for(d):
    dd=d['dependency_design']
    return {(phase,m['id']):m['max_errors'][phase] for gs in (dd['probe_mechanisms'],d['contrast_mechanisms'])
            for phase in PHASES for m in sorted(gs,key=lambda z:z['id'])}


@lru_cache(None)
def direct_frontier(base_spec,contrast_spec,signatures,cap_spec,budget):
    """Independent combination enumeration and per-budget lexicographic optimization."""
    base={p:(phase,source) for p,phase,source in base_spec}
    candidates={p:(phase,source,cost) for p,phase,source,cost in contrast_spec}
    caps={(phase,s):k for phase,s,k in cap_spec};states={s:dict(sig) for s,sig in signatures}
    pairs=[]
    for a,b in combinations(sorted(states),2):
        diff={p for p in states[a] if states[a][p]!=states[b][p]}
        old=any(len({p for p in diff if base.get(p)==lane})>2*k for lane,k in caps.items())
        new=[{p for p in diff if p in candidates and candidates[p][:2]==lane} for lane in caps]
        pairs.append((critical(a,b),old,new))
    feasible=[]
    for n in range(len(candidates)+1):
        for sel in combinations(sorted(candidates),n):
            cost=sum(candidates[p][2] for p in sel)
            if cost>budget:continue
            chosen=set(sel)
            flags=[(important,old or any(len(chosen&part)>2*k for part,k in zip(parts,caps.values())))
                   for important,old,parts in pairs]
            feasible.append((-sum(important and sep for important,sep in flags),-sum(sep for _,sep in flags),cost,sel))
    result=[];previous=None
    for ceiling in range(budget+1):
        best=min(x for x in feasible if x[2]<=ceiling)
        score=best[:2]
        if score!=previous:
            result.append({'contrast_cost':best[2],'critical_pairs_separated':-best[0],'all_pairs_separated':-best[1],
                           'contrast_ids':list(best[3])});previous=score
    return result


def check_plan(case,mode,plan,prior_plan):
    c,d=case['contract'],case['design'];dd=d['dependency_design'];tops={x['id']:x for x in dd['topologies']}
    chans={x['id']:x for x in d['channel_profiles']};contrasts={a['id']:a for a in d['contrasts']}
    caps=caps_for(d)
    base={e['target']:(e['phase'],e['source']) for e in prior_plan['binding']['schedule'] if e['kind']=='provenance'}
    all_ids=sorted(set(base)|set(contrasts));states={s:{p:predict(tops[s[0]],chans[s[1]],p,contrasts) for p in all_ids}
                                                   for s in product(sorted(tops),sorted(chans))}
    frontier=direct_frontier(tuple((p,*v) for p,v in sorted(base.items())),
            tuple((p,a['phase'],a['mechanism'],a['cost']) for p,a in sorted(contrasts.items())),
            tuple((s,tuple(sorted(sig.items()))) for s,sig in states.items()),
            tuple((p,m,k) for (p,m),k in caps.items()),d['contrast_budget'])
    assert plan['frontier']==frontier
    selected=plan['selected_contrast_ids']
    target=frontier[-1]['contrast_ids'] if mode=='contrast_optimal' else (
        sorted(a['id'] for a in contrasts.values() if a['role']=='ordinary') if mode=='ordinary_fixed' else [])
    assert selected==target and plan['contrast_cost']==sum(contrasts[p]['cost'] for p in selected)
    assert plan['assumed_channel_ids']==(['intact'] if mode=='trusted_markers' else sorted(chans))
    assert plan['binding_sha256']==_digest(plan['binding'])
    assert plan['binding']['contract_sha256']==_digest(c) and plan['binding']['design_sha256']==_digest(d)
    assert plan['binding']['policy_sha256']==_digest(case['policies'][mode])
    assert plan['binding']['dependency_binding_sha256']==prior_plan['binding_sha256']
    lanes={**base,**{p:(contrasts[p]['phase'],contrasts[p]['mechanism']) for p in selected}}
    witnesses={(tuple(w['left']),tuple(w['right'])):w['common_response'] for w in plan['unseparated_critical_pair_witnesses']}
    total=important_count=separated=important_separated=0;unresolved=set()
    for a,b in combinations(sorted(states),2):
        total+=1;important=critical(a,b);important_count+=int(important)
        # Direct common-word enumeration, independent of Hamming-distance code.
        overlap=True
        for lane,k in caps.items():
            ids=[p for p,s in lanes.items() if s==lane]
            if not any(sum(y!=states[a][p] for p,y in zip(ids,ys))<=k and
                       sum(y!=states[b][p] for p,y in zip(ids,ys))<=k for ys in product((0,1),repeat=len(ids))):
                overlap=False;break
        separated+=int(not overlap);important_separated+=int(important and not overlap)
        if important and overlap:
            unresolved.add((a,b));w=witnesses[a,b];assert set(w)==set(lanes)
            for state in (a,b):
                for lane,k in caps.items():assert sum(w[p]!=states[state][p] for p in lanes if lanes[p]==lane)<=k
    assert set(witnesses)==unresolved
    assert (plan['critical_pairs_total'],plan['all_pairs_total'],plan['critical_pairs_separated'],plan['all_pairs_separated'])==(
        important_count,total,important_separated,separated)
    events=[]
    for phase in PHASES:
        for e in prior_plan['binding']['schedule']:
            if e['phase']==phase:events.append({**e,'id':f'm{len(events):03d}'})
        for p in selected:
            a=contrasts[p]
            if a['phase']==phase:events.append({'id':f'm{len(events):03d}','phase':phase,'source':a['mechanism'],
                'kind':'contrast','target':p,'cost':a['cost']})
    assert plan['binding']['schedule']==events and plan['total_cost']==sum(e['cost'] for e in events)
    return total,len(frontier)


def oracle(case,plan,t,result,cache):
    c,d=case['contract'],case['design'];dd=d['dependency_design'];rd=dd['reference_design']
    tops={x['id']:x for x in dd['topologies']};channels={x['id']:x for x in d['channel_profiles']}
    contrasts={a['id']:a for a in d['contrasts']};caps=caps_for(d)
    events=[(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    base=[(e,y) for e,y in events if e['kind'] not in ('provenance','contrast')]
    markers=[(e,y) for e,y in events if e['kind'] in ('provenance','contrast')]
    key=tuple((e['phase'],e['source'],e['kind'],e['target'],y) for e,y in base)
    expected=[];quad=[];possible={p['id']:set() for p in c['points'] if p['role']!='reserved'}
    checks=0
    for tid,top in sorted(tops.items()):
        for cid in plan['assumed_channel_ids']:
            details=[{'phase':p,'mechanism':m,'cap':k,'discrepancies':sum(y!=predict(top,channels[cid],e['target'],contrasts)
                      for e,y in markers if (e['phase'],e['source'])==(p,m))} for (p,m),k in caps.items()]
            ok=all(z['discrepancies']<=z['cap'] for z in details);zero=not any(z['discrepancies'] for z in details);rows=[];values=None
            if ok:
                if (tid,key) not in cache:
                    cache[tid,key]=base_oracle({'contract':c,'design':dd},top,base)
                    checks+=len(rd['base_design']['profiles'])*len(rd['reference_profiles'])
                pairs,values=cache[tid,key]
                rows=[{**r,'zero_local_errors_possible':r['zero_local_errors_possible'] and zero} for r in pairs]
                if rows:
                    for p,y in values.items():possible[p].update((0,1) if y is None else (y,))
                    quad.extend((tid,cid,r) for r in rows)
            expected.append({'topology_id':tid,'channel_id':cid,'marker_contrast_compatible':ok,'lanes':details,
                             'compatible_pairs':rows,'conditional_observable_consensus':values})
    assert result['states']==expected
    tids=sorted({t for t,_,_ in quad});cids=sorted({c for _,c,_ in quad});states=sorted({(t,c) for t,c,_ in quad})
    cats=sorted({r['category'] for _,_,r in quad});complete=len(events)==len(plan['binding']['schedule']);active=complete and bool(quad)
    conclusion={'conditional_hidden_dependency_required':active and 'nominal' not in tids,
                'conditional_channel_compromise_required':active and 'intact' not in cids,
                'conditional_unique_topology':tids[0] if active and len(tids)==1 else None,
                'conditional_unique_channel':cids[0] if active and len(cids)==1 else None,
                'conditional_unique_joint_state':list(states[0]) if active and len(states)==1 else None,
                'conditional_unique_category':cats[0] if active and len(cats)==1 else None,
                'conditional_bias_required':active and all(r['bias_id']!='no_bias' for _,_,r in quad),
                'conditional_reference_corruption_required':active and all(r['reference_id']!='valid_reference' for _,_,r in quad),
                'conditional_local_measurement_error_required':active and not any(r['zero_local_errors_possible'] for _,_,r in quad),
                'conditional_unique_quadruple':[quad[0][0],quad[0][1],quad[0][2]['bias_id'],quad[0][2]['reference_id']]
                if active and len(quad)==1 else None}
    assert all(result[k]==v for k,v in conclusion.items())
    assert result['compatible_topology_ids']==tids and result['compatible_channel_ids']==cids
    assert result['compatible_joint_states']==[list(s) for s in states] and result['compatible_categories']==cats and result['complete']==complete
    assert result['conditional_observable_consensus']=={p:next(iter(v)) if len(v)==1 else None for p,v in possible.items()}
    assert result['spent']==sum(e['cost'] for e,_ in events) and result['observation_count']==len(events)
    assert result['next_observation']==(None if complete else plan['binding']['schedule'][len(events)])
    status='await_measurements' if not complete else 'no_declared_quadruple_compatible' if not quad else 'joint_state_identified_conditionally' if len(states)==1 else 'joint_state_ambiguous'
    assert result['status']==status and not any(result[k] for k in GUARDS)
    pins={'contract_sha256':_digest(c),'design_sha256':_digest(d),'policy_sha256':plan['binding']['policy_sha256'],
          'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(t)}
    assert result['conditional_audit_sha256']==(_digest({'schema':1,'kind':'provenance_integrity_terminal',**pins,'states':expected,
                                                        'conclusion':conclusion}) if complete else None)
    return checks,len(expected)


KEYS=('conditional_hidden_dependency_required','conditional_channel_compromise_required','conditional_unique_topology',
      'conditional_unique_channel','conditional_unique_joint_state','conditional_unique_category','conditional_bias_required',
      'conditional_reference_corruption_required','conditional_local_measurement_error_required','conditional_unique_quadruple')


def replay(case,plans,prior,prior_policy,values,scenario,prefix):
    c,d=case['contract'],case['design'];dd=d['dependency_design'];methods={};cache={};prefix_checks=pair_checks=state_checks=0
    for mode,plan in plans.items():
        pol=case['policies'][mode];schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if prefix:
            for k in (0,sum(e['phase']=='discovery' for e in schedule)):
                pref={**t,'observations':obs[:k]};z=run(assess,c,d,pol,pref)
                n,m=oracle(case,plan,pref,z,cache);pair_checks+=n;state_checks+=m;prefix_checks+=1
        z=run(assess,c,d,pol,t);n,m=oracle(case,plan,t,z,cache);pair_checks+=n;state_checks+=m
        quads=[[r['topology_id'],r['channel_id'],p['bias_id'],p['reference_id']] for r in z['states'] for p in r['compatible_pairs']]
        if mode=='trusted_markers':
            pt={'schema':1,'binding_sha256':prior['binding_sha256'],'observations':obs}
            old=run(dep_assess,c,dd,prior_policy,pt)
            assert [[q[0],q[2],q[3]] for q in quads]==[[r['topology_id'],p['bias_id'],p['reference_id']]
                                                      for r in old['topologies'] for p in r['compatible_pairs']]
            for k in ('conditional_hidden_dependency_required','conditional_unique_topology','conditional_unique_category',
                      'conditional_bias_required','conditional_reference_corruption_required',
                      'conditional_local_measurement_error_required','conditional_observable_consensus'):
                assert z[k]==old[k]
        methods[mode]={'quadruples':quads,'joint_states':z['compatible_joint_states'],'categories':z['compatible_categories'],
                       **{k:z[k] for k in KEYS},'consensus':z['conditional_observable_consensus'],'cost':z['spent'],
                       'contrast_cost':plan['contrast_cost'],'observations':z['observation_count']}
    assert methods['trusted_markers']['cost']==methods['open_channels']['cost']
    assert methods['contrast_optimal']['contrast_cost']<=case['design']['contrast_budget']
    return {'case':case['id'],'scenario':scenario,'methods':methods,'pair_checks':pair_checks,'state_checks':state_checks,'prefix_checks':prefix_checks}


def summarize(rows):
    info={'histories':len(rows),'methods':{}}
    for mode in MODES:
        ms=[r['methods'][mode] for r in rows]
        info['methods'][mode]={
            'compromise_required':sum(m['conditional_channel_compromise_required'] for m in ms),
            'false_compromise_required':sum(m['conditional_channel_compromise_required'] and r['actual'][1]=='intact' for r,m in zip(rows,ms)),
            'dependency_required':sum(m['conditional_hidden_dependency_required'] for m in ms),
            'false_dependency_required':sum(m['conditional_hidden_dependency_required'] and r['actual'][0]=='nominal' for r,m in zip(rows,ms)),
            'false_reference_required':sum(m['conditional_reference_corruption_required'] and r['actual'][3]=='valid_reference' for r,m in zip(rows,ms)),
            'false_bias_required':sum(m['conditional_bias_required'] and r['actual'][2]=='no_bias' for r,m in zip(rows,ms)),
            'reference_required':sum(m['conditional_reference_corruption_required'] for m in ms),
            'correct_unique_channel':sum(m['conditional_unique_channel']==r['actual'][1] for r,m in zip(rows,ms)),
            'wrong_unique_channel':sum(m['conditional_unique_channel'] not in (None,r['actual'][1]) for r,m in zip(rows,ms)),
            'correct_unique_topology':sum(m['conditional_unique_topology']==r['actual'][0] for r,m in zip(rows,ms)),
            'correct_unique_joint_state':sum(m['conditional_unique_joint_state']==r['actual'][:2] for r,m in zip(rows,ms)),
            'wrong_unique_joint_state':sum(m['conditional_unique_joint_state'] not in (None,r['actual'][:2]) for r,m in zip(rows,ms)),
            'correct_unique_category':sum(m['conditional_unique_category']==r['category'] for r,m in zip(rows,ms)),
            'wrong_unique_category':sum(m['conditional_unique_category'] not in (None,r['category']) for r,m in zip(rows,ms)),
            'correct_unique_quadruple':sum(m['conditional_unique_quadruple']==r['actual'] for r,m in zip(rows,ms)),
            'joint_ambiguous':sum(len(m['joint_states'])>1 for m in ms),'no_quadruple':sum(not m['joint_states'] for m in ms),
            'local_error_required':sum(m['conditional_local_measurement_error_required'] for m in ms),
            'cost':sum(m['cost'] for m in ms),'contrast_cost':sum(m['contrast_cost'] for m in ms),
            'observations':sum(m['observations'] for m in ms)}
    return info


def evaluate(split):
    from evaluate_reference_audit import category
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[];schedules={};designs={};plan_checks=frontier_checks=0
    for case in cases:
        c,d=case['contract'],case['design'];dd=d['dependency_design']
        prior_policy={'schema':1,'kind':'dependency_audit_policy','design_sha256':_digest(dd),'mode':'discriminant_optimal'}
        prior=run(dep_prepare,c,dd,prior_policy)
        plans={m:run(prepare,c,d,case['policies'][m]) for m in MODES}
        for mode,plan in plans.items():
            n,m=check_plan(case,mode,plan,prior);plan_checks+=n;frontier_checks+=m
        designs[case['id']]={m:{k:p[k] for k in ('selected_contrast_ids','contrast_cost','frontier','critical_pairs_total','all_pairs_total',
                                                  'critical_pairs_separated','all_pairs_separated')} for m,p in plans.items()}
        schedules[case['id']]={m:p['binding']['schedule'] for m,p in plans.items()}
        for scenario,values in sorted(outcomes[case['id']].items()):
            prefix=case['id'].endswith('w00') and scenario in ('masked_contrasts','hidden_shared__flip_primary__bias_a__valid_reference__clean')
            rows.append(replay(case,plans,prior,prior_policy,values,scenario,prefix))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for r in rows:
        ref=refs[r['case']];lab=ref['scenarios'][r['scenario']]
        r['actual']=[lab[k] for k in ('topology_id','channel_id','bias_id','reference_id')]
        r['category']=category(*r['actual'][2:]);r['within_model']=lab['within_model']
        for mode,m in r['methods'].items():
            covered=lab['within_model'] and (mode!='trusted_markers' or lab['channel_id']=='intact')
            if covered:
                assert r['actual'] in m['quadruples']
                assert m['conditional_unique_topology'] in (None,r['actual'][0])
                assert m['conditional_unique_channel'] in (None,r['actual'][1])
                assert m['conditional_unique_joint_state'] in (None,r['actual'][:2])
                assert m['conditional_unique_category'] in (None,r['category'])
                assert m['conditional_unique_quadruple'] in (None,r['actual'])
                assert not m['conditional_hidden_dependency_required'] or r['actual'][0]!='nominal'
                assert not m['conditional_channel_compromise_required'] or r['actual'][1]!='intact'
                assert not m['conditional_bias_required'] or r['actual'][2]!='no_bias'
                assert not m['conditional_reference_corruption_required'] or r['actual'][3]!='valid_reference'
                if m['conditional_local_measurement_error_required']:
                    assert set(lab['local_error_events']) & {f"{e['kind']}:{e['source']}:{e['target']}" for e in schedules[r['case']][mode]}
                assert all(y is None or y==ref['observable_truth'][p] for p,y in m['consensus'].items())
            # Preserve digest and counts rather than duplicating long survivor catalogs in all shards.
            m['actual_survived']=r['actual'] in m['quadruples'];m['survivor_count']=len(m['quadruples'])
            m['survivor_sha256']=_digest(m.pop('quadruples'))
    valid=[r for r in rows if r['within_model']]
    return {'worlds':len(cases),'terminal_checks':len(rows)*len(MODES),'prefix_checks':sum(r['prefix_checks'] for r in rows),
            'design_pair_checks':plan_checks,'frontier_points_checked':frontier_checks,'direct_pair_checks':sum(r['pair_checks'] for r in rows),
            'state_checks':sum(r['state_checks'] for r in rows),'trusted_e057_equivalence_checks':len(rows),'designs':designs,
            'valid':summarize(valid),'intact':summarize([r for r in valid if r['actual'][1]=='intact']),
            'compromised':summarize([r for r in valid if r['actual'][1]!='intact']),
            'by_channel':{ch:summarize([r for r in valid if r['actual'][1]==ch]) for ch in sorted({r['actual'][1] for r in valid})},
            'masked_primary':summarize([r for r in valid if r['actual']==['hidden_shared','flip_primary','bias_a','valid_reference']]),
            'false_primary':summarize([r for r in valid if r['actual']==['nominal','flip_primary','no_bias','bad_a']]),
            'stress':{s:summarize([r for r in rows if r['scenario']==s]) for s in ('masked_contrasts','forged_contrasts','point_overflow')},'rows':rows}


if __name__=='__main__':
    report={'schema':1,'experiment':'E-058','scope':'conditional_provenance_integrity_only','calibration':evaluate('calibration'),
            'test':evaluate('test'),**dict.fromkeys(GUARDS,False)}
    for split in ('calibration','test'):
        rows=report[split].pop('rows');report[split]['row_artifacts']=[]
        for size in (2,3,4):
            part=[r for r in rows if r['case'].startswith(f'n{size}_')]
            for i in range(0,len(part),66):
                name=f'provenance_integrity_{split}_n{size}_part{i//66:02d}_v1.json'
                payload={'schema':1,'experiment':'E-058','split':split,'features':size,'rows':part[i:i+66]}
                (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
                report[split]['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    for split in ('calibration','test'):
        for key in ('valid','intact','compromised','by_channel','masked_primary','false_primary','stress'):
            print(split,key,json.dumps(report[split][key],sort_keys=True))
