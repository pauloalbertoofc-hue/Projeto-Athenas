"""E-043 factorial test of separate discovery and validation discrepancy budgets."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from athenas_zero.induction import propose as exact_propose
from athenas_zero.robust_validation import plan as prior_plan
from athenas_zero.joint_induction import propose as joint_propose, plan as joint_plan
from athenas_zero.portuguese import _digest
from evaluate_induction import oracle, signature
from evaluate_robust_validation import independent_tree, label, score, groups
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/joint_induction_v1'
OUT=ROOT/'experiments/results'
POLICIES={'exact_both':(0,0),'validation_only':(0,1),'discovery_only':(1,0),'joint':(1,1)}
SCENARIOS={'clean':(0,0),'discovery_error':(1,0),'validation_error':(0,1),'both_errors':(1,1)}
STRESSES={'two_discovery':(2,0),'two_validation':(0,2),'wildcard':(1,1)}


def read(name,split):
    return json.loads((DATA/f'{name}_{split}.json').read_text())


def prepare(c,d_errors,d_cap,full):
    d={**c['discovery'],'observations':[dict(x) for x in c['discovery']['observations']]}
    for x in sorted(d['observations'],key=lambda x:x['point'])[:d_errors]:x['observed']^=1
    cp,dp=c['contract_sha256'],_digest(d)
    policy={'schema':1,'kind':'bounded_discovery','contract_sha256':cp,'max_discovery_errors':d_cap}
    pp=_digest(policy)
    if d_cap:
        r=joint_propose(c['contract'],cp,d,dp,policy,pp)
        assert r['grammar_candidate_count']==len(full)
    else:r=exact_propose(c['contract'],cp,d,dp)
    obs={x['point']:x['observed'] for x in d['observations']}
    expected={t:sum(dict(t)[p]!=y for p,y in obs.items()) for t in full}
    expected={t:k for t,k in expected.items() if k<=d_cap}
    assert {signature(t['predictions']) for t in r['proposal']['candidates']}==set(expected)
    if d_cap:
        for t in r['proposal']['candidates']:assert t['discovery_discrepancies']==expected[signature(t['predictions'])]
        assert r['excluded_by_discovery_count']==len(full)-len(expected)
    for k in ('validation_outcomes_used','reserved_outcomes_used','hypothesis_truth_verified','new_hypothesis_promoted'):
        assert r[k] is False
    return {'case':c,'discovery':d,'discovery_sha256':dp,'policy':policy,'policy_sha256':pp,'proposal':r,
            'expected':expected,'d_cap':d_cap,'d_errors':d_errors}


def design_for(p,v_cap,wildcard=False):
    c=p['case'];patterns=list(c['outside_patterns'])
    if wildcard:patterns.append({'id':'wildcard','predictions':dict.fromkeys(c['costs'])})
    return {'schema':1,'kind':'robust_validation_design','contract_sha256':c['contract_sha256'],
            'proposal_sha256':p['proposal']['proposal_sha256'],'strategy':'minimax','budget':c['budget'],
            'costs':c['costs'],'max_errors':v_cap,'outside_patterns':patterns}


def invoke(p,d,t):
    c=p['case'];r=p['proposal']
    args=[c['contract'],c['contract_sha256'],p['discovery'],p['discovery_sha256']]
    if p['d_cap']:args.extend((p['policy'],p['policy_sha256']))
    args.extend((r['proposal'],r['proposal_sha256'],d,_digest(d),t,_digest(t)))
    return (joint_plan if p['d_cap'] else prior_plan)(*args)


def simulate(prepared,d,tree,source,errors):
    r=prepared["proposal"]
    tables,s,remaining,counts,score,branch,worst,choose=tree
    budget=d['budget'];initial=worst(s,remaining,budget)
    joint=bool(prepared['d_cap'])
    t={'schema':1,'design_sha256':_digest(d),'observations':[]};flips=0;queries=0
    while True:
        q=invoke(prepared,d,t);queries+=1
        k,e=counts(s)
        known={name for (typ,name),allow in s if typ=='known'}
        outside={name for (typ,name),allow in s if typ=='outside'}
        assert set(q['known_survivor_ids'])==known
        assert q['known_survivor_count']==k
        assert set(q['outside_survivor_ids'])==outside and q['outside_survivor_count']==e
        assert q['coverage']==label(k,e)
        assert q['singleton_under_envelope']==(k==1 and not e)
        assert q['guarded_singleton_under_envelope']==(k==1 and not e and bool(d['outside_patterns']))
        assert q['unique_supported_conditionally']==(k==1 and not e and not remaining and bool(d['outside_patterns']))
        obs={x['point']:x['observed'] for x in t['observations']}
        for typ,key in tables:
            actual=(q['validation_discrepancies' if joint else 'known_discrepancies'] if typ=='known' else q['outside_discrepancies'])[key]
            assert actual==sum(tables[typ,key][p] is not None and tables[typ,key][p]!=y for p,y in obs.items())
        if d['strategy']=='minimax':
            assert q['minimax_worst_terminal_score']==list(worst(s,remaining,budget))
        assert q['pending_validation_point_ids']==sorted(remaining)
        assert q['balance']==budget and q['spent']==d['budget']-budget and budget>=0
        assert q['validation_complete']==(not remaining)
        for flag in ('reserved_outcomes_used','observations_acquired','policy_chronology_verified',
                     'validation_independence_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            assert q[flag] is False
        assert not q['outside_coverage_verified']
        if joint:
            assert not q['discovery_error_bound_verified'] and not q['validation_error_bound_verified'] and not q['joint_error_budget_pooled']
            assert q['max_discovery_errors']==prepared['d_cap'] and q['max_validation_errors']==d['max_errors']
            assert q['discovery_discrepancies']=={'h_'+_digest(dict(t)):v for t,v in prepared['expected'].items()}
        else:assert not q['error_bound_verified']
        for p in r['proposal']['reserved_point_ids']:
            ys={tables['known',h][p] for h in known}
            assert q['reserved_consensus_predictions'][p]==(next(iter(ys)) if not e and len(ys)==1 else None)
        p=choose(s,remaining,budget)
        if p is None:
            assert q['next_observation'] is None
            break
        assert q['status']=='request_observation'
        b=[branch(s,p,y) for y in (0,1)]
        expected=[]
        for y,x in enumerate(b):
            bk,be=counts(x);expected.append({'observed':y,'known_remaining':bk,'outside_remaining':be,'coverage':label(bk,be)})
        assert q['next_observation']=={'point':p,'cost':d['costs'][p],'branches':expected}
        y=source[p]
        if flips<errors:
            y^=1;flips+=1
        t['observations'].append({'point':p,'observed':y});s=b[y]
        remaining=remaining-{p};budget-=d['costs'][p]
    assert score(s)<=initial
    return {'known':sorted(known),'outside':sorted(outside),'initial_worst':list(initial),'terminal_score':list(score(s)),
            'coverage':label(k,e),'cost':q['spent'],'observations':t['observations'],'flips':flips,
            'complete':q['validation_complete'],'consensus':q['reserved_consensus_predictions'],
            'status':q['status'],'decision_checks':queries,'proposal_sha256':r['proposal_sha256'],
            'proposal_count':len(prepared['expected']),'discovery_errors':prepared['d_errors'],'discovery_cap':prepared['d_cap'],
            'validation_cap':d['max_errors'],'design_sha256':_digest(d),'transcript_sha256':_digest(t)}


def write_example(prepared,design,write):
    root=ROOT/'examples/joint_induction'
    p=prepared;r=p['proposal'];c=p['case']
    t={'schema':1,'design_sha256':_digest(design),'observations':[]}
    for name,obj in [('contract',c['contract']),('discovery',p['discovery']),('discovery_policy',p['policy']),
                     ('proposal',r['proposal']),('design',design),('transcript',t)]:
        write_or_verify(root/f'{name}.json',obj,write)
        file=root/f'{name}.sha256';content=_digest(obj)+'\n'
        if write:file.write_text(content)
        else:assert file.read_text()==content


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    report={'schema':1,'experiment':'E-043','frozen_sha256':{name:sha256((ROOT/'src/athenas_zero'/f'{name}.py').read_bytes()).hexdigest()
              for name in ('induction','validation_design','robust_validation')},
            'phase_order':'all proposals/designs fixed before simulator; all trajectories before truth scoring','splits':{}}
    prepared={};data={};runs={}
    for split in ('calibration','test'):
        ds=read('cases',split);data[split]=ds
        for c in ds['cases']:
            full=oracle(c['contract'],{'observations':[]},'structured')
            proposals={(n,cap):prepare(c,n,cap,full) for n in (0,1) for cap in (0,1)}
            if c['family']=='known_base':proposals[2,1]=prepare(c,2,1,full)
            cases={}
            for scenario,(de,ve) in SCENARIOS.items():
                cases[scenario]={m:(proposals[de,dc],design_for(proposals[de,dc],vc),ve)
                                 for m,(dc,vc) in POLICIES.items()}
            if c['family']=='known_base':
                for scenario,(de,ve) in STRESSES.items():
                    p=proposals[de,1];cases[scenario]={'joint':(p,design_for(p,1,scenario=='wildcard'),ve)}
            checked=set()
            for policies in cases.values():
                for p,d,_ in policies.values():
                    if _digest(d) not in checked:
                        q=invoke(p,d,{'schema':1,'design_sha256':_digest(d),'observations':[]})
                        assert q['steps']==[]
                        checked.add(_digest(d))
            prepared[c['id']]=(full,cases)
    for split,ds in data.items():
        outcomes=read('outcomes',split);sources={x['id']:x['outcomes'] for x in outcomes['outcomes']}
        for c in ds['cases']:
            full,cases=prepared[c['id']];source=sources[c['id']]
            trees={};episodes={}
            for scenario,policies in cases.items():
                episodes[scenario]={}
                for m,(p,d,ve) in policies.items():
                    pin=_digest(d)
                    if pin not in trees:trees[pin]=independent_tree(set(p['expected']),d)
                    episodes[scenario][m]=simulate(p,d,trees[pin],source,ve)
            runs[c['id']]=episodes
            if c['id']=='test_interaction_00':
                p,d,_=cases['both_errors']['joint'];write_example(p,d,args.write_report)
        print('finished trajectories',split,flush=True)
    # Reference reading starts after every prospective trajectory in both splits.
    for split,ds in data.items():
        refs_doc=read('references',split);refs={x['id']:x for x in refs_doc['references']}
        summaries={s:defaultdict(list) for s in SCENARIOS};rep={s:defaultdict(list) for s in SCENARIOS}
        outside={s:defaultdict(list) for s in SCENARIOS};declared={s:defaultdict(list) for s in SCENARIOS}
        unmodeled={s:defaultdict(list) for s in SCENARIOS};stress={s:defaultdict(list) for s in STRESSES}
        coherent=defaultdict(list);details=[];observably_covered=defaultdict(int)
        for c in ds['cases']:
            cid=c['id'];ref=refs[cid];truth=ref['truth'];target=signature(truth)
            full,cases=prepared[cid];representable=ref['representable'];assert (target in full)==representable
            matching={p['id'] for p in c['outside_patterns'] if all(y is None or truth[k]==y for k,y in p['predictions'].items())}
            if c['family']=='declared_outside':assert matching
            observably_covered[c['family']]+=bool(matching)
            detail={'id':cid,'family':c['family'],'representable':representable,'external_ideal_matches':sorted(matching),
                    'grammar_count':len(full),'scenarios':{}}
            for scenario,policies in runs[cid].items():
                detail['scenarios'][scenario]={}
                for m,row in policies.items():
                    p,d,ve=cases[scenario][m]
                    result={**score(row,truth),'truth_in_proposal':target in p['expected'],
                            'proposal_count':len(p['expected']),'discovery_errors':p['d_errors']}
                    detail['scenarios'][scenario][m]={**row,**result}
                    within_d=p['d_errors']<=p['d_cap'];within_v=row['flips']<=d['max_errors']
                    if representable:
                        assert result['truth_in_proposal']==within_d
                        assert result['truth_retained']==(within_d and within_v)
                        if within_d and within_v:
                            assert not result['singleton_false'] and not result['outside_only']
                    else:assert not result['truth_retained'] and not result['truth_in_proposal']
                    if matching and within_v:
                        assert matching<=set(row['outside'])
                        if not representable:assert not result['singleton_false']
                    if scenario in SCENARIOS:
                        summaries[scenario][m].append(result)
                        (rep if representable else outside)[scenario][m].append(result)
                        if not representable:(declared if c['family']=='declared_outside' else unmodeled)[scenario][m].append(result)
                    else:
                        stress[scenario][m].append(result)
                        if scenario=='wildcard':
                            assert 'wildcard' in row['outside'] and not result['known_only'] and not result['singleton_correct'] and not result['singleton_false']
                        elif scenario=='two_discovery':assert not result['truth_in_proposal'] and not result['truth_retained']
                        else:
                            assert row['flips']==2 and not result['truth_retained']
                    if c['family']=='known_base' and scenario=='clean':
                        altered=dict(truth);altered[p['proposal']['proposal']['reserved_point_ids'][0]]^=1
                        assert signature(altered) not in full
                        coherent[m].append(score(row,altered))
            details.append(detail)
        summary={'worlds':len(details),'oracle_equal_worlds':len(details),'policies':{s:groups(v) for s,v in summaries.items()},
                 'representable':{s:groups(v) for s,v in rep.items()},'outside':{s:groups(v) for s,v in outside.items()},
                 'declared_outside':{s:groups(v) for s,v in declared.items()},'unmodeled_outside':{s:groups(v) for s,v in unmodeled.items()},
                 'observable_ideal_external_match':dict(observably_covered),'stresses':{s:groups(v) for s,v in stress.items()},
                 'coherent_outside_stress':groups(coherent),
                 'checks':{'family_discrepancies_and_all_decisions_match_oracle':True,
                           'representable_truth_preserved_iff_both_bounds_hold':True,
                           'external_ideal_match_preserved_under_validation_bound':True,
                           'phase_budgets_not_pooled':True,'replay_budget_partition_and_no_promotion':True},
                 'cases_sha256':_digest(ds),'outcomes_sha256':_digest(read('outcomes',split)),'references_sha256':_digest(refs_doc)}
        report['splits'][split]=summary
        for family in sorted({x['family'] for x in details}):
            write_or_verify(OUT/f'joint_induction_{split}_{family}_v1.json',
                            {'experiment':'E-043','split':split,'family':family,'cases':[x for x in details if x['family']==family]},args.write_report)
        print(split,{s:{m:(a['truth_in_proposal'],a['truth_retained'],a['singleton_correct'],a['singleton_false'],a['proposal_count']) for m,a in v.items()} for s,v in summary['policies'].items()},flush=True)
    write_or_verify(OUT/'joint_induction_v1.json',report,args.write_report)


if __name__=='__main__':main()
