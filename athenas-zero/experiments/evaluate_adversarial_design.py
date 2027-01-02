"""Independent response-word and direct replay oracle E-060."""
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_design import prepare,assess,MODES,GUARDS,PROPERTIES
from athenas_zero.adversarial_certification import prepare as old_prepare,assess as old_assess
from evaluate_dependency_audit import base_oracle
from evaluate_provenance_integrity import predict,caps_for

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data'/'adversarial_design_v1';OUT=ROOT/'experiments'/'results'/'adversarial_design_v1.json'
def run(fn,*objs):return fn(*(v for obj in objs for v in (obj,_digest(obj))))
def load(path):return json.loads(path.read_text())
def truth(q):return tuple(v!=n for v,n in zip(q,('nominal','intact','no_bias','valid_reference')))


def structure(case,prior):
    d=case['design'];ext=case['extension'];env=case['envelope']
    tops={x['id']:x for x in d['dependency_design']['topologies']};chans={x['id']:x for x in d['channel_profiles']}
    contrasts={x['id']:x for x in d['contrasts']};caps=caps_for(d);caps['validation','e060_additional']=0
    lanes={e['target']:(e['phase'],e['source']) for e in prior['binding']['schedule'] if e['kind'] in ('provenance','contrast')}
    base=tuple(lanes);cands={a['id']:a for a in ext['candidates']};lanes.update({p:('validation','e060_additional') for p in cands})
    groups={g['id']:(g['cost'],set(g['targets'])) for g in env['groups']}
    groups.update({g['id']:(g['cost'],set()) for g in ext['groups']})
    for p,a in cands.items():
        for g in a['group_ids']:groups[g][1].add(p)
    feasible=[]
    for flags in product((0,1),repeat=len(groups)):
        chosen=[g for g,f in zip(sorted(groups),flags) if f]
        cost=sum(groups[g][0] for g in chosen)
        if cost<=env['max_budget']:feasible.append((cost,tuple(chosen),set().union(*(groups[g][1] for g in chosen))))
    feasible.sort(key=lambda x:x[:2])
    signatures={}
    for t,ch in product(sorted(tops),sorted(chans)):
        y={p:predict(tops[t],chans[ch],p,contrasts) for p in base}
        for p,a in cands.items():
            v=tops[t]['probe_predictions'][a['target']] if a['kind']=='replicate' else a['expected']
            y[p]=v^(ch in a['channel_flips'])
        signatures[t,ch]=y
    return base,cands,lanes,caps,feasible,signatures


@lru_cache(maxsize=128)
def direct_frontier(base,cands,caps,lanes,groups,signatures,budget):
    """Enumerate actual allowed error words (not pair-erasure constraints).
    For each acquisition subset, compare translated error sets by XOR membership."""
    caps=dict(caps);lanes=dict(lanes);signatures={s:dict(y) for s,y in signatures}
    candidate_costs=dict(cands);choices=[];checked=0;word_checks=0
    for n in range(len(cands)+1):
        for chosen in combinations(sorted(candidate_costs),n):
            cost=sum(candidate_costs[p] for p in chosen)
            if cost>budget:continue
            ids=base+chosen;idx={p:i for i,p in enumerate(ids)}
            # Enumerate local-error words directly by lane; then arbitrary words
            # on the failed group footprint. No engine Hamming criterion.
            local=[0]
            for lane,k in caps.items():
                members=[idx[p] for p in ids if lanes[p]==lane]
                ls=[sum(1<<i for i in a) for n0 in range(min(k,len(members))+1) for a in combinations(members,n0)]
                local=[a|b for a in local for b in ls]
            errors=set(local)
            footprints={tuple(sorted(idx[p] for p in fp if p in idx)) for fp in groups}
            for footprint in footprints:
                arbitrary=[sum(1<<i for i,f in zip(footprint,flags) if f) for flags in product((0,1),repeat=len(footprint))]
                errors.update(a^b for a in local for b in arbitrary)
            sig={s:sum(int(y[p])<<idx[p] for p in ids) for s,y in signatures.items()}
            crit=total=crit0=total0=0;local_set=set(local);mem={}
            for a,b in combinations(sig,2):
                diff=sig[a]^sig[b]
                if diff not in mem:
                    mem[diff]=(not any((v^diff) in errors for v in errors),not any((v^diff) in local_set for v in local_set));word_checks+=1
                robust,nominal=mem[diff];important=(a[0]=='nominal',a[1]=='intact')!=(b[0]=='nominal',b[1]=='intact')
                total+=robust;crit+=robust and important;total0+=nominal;crit0+=nominal and important;checked+=1
            choices.append((cost,chosen,crit,total,crit0,total0))
    def extract(offset):
        frontier=[];prev=None
        for ceiling in range(budget+1):
            best=min((x for x in choices if x[0]<=ceiling),key=lambda x:(-x[offset],-x[offset+1],x[0],x[1]))
            score=best[offset:offset+2]
            if score!=prev:frontier.append({'acquisition_cost':best[0],'critical_pairs_separated':score[0],'all_pairs_separated':score[1],'selected_ids':list(best[1])});prev=score
        return frontier
    return extract(2),extract(4),choices,checked,word_checks


