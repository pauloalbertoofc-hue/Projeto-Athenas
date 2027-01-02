"""E-062 independent binary-subset and table oracle; matched fixed acquisition."""
from itertools import product
from pathlib import Path
from collections import Counter
import json
from athenas_zero.portuguese import _digest
from athenas_zero.failure_sensitivity import prepare, assess, GUARDS, PROPERTIES
from athenas_zero.structural_robustness import prepare as old_prepare, assess as old_assess
from athenas_zero.adversarial_certification import prepare as e059_prepare
from evaluate_adversarial_design import structure, truth
from evaluate_dependency_audit import base_oracle
from evaluate_structural_robustness import summarize_oracle

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'/'failure_sensitivity_v1'
OUT = ROOT/'experiments'/'results'/'failure_sensitivity_v1.json'
KEYS = ('contract','design','policy','envelope','extension','catalog','strategy')


def run(fn, *objs):
    return fn(*(v for obj in objs for v in (obj, _digest(obj))))


def load(p):
    return json.loads(p.read_text())


def oracle_structure(c, prior):
    _, cands, lanes, caps, _, sig = structure(c, prior)
    groups = {g['id']: (g['cost'], set(g['targets'])) for g in c['envelope']['groups']}
    groups.update({g['id']: (g['cost'], set()) for g in c['extension']['groups']})
    for p, a in cands.items():
        for g in a['group_ids']:
            groups[g][1].add(p)
    feasible = {}
    for s in sorted(c['catalog']['structures'], key=lambda z:z['id']):
        gs = {**groups, **{g['id']: (g['cost'], set(g['targets'])) for g in s['added_groups']}}
        rows = []
        for flags in product((0, 1), repeat=len(gs)):
            picked = tuple(g for g, f in zip(sorted(gs), flags) if f)
            cost = sum(gs[g][0] for g in picked)
            if cost <= c['sensitivity']['horizon']:
                rows.append((cost, picked, set().union(*(gs[g][1] for g in picked))))
        feasible[s['id']] = sorted(rows, key=lambda x:x[:2])
    return lanes, caps, sig, feasible


def verify(c, plan, t, r, struct, cache):
    lanes, caps, sig, feasible = struct
    events = [(e,o['observed']) for e,o in zip(plan['binding']['schedule'],t['observations'])]
    static = [(e,y) for e,y in events if e['kind'] not in ('provenance','contrast','additional')]
    signals = {e['target']:y for e,y in events if e['kind'] in ('provenance','contrast','additional')}
    static_key = tuple((e['kind'],e['target'],e['source'],e['phase'],y) for e,y in static)
    d = c['design']['dependency_design']
    tops = {p['id']:p for p in d['topologies']}
    candidates = {}
    states = []
    subset_checks = base_checks = 0
    for (tid,cid), pred in sorted(sig.items()):
        mismatch = {lane:{p for p,y in signals.items() if lanes[p]==lane and y!=pred[p]} for lane in caps}
        minima = {}
        for s, rows in feasible.items():
            choices = []
            for cost, picked, footprint in rows:
                residual = {lane:miss-footprint for lane,miss in mismatch.items()}
                subset_checks += 1
                if all(len(residual[lane])<=k for lane,k in caps.items()):
                    choices.append((cost,picked,residual))
            if choices:
                k,picked,residual=min(choices,key=lambda x:x[:2])
                minima[s]={'cost':k,'failed_group_ids':list(picked),'residual_discrepancies':[
                    {'phase':ph,'mechanism':m,'cap':cap,'targets':sorted(residual[ph,m])} for (ph,m),cap in caps.items()]}
            else:
                minima[s]=None
        pairs,vals=[],None
        options=[(x['cost'],s,x) for s,x in minima.items() if x is not None]
        if options:
            key=(tid,static_key)
            if key not in cache:
                cache[key]=base_oracle({'contract':c['contract'],'design':d},tops[tid],static)
                base_checks+=len(d['reference_design']['base_design']['profiles'])*len(d['reference_design']['reference_profiles'])
            pairs, maybe=cache[key]
            if pairs:
                vals=maybe
                cost,sid,w=min(options,key=lambda x:x[:2])
                for pair in pairs:
                    q=(tid,cid,pair['bias_id'],pair['reference_id'])
                    candidates[q]=(cost,sid,w,vals)
        states.append({'topology_id':tid,'channel_id':cid,'minimum_failure_by_structure':minima,
                       'compatible_base_pairs':pairs,'conditional_observable_consensus':vals})
    assert states==r['states']
    complete=len(events)==len(plan['binding']['schedule'])
    pts=[p['id'] for p in c['contract']['points'] if p['role']!='reserved']
    frontier=[];sets=[]
    for b in range(plan['horizon']+1):
        qs=[(q,x[3]) for q,x in candidates.items() if x[0]<=b]
        sets.append({q for q,_ in qs})
        frontier.append({'failure_budget':b,**summarize_oracle(qs,pts,complete)})
    assert all(a<=b for a,b in zip(sets,sets[1:]))
    nominal=plan['nominal_budget'];baseline=frontier[nominal]['properties']
    for level in frontier:
        sel={}
        for p,v in baseline.items():
            other=level['properties'][p]
            if v=='no_compatible_model':
                sel[p]='abstain_no_nominal_model'
            elif v in ('certified_true','certified_false') and other!=v:
                sel[p]='abstain_fragile'
            else:
                sel[p]=v
        level['selective_properties']=sel if level['failure_budget']>=nominal else None
    assert r['budget_frontier']==frontier and r['baseline_properties']==baseline
    assert r['guarded_properties']==frontier[plan['guard_budget']]['selective_properties']
    for i,p in enumerate(PROPERTIES):
        row=r['property_margins'][p];v=baseline[p]
        if v not in ('certified_true','certified_false'):
            assert row=={'status':v,'minimum_opposing_cost':None,'margin':None,'margin_lower_bound':None,'opposing_witness':None}
            continue
        opponents=[(x[0],q,x[1],x[2]) for q,x in candidates.items() if truth(q)[i]!=(v=='certified_true')]
        if opponents:
            cost,q,sid,w=min(opponents,key=lambda x:x[:3])
            assert cost>nominal
            assert row=={'status':'exact_within_horizon','minimum_opposing_cost':cost,'margin':cost-nominal,
                         'margin_lower_bound':cost-nominal,'opposing_witness':{'quadruple':list(q),'structure_id':sid,**w}}
        else:
            assert row=={'status':'right_censored','minimum_opposing_cost':None,'margin':None,
                         'margin_lower_bound':plan['horizon']-nominal+1,'opposing_witness':None}
    assert r['complete']==complete and r['spent']==sum(e['cost'] for e,_ in events)
    assert r['next_observation']==(None if complete else plan['binding']['schedule'][len(events)])
    assert not any(r[k] for k in GUARDS)
    assert r['terminal_sensitivity_sha256']==(_digest({k:v for k,v in r.items() if k!='terminal_sensitivity_sha256'}) if complete else None)
    return sets, subset_checks, base_checks


