"""E-061 independent union-of-words and direct table replay oracle."""
from itertools import combinations,product
from pathlib import Path
from functools import lru_cache
import json
from athenas_zero.portuguese import _digest
from athenas_zero.structural_robustness import prepare,assess,PROPERTIES,GUARDS
from athenas_zero.adversarial_design import prepare as old_prepare,assess as old_assess
from athenas_zero.adversarial_certification import prepare as e059_prepare
from evaluate_adversarial_design import structure as old_structure,direct_frontier,truth
from evaluate_dependency_audit import base_oracle

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data'/'structural_robustness_v1';OUT=ROOT/'experiments'/'results'/'structural_robustness_v1.json'
METHODS=('separated_fixed','partial_fixed','partial_optimal','full_fixed','full_optimal')
def run(fn,*objs):return fn(*(x for o in objs for x in (o,_digest(o))))
def load(path):return json.loads(path.read_text())


def structure(case,prior):
    base,cands,lanes,caps,_,signatures=old_structure(case,prior)
    groups={g['id']:(g['cost'],set(g['targets'])) for g in case['envelope']['groups']}
    groups.update({g['id']:(g['cost'],set()) for g in case['extension']['groups']})
    for p,a in cands.items():
        for g in a['group_ids']:groups[g][1].add(p)
    feasible={}
    for s in case['catalog']['structures']:
        gs={**groups,**{g['id']:(g['cost'],set(g['targets'])) for g in s['added_groups']}}
        result=[]
        for word in product((0,1),repeat=len(gs)):
            picked=tuple(g for g,f in zip(sorted(gs),word) if f);cost=sum(gs[g][0] for g in picked)
            if cost<=case['envelope']['max_budget']:
                result.append((cost,picked,set().union(*(gs[g][1] for g in picked))))
        feasible[s['id']]=sorted(result,key=lambda x:x[:2])
    return base,cands,lanes,caps,feasible,signatures


@lru_cache(maxsize=128)
def error_words(ids,lanes,caps,footprints):
    lanes=dict(lanes);caps=dict(caps);idx={p:i for i,p in enumerate(ids)};local=[0]
    for lane,k in caps.items():
        positions=[idx[p] for p in ids if lanes[p]==lane]
        words=[sum(1<<i for i in s) for n in range(min(k,len(positions))+1) for s in combinations(positions,n)]
        local=[a|b for a in local for b in words]
    result=set()
    for fp in {tuple(sorted(idx[p] for p in fp if p in idx)) for fp in footprints}:
        arbitrary=[sum(1<<i for i,f in zip(fp,flags) if f) for flags in product((0,1),repeat=len(fp))]
        result.update(a^b for a in local for b in arbitrary)
    return frozenset(result)


def verify_plan(case,prior,old,plan,mode,struct):
    base,cands,lanes,caps,feasible,sig=struct;active=case['strategies'][mode]['structure_ids']
    footprints=tuple(sorted(set(tuple(sorted(f[2])) for s in active for f in feasible[s])))
    fr,_,choices,pairs,word_checks=direct_frontier(base,tuple((p,a['cost']) for p,a in sorted(cands.items())),tuple(caps.items()),
              tuple(sorted(lanes.items())),footprints,tuple((s,tuple(sorted(y.items()))) for s,y in sorted(sig.items())),case['extension']['acquisition_budget'])
    assert fr==plan['frontier'];chosen=plan['binding']['selected_ids']
    assert chosen==(old['binding']['selected_ids'] if case['strategies'][mode]['mode']=='fixed_e060' else fr[-1]['selected_ids'])
    cost,_,c,t,_,_=next(x for x in choices if list(x[1])==chosen)
    assert (cost,c,t)==(plan['additional_cost'],plan['union_critical_pairs_separated'],plan['union_all_pairs_separated'])
    assert plan['binding']['schedule'][:len(prior['binding']['schedule'])]==prior['binding']['schedule']
    assert plan['total_experimental_cost']==prior['total_experimental_cost']+cost
    ids=base+tuple(chosen);err={s:error_words(ids,tuple(sorted(lanes.items())),tuple(caps.items()),
                     tuple(tuple(sorted(f[2])) for f in feasible[s])) for s in active}
    allwords=set().union(*err.values());words={s:sum(int(y[p])<<i for i,p in enumerate(ids)) for s,y in sig.items()}
    by={s:dict(critical_pairs_separated=0,all_pairs_separated=0) for s in active};cross=critical_cross=0;unresolved=set()
    for a,b in combinations(words,2):
        diff=words[a]^words[b];critical=(a[0]=='nominal',a[1]=='intact')!=(b[0]=='nominal',b[1]=='intact')
        own={s:not any((v^diff) in ws for v in ws) for s,ws in err.items()}
        for s,yes in own.items():by[s]['all_pairs_separated']+=yes;by[s]['critical_pairs_separated']+=yes and critical
        overlap=any((v^diff) in allwords for v in allwords)
        if overlap and all(own.values()):cross+=1;critical_cross+=critical
        if overlap and critical:unresolved.add((a,b))
    assert plan['per_structure_separation']==by
    assert (plan['cross_structure_only_overlap_pairs'],plan['cross_structure_only_overlap_critical_pairs'])==(cross,critical_cross)
    fs={s:{f[1]:f[2] for f in feasible[s]} for s in active};seen=set()
    for w in plan['unseparated_critical_pair_witnesses']:
        assert set(w['common_response'])==set(ids);seen.add((tuple(w['left']),tuple(w['right'])))
        for side in ('left','right'):
            state=tuple(w[side]);s=w[side+'_structure'];erased=fs[s][tuple(w[side+'_failed_groups'])]
            assert all(sum(w['common_response'][p]!=sig[state][p] for p in set(ids)-erased if lanes[p]==lane)<=k for lane,k in caps.items())
    assert seen==unresolved and len(seen)==len(plan['unseparated_critical_pair_witnesses'])
    return pairs,word_checks,len(words)*(len(words)-1)//2