def verify_plan(case,prior,plan,mode,struct):
    base,cands,lanes,caps,feasible,sig=struct
    fr,fn,choices,pairs,word_checks=direct_frontier(base,tuple((p,a['cost']) for p,a in sorted(cands.items())),
        tuple(caps.items()),tuple(sorted(lanes.items())),tuple(tuple(sorted(f[2])) for f in feasible),
        tuple((s,tuple(sorted(y.items()))) for s,y in sorted(sig.items())),case['extension']['acquisition_budget'])
    assert fr==plan['robust_frontier'] and fn==plan['zero_failure_frontier']
    chosen=plan['binding']['selected_ids']
    expected=fr[-1]['selected_ids'] if mode=='robust_optimal' else fn[-1]['selected_ids'] if mode=='zero_failure_optimal' else sorted(p for p in cands if cands[p]['role']=='ordinary') if mode=='ordinary_fixed' else []
    assert chosen==expected
    cost,_,c,t,c0,t0=next(x for x in choices if list(x[1])==chosen)
    assert (cost,c,t,c0,t0)==(plan['additional_cost'],plan['robust_critical_pairs_separated'],plan['robust_all_pairs_separated'],plan['zero_failure_critical_pairs_separated'],plan['zero_failure_all_pairs_separated'])
    assert plan['binding']['schedule'][:len(prior['binding']['schedule'])]==prior['binding']['schedule']
    assert plan['total_experimental_cost']==prior['total_experimental_cost']+cost
    ids=set(base)|set(chosen);fs={f[1]:f[2] for f in feasible}
    assert len(plan['unseparated_critical_pair_witnesses'])==plan['critical_pairs_total']-c
    assert len({(tuple(w['left']),tuple(w['right'])) for w in plan['unseparated_critical_pair_witnesses']})==plan['critical_pairs_total']-c
    for w in plan['unseparated_critical_pair_witnesses']:
        assert set(w['common_response'])==ids
        for side in ('left','right'):
            state=tuple(w[side]);erased=fs[tuple(w[side+'_failed_groups'])]
            assert all(sum(w['common_response'][p]!=sig[state][p] for p in ids-erased if lanes[p]==lane)<=k for lane,k in caps.items())
    return pairs,word_checks


