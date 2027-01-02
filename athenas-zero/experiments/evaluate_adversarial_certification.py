"""E-059 independent exhaustive oracle; truth labels read after replays."""
from itertools import product
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_certification import prepare, assess, PROPERTIES, GUARDS
from athenas_zero.provenance_integrity import prepare as prior_prepare, assess as prior_assess
from evaluate_dependency_audit import base_oracle
from evaluate_provenance_integrity import predict, caps_for

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'/'adversarial_certification_v1'
OUT = ROOT/'experiments'/'results'/'adversarial_certification_v1.json'


def load(path): return json.loads(path.read_text())
def run(fn,*objs): return fn(*(v for obj in objs for v in (obj,_digest(obj))))
def truth(q): return tuple(a!=b for a,b in zip(q,('nominal','intact','no_bias','valid_reference')))


def oracle(case,plan,t,result):
    c,d,envelope=case['contract'],case['design'],case['envelope'];dd=d['dependency_design']
    groups=sorted(envelope['groups'],key=lambda x:x['id']);caps=caps_for(d)
    tops={x['id']:x for x in dd['topologies']};channels={x['id']:x for x in d['channel_profiles']}
    contrasts={x['id']:x for x in d['contrasts']}
    observed=[(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    base=[(e,y) for e,y in observed if e['kind'] not in ('provenance','contrast')]
    markers=[(e,y) for e,y in observed if e['kind'] in ('provenance','contrast')]
    states=[];candidates=[];checks=0;pair_checks=0
    for tid,top in sorted(tops.items()):
        pairs,values=base_oracle({'contract':c,'design':dd},top,base)
        pair_checks+=len(dd['reference_design']['base_design']['profiles'])*len(dd['reference_design']['reference_profiles'])
        for cid,ch in sorted(channels.items()):
            valid=[]
            for flags in product((0,1),repeat=len(groups)):
                chosen=[g for f,g in zip(flags,groups) if f]
                # Explicit count of each non-erased mismatch by lane; no engine masks.
                erased={target for g in chosen for target in g['targets']}
                residual={(p,m):[] for p,m in caps}
                for e,y in markers:
                    if e['target'] not in erased and y!=predict(top,ch,e['target'],contrasts):
                        residual[e['phase'],e['source']].append(e['target'])
                checks+=1
                if all(len(residual[lane])<=cap for lane,cap in caps.items()):
                    valid.append((sum(g['cost'] for g in chosen),tuple(g['id'] for g in chosen),residual))
            minimum=None
            if valid:
                cost,ids,res=min(valid,key=lambda x:x[:2]);minimum={'cost':cost,'failed_group_ids':list(ids),
                    'residual_discrepancies':[{'phase':p,'mechanism':m,'targets':sorted(res[p,m]),'cap':k} for (p,m),k in caps.items()]}
                candidates.extend((cost,(tid,cid,r['bias_id'],r['reference_id']),list(ids),r,values) for r in pairs)
            states.append({'topology_id':tid,'channel_id':cid,'minimum_failure':minimum,
                           'compatible_base_pairs':pairs if minimum is not None else [],
                           'conditional_observable_consensus':values if minimum is not None else None})
    assert result['states']==states
    candidates.sort(key=lambda x:(x[0],x[1]));complete=len(observed)==len(plan['binding']['schedule'])
    assert result['complete']==complete
    frontier=[];minima=[]
    for i,key in enumerate(PROPERTIES):
        wit={}
        for v in (False,True):
            eligible=[x for x in candidates if truth(x[1])[i]==v]
            if not eligible:wit[v]=None
            else:
                cost,q,ids,r,_=eligible[0];wit[v]={'cost':cost,'quadruple':list(q),'failed_group_ids':ids,
                                                 'observable_truth_witness':r['observable_truth_witness']}
        minima.append({'property':key,'minimum_false':wit[False],'minimum_true':wit[True]})
    assert result['property_minimum_witnesses']==minima
    for b in range(envelope['max_budget']+1):
        survivors=[x for x in candidates if x[0]<=b]
        props={}
        for i,key in enumerate(PROPERTIES):
            bits={truth(x[1])[i] for x in survivors}
            props[key]='await_measurements' if not complete else {frozenset():'no_compatible_model',
                frozenset({True}):'certified_true',frozenset({False}):'certified_false',
                frozenset({False,True}):'ambiguous'}[frozenset(bits)]
        points={p['id']:set() for p in c['points'] if p['role']!='reserved'}
        if complete:
            for x in survivors:
                for p,y in x[4].items():points[p].update((0,1) if y is None else (y,))
        frontier.append({'failure_budget':b,'compatible_quadruple_count':len(survivors),
                         'compatible_joint_state_count':len({x[1][:2] for x in survivors}),'properties':props,
                         'conditional_observable_consensus':{p:next(iter(v)) if len(v)==1 else None for p,v in points.items()}})
    assert result['budget_frontier']==frontier
    assert result['next_observation']==(None if complete else plan['binding']['schedule'][len(observed)])
    assert result['spent']==sum(e['cost'] for e,_ in observed) and not any(result[k] for k in GUARDS)
    assert result['terminal_certification_sha256']==(_digest({'schema':1,'binding_sha256':plan['binding_sha256'],
          'transcript_sha256':_digest(t),'envelope_sha256':_digest(envelope),'states':states,'minima':minima,'frontier':frontier}) if complete else None)
    for a,b in zip(frontier,frontier[1:]):
        assert a['compatible_quadruple_count']<=b['compatible_quadruple_count']
        if a['compatible_quadruple_count']:
            assert all(not v.startswith('certified_') or a['properties'][k]==v for k,v in b['properties'].items())
    return candidates,checks,pair_checks


def replay(case,plan,old_plan,scenario,values,do_prefix):
    a=(case['contract'],case['design'],case['policy'],case['envelope']);schedule=plan['binding']['schedule']
    observations=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
    t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':observations}
    checks=pair_checks=prefix=0
    if do_prefix:
        for k in (0,sum(e['phase']=='discovery' for e in schedule)):
            pref={**t,'observations':observations[:k]};r=run(assess,*a,pref)
            _,n,m=oracle(case,plan,pref,r);checks+=n;pair_checks+=m;prefix+=1
            assert r['status']=='await_measurements' and all(v=='await_measurements' for f in r['budget_frontier'] for v in f['properties'].values())
    r=run(assess,*a,t);candidates,n,m=oracle(case,plan,t,r);checks+=n;pair_checks+=m
    old=run(prior_assess,*a[:3],{**t,'binding_sha256':old_plan['binding_sha256']})
    zero=sorted(x[1] for x in candidates if x[0]==0)
    old_q=sorted((row['topology_id'],row['channel_id'],p['bias_id'],p['reference_id'])
                 for row in old['states'] for p in row['compatible_pairs'])
    assert zero==old_q
    for prop,old_key in zip(PROPERTIES,('conditional_hidden_dependency_required','conditional_channel_compromise_required',
                                       'conditional_bias_required','conditional_reference_corruption_required')):
        assert (r['budget_frontier'][0]['properties'][prop]=='certified_true')==old[old_key]
    assert r['budget_frontier'][0]['conditional_observable_consensus']==old['conditional_observable_consensus']
    return {'case':case['id'],'scenario':scenario,'cost':r['spent'],'contrast_cost':plan['contrast_cost'],
            'frontier':r['budget_frontier'],'minima':r['property_minimum_witnesses'],
            'candidates':[[x[0],list(x[1])] for x in candidates],'subset_checks':checks,'base_pair_checks':pair_checks,
            'prefix_checks':prefix}


def summarize(rows):
    out={'histories':len(rows),'budgets':{}}
    for b in range(3):
        stats=dict(certified_correct=0,certified_wrong=0,ambiguous=0,no_model=0,truth_survived=0,
                   histories_wrong=0,histories_all_correct=0,unique_quadruple_correct=0,unique_quadruple_wrong=0,
                   histories_no_model=0,experimental_cost=0,contrast_cost=0)
        per={p:dict(correct=0,wrong=0,ambiguous=0,no_model=0) for p in PROPERTIES}
        for row in rows:
            f=row['frontier'][b];actual=row['actual'];wrong=correct=0
            for key,lab in zip(PROPERTIES,truth(actual)):
                decision=f['properties'][key]
                if decision.startswith('certified_'):
                    ok=(decision=='certified_true')==lab
                    stats['certified_correct' if ok else 'certified_wrong']+=1;per[key]['correct' if ok else 'wrong']+=1
                    correct+=int(ok);wrong+=int(not ok)
                else:
                    k='ambiguous' if decision=='ambiguous' else 'no_model';stats[k]+=1;per[key][k]+=1
            stats['histories_wrong']+=bool(wrong);stats['histories_all_correct']+=correct==4
            stats['histories_no_model']+=not f['compatible_quadruple_count']
            survived=any(c<=b and q==actual for c,q in row['candidates']);stats['truth_survived']+=survived
            if f['compatible_quadruple_count']==1:stats['unique_quadruple_correct' if survived else 'unique_quadruple_wrong']+=1
            stats['experimental_cost']+=row['cost'];stats['contrast_cost']+=row['contrast_cost']
        out['budgets'][str(b)]={**stats,'per_property':per}
    return out


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    for case in cases:
        a=(case['contract'],case['design'],case['policy'],case['envelope'])
        plan=run(prepare,*a);old=run(prior_prepare,*a[:3])
        assert plan['binding']['schedule']==old['binding']['schedule'] and plan['total_experimental_cost']==old['total_cost']
        for scenario,values in sorted(outcomes[case['id']].items()):
            rows.append(replay(case,plan,old,scenario,values,case['id'].endswith('w00') and scenario in ('forged_contrasts','mixed_double')))
        print(split,case['id'],flush=True)
    refs=load(DATA/f'references_{split}.json')
    for row in rows:
        ref=refs[row['case']];lab=ref['scenarios'][row['scenario']];row.update(lab)
        for b,f in enumerate(row['frontier']):
            if not lab['outside_base_assumptions'] and lab['injected_failure_cost']<=b:
                assert any(c<=b and q==lab['actual'] for c,q in row['candidates'])
                assert all(not v.startswith('certified_') or (v=='certified_true')==y for v,y in zip(f['properties'].values(),truth(lab['actual'])))
                assert all(y is None or y==ref['observable_truth'][p] for p,y in f['conditional_observable_consensus'].items())
    report={'worlds':len(cases),'histories':len(rows),'terminal_checks':len(rows),'prefix_checks':sum(r['prefix_checks'] for r in rows),
            'independent_subset_state_checks':sum(r['subset_checks'] for r in rows),
            'direct_base_pair_checks':sum(r['base_pair_checks'] for r in rows),'zero_budget_E058_equivalence':len(rows),
            'ordinary':summarize([r for r in rows if r['injected_failure_cost']==0 and not r['outside_base_assumptions']]),
            'covered':summarize([r for r in rows if r['within_budget']]),
            'covered_attacks':summarize([r for r in rows if r['within_budget'] and r['injected_failure_cost']>0]),
            'by_scenario':{s:summarize([r for r in rows if r['scenario']==s]) for s in sorted({r['scenario'] for r in rows})},
            'outside':summarize([r for r in rows if not r['within_budget']]),'row_artifacts':[]}
    for row in rows:
        row['candidate_cost_count']=len(row['candidates']);row['candidate_cost_sha256']=_digest(row.pop('candidates'))
    for size in (2,3,4):
        selected=[r for r in rows if r['case'].startswith(f'n{size}_')]
        for i in range(0,len(selected),48):
            name=f'adversarial_certification_{split}_n{size}_part{i//48:02d}_v1.json'
            payload={'schema':1,'experiment':'E-059','split':split,'rows':selected[i:i+48]}
            (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n')
            report['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    return report


if __name__=='__main__':
    report={'schema':1,'experiment':'E-059','scope':'conditional_adversarial_certification_only',
            **{split:evaluate(split) for split in ('calibration','test')},**dict.fromkeys(GUARDS,False)}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
    for split in ('calibration','test'):
        for k in ('covered','ordinary','covered_attacks','outside'):
            print(split,k,json.dumps(report[split][k],sort_keys=True))