def summarize(rows):
    totals={'histories':len(rows),'cost':sum(r['cost'] for r in rows),'guards':{},'truth_survived_by_budget':{}}
    for b in range(5):
        totals['truth_survived_by_budget'][str(b)]=sum(r['truth_survived'][b] for r in rows)
    for b in (2,3,4):
        counts=Counter(dict(correct=0,wrong=0,ambiguous=0,fragile=0,no_nominal_model=0,histories_wrong=0))
        margins=Counter()
        for r in rows:
            wrong=False
            for k,y in zip(PROPERTIES,truth(r['actual'])):
                v=r['guards'][str(b)][k]
                if v.startswith('certified_'):
                    key='correct' if (v=='certified_true')==y else 'wrong'
                    wrong |= key=='wrong'
                else:
                    key={'ambiguous':'ambiguous','abstain_fragile':'fragile','abstain_no_nominal_model':'no_nominal_model'}[v]
                counts[key]+=1
                if b==2 and v.startswith('certified_'):
                    m=r['margins'][k];mkey=str(m['minimum_opposing_cost']) if m['minimum_opposing_cost'] is not None else 'above_horizon'
                    margins[mkey]+=1
            counts['histories_wrong']+=wrong
        totals['guards'][str(b)]={**counts,'issued':counts['correct']+counts['wrong'],
                                 'coverage_numerator':counts['correct']+counts['wrong'],'coverage_denominator':4*len(rows)}
        if b==2:
            totals['nominal_countermodel_cost_histogram']=dict(sorted(margins.items()))
    return totals