def verify_replay(case,plan,t,r,struct,cache):
    base,cands,lanes,caps,feasible,sig=struct
    events=[(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    static=[(e,y) for e,y in events if e['kind'] not in ('provenance','contrast','additional')]
    signals={e['target']:y for e,y in events if e['kind'] in ('provenance','contrast','additional')}
    d=case['design']['dependency_design'];tops={z['id']:z for z in d['topologies']}
    actual_states=[];quad=[];checks=0;pair_checks=0
    static_key=tuple((e['kind'],e['target'],e['source'],e['phase'],y) for e,y in static)
    for (tid,cid),word in sorted(sig.items()):
        good=[]
        for cost,picked,erased in feasible:
            residual={lane:sorted(p for p,y in signals.items() if lanes[p]==lane and p not in erased and y!=word[p]) for lane in caps}
            checks+=1
            if all(len(residual[l])<=k for l,k in caps.items()):good.append((cost,picked,residual))
        minimum=None;pairs=[];vals=None
        if good:
            cost,ids,res=min(good,key=lambda x:x[:2]);minimum={'cost':cost,'failed_group_ids':list(ids),
                     'residual_discrepancies':[{'phase':p,'mechanism':m,'cap':k,'targets':res[p,m]} for (p,m),k in caps.items()]}
            key=(tid,static_key)
            if key not in cache:
                cache[key]=base_oracle({'contract':case['contract'],'design':d},tops[tid],static)
                pair_checks+=len(d['reference_design']['base_design']['profiles'])*len(d['reference_design']['reference_profiles'])
            pairs,vals=cache[key]
            quad.extend((tid,cid,q['bias_id'],q['reference_id'],vals) for q in pairs)
        actual_states.append({'topology_id':tid,'channel_id':cid,'minimum_failure_within_budget':minimum,
                              'compatible_base_pairs':pairs,'conditional_observable_consensus':vals})
    assert r['states']==actual_states
    complete=len(events)==len(plan['binding']['schedule']);props={}
    for i,k in enumerate(PROPERTIES):
        bits={truth(q[:4])[i] for q in quad}
        props[k]='await_measurements' if not complete else {frozenset():'no_compatible_model',frozenset({0}):'certified_false',
            frozenset({1}):'certified_true',frozenset({0,1}):'ambiguous'}[frozenset(bits)]
    assert r['properties']==props and r['compatible_quadruple_count']==len(quad)
    pts={p['id']:set() for p in case['contract']['points'] if p['role']!='reserved'}
    if complete:
        for *_,v in quad:
            for p,y in v.items():pts[p].update((0,1) if y is None else (y,))
    assert r['conditional_observable_consensus']=={p:next(iter(v)) if len(v)==1 else None for p,v in pts.items()}
    assert r['complete']==complete and r['spent']==sum(e['cost'] for e,_ in events)
    assert r['next_observation']==(None if complete else plan['binding']['schedule'][len(events)]) and not any(r[k] for k in GUARDS)
    assert r['terminal_certification_sha256']==(_digest({'schema':1,'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(t),
            'states':actual_states,'properties':props,'consensus':r['conditional_observable_consensus']}) if complete else None)
    return [list(q[:4]) for q in quad],checks,pair_checks


def replay(case,prior,plans,struct,name,values,prefix):
    a=tuple(case[k] for k in ('contract','design','policy','envelope','extension'))
    modes={};cache={};checks=pair_checks=prefix_checks=0
    for mode,plan in plans.items():
        args=(*a,case['strategies'][mode]);schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if prefix:
            for n in sorted({0,min(len(schedule)-1,len(prior['binding']['schedule']))}):
                pt={**t,'observations':obs[:n]};r=run(assess,*args,pt);_,c,p=verify_replay(case,plan,pt,r,struct,cache)
                checks+=c;pair_checks+=p;prefix_checks+=1
        r=run(assess,*args,t);q,c,p=verify_replay(case,plan,t,r,struct,cache);checks+=c;pair_checks+=p
        if mode=='base_only':
            old=run(old_assess,*a[:4],{**t,'binding_sha256':prior['binding_sha256']})
            f=old['budget_frontier'][-1]
            assert f['properties']==r['properties'] and f['conditional_observable_consensus']==r['conditional_observable_consensus']
            assert f['compatible_quadruple_count']==len(q)
            old_q=[[s['topology_id'],s['channel_id'],z['bias_id'],z['reference_id']] for s in old['states']
                   if s['minimum_failure'] is not None and s['minimum_failure']['cost']<=case['envelope']['max_budget'] for z in s['compatible_base_pairs']]
            assert old_q==q
        modes[mode]={'properties':r['properties'],'consensus':r['conditional_observable_consensus'],'quadruples':q,'cost':r['spent'],'additional_cost':plan['additional_cost']}
    return {'case':case['id'],'scenario':name,'methods':modes,'subset_state_checks':checks,'base_pair_checks':pair_checks,'prefix_checks':prefix_checks}


def summary(rows):
    result={'histories':len(rows),'methods':{}}
    for mode in MODES:
        counts=dict(correct=0,wrong=0,ambiguous=0,no_model=0,truth_survived=0,histories_wrong=0,histories_no_model=0,
                    all_four_correct=0,cost=0,additional_cost=0)
        per={p:dict(correct=0,wrong=0,ambiguous=0,no_model=0) for p in PROPERTIES}
        for row in rows:
            m=row['methods'][mode];right=bad=0
            for k,y in zip(PROPERTIES,truth(row['actual'])):
                v=m['properties'][k]
                if v.startswith('certified_'):
                    key='correct' if (v=='certified_true')==y else 'wrong';right+=key=='correct';bad+=key=='wrong'
                else:key='ambiguous' if v=='ambiguous' else 'no_model'
                counts[key]+=1;per[k][key]+=1
            counts['truth_survived']+=row['actual'] in m['quadruples'];counts['histories_wrong']+=bool(bad)
            counts['histories_no_model']+=not m['quadruples'];counts['all_four_correct']+=right==4
            counts['cost']+=m['cost'];counts['additional_cost']+=m['additional_cost']
        result['methods'][mode]={**counts,'per_property':per}
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[];designs={};pairs=words=0
    for case in cases:
        a=tuple(case[k] for k in ('contract','design','policy','envelope','extension'));prior=run(old_prepare,*a[:4]);struct=structure(case,prior)
        plans={m:run(prepare,*a,case['strategies'][m]) for m in MODES}
        for m,p in plans.items():
            n,k=verify_plan(case,prior,p,m,struct);pairs+=n;words+=k
        designs[case['id']]={m:{k:p[k] for k in ('robust_critical_pairs_separated','robust_all_pairs_separated','zero_failure_critical_pairs_separated',
           'zero_failure_all_pairs_separated','additional_cost','robust_frontier','zero_failure_frontier')} for m,p in plans.items()}
        for name,values in sorted(outcomes[case['id']].items()):
            rows.append(replay(case,prior,plans,struct,name,values,case['id'].endswith('w00') and name=='new_paths_double'))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for row in rows:
        ref=refs[row['case']];row.update(ref['scenarios'][row['scenario']])
        if row['within_budget']:
            for m in row['methods'].values():
                assert row['actual'] in m['quadruples']
                assert all(not v.startswith('certified_') or (v=='certified_true')==y for v,y in zip(m['properties'].values(),truth(row['actual'])))
                assert all(y is None or y==ref['observable_truth'][p] for p,y in m['consensus'].items())
    report={'worlds':len(cases),'histories':len(rows),'terminal_checks':len(rows)*len(MODES),'prefix_checks':sum(r['prefix_checks'] for r in rows),
            'design_pair_subset_checks_replayed':pairs,'distinct_error_word_pair_checks_replayed':words,
            'direct_subset_state_checks':sum(r['subset_state_checks'] for r in rows),'direct_base_pair_checks':sum(r['base_pair_checks'] for r in rows),
            'E059_equivalence':len(rows),'designs':designs,'covered':summary([r for r in rows if r['within_budget']]),
            'covered_attacks':summary([r for r in rows if r['within_budget'] and r['injected_failure_cost']>0]),
            'ordinary':summary([r for r in rows if r['within_budget'] and r['injected_failure_cost']==0]),
            'outside':summary([r for r in rows if not r['within_budget']]),
            'by_scenario':{n:summary([r for r in rows if r['scenario']==n]) for n in sorted({r['scenario'] for r in rows})},'row_artifacts':[]}
    for row in rows:
        for m in row['methods'].values():m['quadruple_count']=len(m['quadruples']);m['quadruple_sha256']=_digest(m.pop('quadruples'))
    for size in (2,3,4):
        selected=[r for r in rows if r['case'].startswith(f'n{size}_')]
        for i in range(0,len(selected),40):
            name=f'adversarial_design_{split}_n{size}_part{i//40:02d}_v1.json'
            payload={'schema':1,'experiment':'E-060','split':split,'rows':selected[i:i+40]}
            (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n')
            report['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    return report


if __name__=='__main__':
    report={'schema':1,'experiment':'E-060','scope':'conditional_adversarial_design_only',**{s:evaluate(s) for s in ('calibration','test')},**dict.fromkeys(GUARDS,False)}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
    for s in ('calibration','test'):
        for k in ('covered','covered_attacks','ordinary','outside'):print(s,k,json.dumps(report[s][k],sort_keys=True))