def summarize_oracle(qs,pts,complete):
    props={}
    for i,p in enumerate(PROPERTIES):
        vals={truth(q)[i] for q,_ in qs}
        props[p]='await_measurements' if not complete else {frozenset():'no_compatible_model',frozenset({0}):'certified_false',
            frozenset({1}):'certified_true',frozenset({0,1}):'ambiguous'}[frozenset(vals)]
    poss={p:set() for p in pts}
    if complete:
        for _,v in qs:
            for p,y in v.items():poss[p].update((0,1) if y is None else (y,))
    return {'compatible_quadruple_count':len({q for q,_ in qs}),'properties':props,
            'conditional_observable_consensus':{p:next(iter(v)) if len(v)==1 else None for p,v in poss.items()}}


def verify_replay(case,plan,t,r,struct,cache):
    base,cands,lanes,caps,feasible,sig=struct;active=plan['binding']['active_structure_ids']
    events=[(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    static=[(e,y) for e,y in events if e['kind'] not in ('provenance','contrast','additional')]
    signals={e['target']:y for e,y in events if e['kind'] in ('provenance','contrast','additional')}
    d=case['design']['dependency_design'];tops={z['id']:z for z in d['topologies']}
    static_key=tuple((e['kind'],e['target'],e['source'],e['phase'],y) for e,y in static)
    states=[];per={s:[] for s in active};allq=[];checks=pair_checks=0
    for (tid,cid),word in sorted(sig.items()):
        minima={}
        for s in active:
            accepted=[]
            for cost,picked,erased in feasible[s]:
                residual={lane:sorted(p for p,y in signals.items() if lanes[p]==lane and p not in erased and y!=word[p]) for lane in caps}
                checks+=1
                if all(len(residual[l])<=k for l,k in caps.items()):accepted.append((cost,picked,residual))
            if not accepted:minima[s]=None
            else:
                cost,ids,res=min(accepted,key=lambda x:x[:2])
                minima[s]={'cost':cost,'failed_group_ids':list(ids),'residual_discrepancies':[
                    {'phase':p,'mechanism':m,'cap':k,'targets':res[p,m]} for (p,m),k in caps.items()]}
        pairs=[];vals=None
        if any(v is not None for v in minima.values()):
            key=(tid,static_key)
            if key not in cache:
                cache[key]=base_oracle({'contract':case['contract'],'design':d},tops[tid],static)
                pair_checks+=len(d['reference_design']['base_design']['profiles'])*len(d['reference_design']['reference_profiles'])
            pairs,vals=cache[key];qs=[((tid,cid,q['bias_id'],q['reference_id']),vals) for q in pairs];allq+=qs
            for s,v in minima.items():
                if v is not None:per[s]+=qs
        states.append({'topology_id':tid,'channel_id':cid,'minimum_failure_by_structure':minima,
                       'compatible_base_pairs':pairs,'conditional_observable_consensus':vals})
    assert r['states']==states;complete=len(events)==len(plan['binding']['schedule'])
    pts=[p['id'] for p in case['contract']['points'] if p['role']!='reserved']
    joint=summarize_oracle(allq,pts,complete);by={s:summarize_oracle(q,pts,complete) for s,q in per.items()}
    assert all(r[k]==v for k,v in joint.items()) and r['per_structure_results']==by
    assert r['compatible_structure_ids']==[s for s,qs in per.items() if qs]
    assert r['structure_contingent_properties']==[k for k,v in joint['properties'].items() if v=='ambiguous' and any(q['properties'][k].startswith('certified_') for q in by.values())]
    assert r['complete']==complete and r['spent']==sum(e['cost'] for e,_ in events)
    assert r['next_observation']==(None if complete else plan['binding']['schedule'][len(events)]) and not any(r[k] for k in GUARDS)
    assert r['terminal_certification_sha256']==(_digest({'schema':1,'binding_sha256':plan['binding_sha256'],'transcript_sha256':_digest(t),
            'states':states,'joint':joint,'per_structure':by}) if complete else None)
    return sorted({q for q,_ in allq}),{s:sorted({q for q,_ in qs}) for s,qs in per.items()},checks,pair_checks


def replay(case,prior,old,plans,struct,name,values,prefix):
    a=tuple(case[k] for k in ('contract','design','policy','envelope','extension','catalog'));methods={};cache={};checks=pair_checks=prefix_checks=0
    for mode,plan in plans.items():
        args=(*a,case['strategies'][mode]);schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        if prefix:
            for n in (0,len(prior['binding']['schedule'])):
                if n==len(schedule):continue
                pt={**t,'observations':obs[:n]};r=run(assess,*args,pt);_,_,c,p=verify_replay(case,plan,pt,r,struct,cache);checks+=c;pair_checks+=p;prefix_checks+=1
        r=run(assess,*args,t);q,per,c,p=verify_replay(case,plan,t,r,struct,cache);checks+=c;pair_checks+=p
        if mode=='separated_fixed':
            strat={'schema':1,'kind':'adversarial_design_strategy','extension_sha256':_digest(a[4]),'mode':'robust_optimal'}
            z=run(old_assess,*a[:5],strat,{**t,'binding_sha256':old['binding_sha256']})
            oq=sorted((s['topology_id'],s['channel_id'],p['bias_id'],p['reference_id']) for s in z['states'] for p in s['compatible_base_pairs'])
            assert oq==q and z['properties']==r['properties'] and z['conditional_observable_consensus']==r['conditional_observable_consensus']
        methods[mode]={'properties':r['properties'],'consensus':r['conditional_observable_consensus'],'quadruples':[list(x) for x in q],
                       'per_structure_quadruples':{s:[list(x) for x in qs] for s,qs in per.items()},
                       'contingent':r['structure_contingent_properties'],'cost':r['spent'],'additional_cost':plan['additional_cost']}
    # Same observations under the three fixed policies, and nested structures.
    fixed=[methods[m] for m in ('separated_fixed','partial_fixed','full_fixed')]
    for small,large in zip(fixed,fixed[1:]):
        assert {tuple(q) for q in small['quadruples']}<={tuple(q) for q in large['quadruples']}
        if small['quadruples']:
            assert all(not v.startswith('certified_') or v==small['properties'][p] for p,v in large['properties'].items())
    return {'case':case['id'],'scenario':name,'methods':methods,'subset_state_checks':checks,'base_pair_checks':pair_checks,'prefix_checks':prefix_checks}


def summary(rows):
    result={'histories':len(rows),'methods':{}}
    for mode in METHODS:
        counts=dict(correct=0,wrong=0,ambiguous=0,no_model=0,truth_survived=0,histories_wrong=0,
                    histories_no_model=0,structure_contingent=0,cost=0,additional_cost=0)
        per={p:dict(correct=0,wrong=0,ambiguous=0,no_model=0) for p in PROPERTIES}
        for row in rows:
            m=row['methods'][mode];bad=0
            for k,y in zip(PROPERTIES,truth(row['actual'])):
                v=m['properties'][k]
                if v.startswith('certified_'):key='correct' if (v=='certified_true')==y else 'wrong';bad+=key=='wrong'
                else:key='ambiguous' if v=='ambiguous' else 'no_model'
                counts[key]+=1;per[k][key]+=1
            counts['truth_survived']+=row['actual'] in m['quadruples'];counts['histories_wrong']+=bool(bad)
            counts['histories_no_model']+=not m['quadruples'];counts['structure_contingent']+=len(m['contingent'])
            counts['cost']+=m['cost'];counts['additional_cost']+=m['additional_cost']
        result['methods'][mode]={**counts,'per_property':per}
    return result


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[];designs={};pairs=words=selected_pairs=0
    for case in cases:
        a=tuple(case[k] for k in ('contract','design','policy','envelope','extension','catalog'));prior=run(e059_prepare,*a[:4])
        old_strategy={'schema':1,'kind':'adversarial_design_strategy','extension_sha256':_digest(a[4]),'mode':'robust_optimal'}
        old=run(old_prepare,*a[:5],old_strategy);struct=structure(case,prior)
        plans={m:run(prepare,*a,case['strategies'][m]) for m in METHODS}
        for m,p in plans.items():
            n,k,t=verify_plan(case,prior,old,p,m,struct);pairs+=n;words+=k;selected_pairs+=t
        designs[case['id']]={m:{k:p[k] for k in ('union_critical_pairs_separated','union_all_pairs_separated','per_structure_separation',
                       'cross_structure_only_overlap_pairs','cross_structure_only_overlap_critical_pairs','additional_cost','frontier')} for m,p in plans.items()}
        for name,values in sorted(outcomes[case['id']].items()):
            rows.append(replay(case,prior,old,plans,struct,name,values,case['id'].endswith('w00') and name=='unmodeled_common_mode'))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for row in rows:
        ref=refs[row['case']];row.update(ref['scenarios'][row['scenario']])
        for m in row['methods'].values():
            if row['within_budget'] and row['actual_structure'] in m['per_structure_quadruples']:
                assert row['actual'] in m['per_structure_quadruples'][row['actual_structure']]
                assert all(not v.startswith('certified_') or (v=='certified_true')==y for v,y in zip(m['properties'].values(),truth(row['actual'])))
                assert all(y is None or y==ref['observable_truth'][p] for p,y in m['consensus'].items())
    report={'worlds':len(cases),'histories':len(rows),'terminal_checks':len(rows)*len(METHODS),'prefix_checks':sum(r['prefix_checks'] for r in rows),
          'design_pair_subset_checks_replayed':pairs,'error_word_difference_checks_replayed':words,'selected_pair_checks':selected_pairs,
          'direct_subset_state_checks':sum(r['subset_state_checks'] for r in rows),'direct_base_pair_checks':sum(r['base_pair_checks'] for r in rows),
          'E060_equivalence':len(rows),'designs':designs,'covered_full':summary([r for r in rows if r['within_budget']]),
          'covered_separated':summary([r for r in rows if r['within_budget'] and r['actual_structure']=='separated']),
          'covered_shared':summary([r for r in rows if r['within_budget'] and r['actual_structure']!='separated']),
          'outside':summary([r for r in rows if not r['within_budget']]),
          'by_scenario':{n:summary([r for r in rows if r['scenario']==n]) for n in sorted({r['scenario'] for r in rows})},'row_artifacts':[]}
    for row in rows:
        for m in row['methods'].values():
            m['quadruple_count']=len(m['quadruples']);m['quadruple_sha256']=_digest(m.pop('quadruples'))
            m['per_structure_quadruple_sha256']={s:_digest(qs) for s,qs in m.pop('per_structure_quadruples').items()}
    for size in (2,3,4):
        selected=[r for r in rows if r['case'].startswith(f'n{size}_')]
        for i in range(0,len(selected),36):
            name=f'structural_robustness_{split}_n{size}_part{i//36:02d}_v1.json'
            payload={'schema':1,'experiment':'E-061','split':split,'rows':selected[i:i+36]}
            (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n')
            report['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    return report


if __name__=='__main__':
    report={'schema':1,'experiment':'E-061','scope':'conditional_structural_robustness_only',
            **{s:evaluate(s) for s in ('calibration','test')},**dict.fromkeys(GUARDS,False)}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
    for s in ('calibration','test'):
        for k in ('covered_full','covered_separated','covered_shared','outside'):print(s,k,json.dumps(report[s][k],sort_keys=True))