def evaluate(split):
    cases=load(DATA/f'cases_{split}.json');outcomes=load(DATA/f'outcomes_{split}.json');rows=[]
    checked=base_checked=prefix_count=0
    for c in cases:
        args=tuple(c[k] for k in KEYS)
        old=run(old_prepare,*args);p=run(prepare,*args,c['sensitivity'])
        prior=run(e059_prepare,*args[:4]);struct=oracle_structure(c,prior);cache={}
        assert old['binding']['schedule']==p['binding']['schedule']
        assert p['binding']['structural_binding_sha256']==old['binding_sha256']
        assert p['feasible_subsets_by_structure']=={s:len(f) for s,f in struct[-1].items()}
        for name,values in sorted(outcomes[c['id']].items()):
            obs=[{'measurement_id':e['id'],'observed':values[f"{e['kind']}:{e['source']}:{e['target']}"]} for e in p['binding']['schedule']]
            t={'schema':1,'binding_sha256':old['binding_sha256'],'observations':obs}
            r=run(assess,*args,c['sensitivity'],t)
            sets,n,k=verify(c,p,t,r,struct,cache);checked+=n;base_checked+=k
            baseline=run(old_assess,*args,t)
            oq={(x['topology_id'],x['channel_id'],b['bias_id'],b['reference_id']) for x in baseline['states'] for b in x['compatible_base_pairs']}
            assert oq==sets[p['nominal_budget']] and baseline['properties']==r['baseline_properties']
            assert baseline['conditional_observable_consensus']==r['budget_frontier'][p['nominal_budget']]['conditional_observable_consensus']
            if c['id'].endswith('w00') and name=='common_plus_old_overlimit':
                for n in (0,len(prior['binding']['schedule'])):
                    pt={**t,'observations':obs[:n]}
                    pr=run(assess,*args,c['sensitivity'],pt);_,n0,k0=verify(c,p,pt,pr,struct,cache)
                    checked+=n0;base_checked+=k0;prefix_count+=1
            rows.append({'case':c['id'],'scenario':name,'cost':r['spent'],
                         'guards':{str(z['failure_budget']):z['selective_properties'] for z in r['budget_frontier'] if z['selective_properties'] is not None},
                         'relaxed':{str(z['failure_budget']):z['properties'] for z in r['budget_frontier']},
                         'margins':r['property_margins'],'sets':sets})
        print(split,c['id'],flush=True)
    # Labels are opened only after every assessment and oracle in this split.
    refs=load(DATA/f'references_{split}.json')
    for r in rows:
        label=refs[r['case']]['scenarios'][r['scenario']]
        r.update(label);sets=r.pop('sets');q=tuple(r['actual'])
        r['truth_survived']=[q in qs for qs in sets]
        r['quadruple_counts']=[len(qs) for qs in sets]
        r['quadruple_sha256']=[_digest([list(q) for q in sorted(qs)]) for qs in sets]
        if not r['outside_base_assumptions']:
            for b in range(5):
                if r['injected_failure_cost']<=b:
                    assert r['truth_survived'][b]
                    assert all(not v.startswith('certified_') or (v=='certified_true')==y for v,y in zip(r['relaxed'][str(b)].values(),truth(q)))
                    if b>=2:
                        assert all(not v.startswith('certified_') or (v=='certified_true')==y for v,y in zip(r['guards'][str(b)].values(),truth(q)))
    eligible=[r for r in rows if not r['outside_base_assumptions']]
    report={'worlds':len(cases),'histories':len(rows),'terminal_checks':len(rows),'E061_equivalence':len(rows),'prefix_checks':prefix_count,
            'direct_subset_state_checks':checked,'direct_base_pair_checks':base_checked,
            'all':summarize(rows),'covered_nominal':summarize([r for r in eligible if r['injected_failure_cost']<=2]),
            'cost3':summarize([r for r in eligible if r['injected_failure_cost']==3]),
            'cost4':summarize([r for r in eligible if r['injected_failure_cost']==4]),
            'outside_base':summarize([r for r in rows if r['outside_base_assumptions']]),
            'outside_nominal':summarize([r for r in rows if not r['within_budget']]),
            'row_artifacts':[]}
    for i in range(0,len(rows),30):
        name=f'failure_sensitivity_{split}_part{i//30:02d}_v1.json'
        payload={'schema':1,'experiment':'E-062','split':split,'rows':rows[i:i+30]}
        (OUT.parent/name).write_text(json.dumps(payload,sort_keys=True,separators=(',',':'))+'\n')
        report['row_artifacts'].append({'filename':name,'sha256':_digest(payload),'histories':len(payload['rows'])})
    return report


if __name__=='__main__':
    report={'schema':1,'experiment':'E-062','scope':'conditional_failure_sensitivity_only',
            **{s:evaluate(s) for s in ('calibration','test')},**dict.fromkeys(GUARDS,False)}
    OUT.write_text(json.dumps(report,sort_keys=True,separators=(',',':'))+'\n')
    for s in ('calibration','test'):
        for k in ('covered_nominal','cost3','cost4','outside_base','outside_nominal','all'):
            print(s,k,json.dumps(report[s][k],sort_keys=True))
