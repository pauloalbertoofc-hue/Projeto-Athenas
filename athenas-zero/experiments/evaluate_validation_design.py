"""E-041: prospective replay vs exhaustive set-based decision trees."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from athenas_zero.induction import propose,validate
from athenas_zero.validation_design import plan,STRATEGIES
from athenas_zero.portuguese import _digest
from evaluate_induction import oracle,signature
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/validation_design_v1'
OUT=ROOT/'experiments/results'


def read(name,split):
    return json.loads((DATA/f'{name}_{split}.json').read_text())


def make_design(case,pin,strategy):
    return {'schema':1,'kind':'budgeted_validation_design','contract_sha256':case['contract_sha256'],
            'proposal_sha256':pin,'strategy':strategy,'budget':case['budget'],'costs':case['costs']}


def independent_tree(tables,costs):
    """Explicit sets of complete tables; traverse all feasible decision trees.
    No bitmask or decision helper from the evaluated module."""
    @lru_cache(None)
    def branches(s,p):
        return tuple(frozenset(t for t in s if dict(t)[p]==y) for y in (0,1))

    def immediate(s,p):
        return max(map(len,branches(s,p)))

    @lru_cache(None)
    def worst(s,r,b,policy):
        p=choice(s,r,b,policy)
        if p is None:return len(s)
        return max(worst(t,r-{p},b-costs[p],policy) for t in branches(s,p))

    def choice(s,r,b,policy):
        possible=[p for p in r if costs[p]<=b]
        if not s or not possible:return None
        def rank(p):
            tie=(immediate(s,p),costs[p],p)
            if policy=='fixed':return (costs[p],p)
            if policy=='greedy':
                return (-Fraction(len(s)-immediate(s,p),costs[p]), *tie)
            return (max(worst(t,r-{p},b-costs[p],policy) for t in branches(s,p)),*tie)
        return min(possible,key=rank)
    return choice,worst,branches


def invoke(case,r,design,transcript):
    return plan(case['contract'],case['contract_sha256'],case['discovery'],case['discovery_sha256'],
                r['proposal'],r['proposal_sha256'],design,_digest(design),transcript,_digest(transcript))


def simulate(case,r,design,expected,source,tree,noise=False):
    transcript={'schema':1,'design_sha256':_digest(design),'observations':[]}
    choice,worst,branches=tree
    policy=design['strategy'];s=frozenset(expected);remaining=frozenset(design['costs']);balance=design['budget']
    initial_worst=worst(s,remaining,balance,policy)
    while True:
        q=invoke(case,r,design,transcript)
        actual={signature(c['predictions']) for c in r['proposal']['candidates'] if c['id'] in q['survivor_ids']}
        assert actual==s and q['survivor_count']==len(s)
        assert q['balance']==balance and q['spent']==design['budget']-balance and balance>=0
        assert q['pending_validation_point_ids']==sorted(remaining)
        assert q['validation_complete']==(not remaining)
        assert q['unique_supported_conditionally']==(len(s)==1 and not remaining)
        assert q['singleton_under_family']==(len(s)==1)
        for k in ('reserved_outcomes_used','observations_acquired','validation_independence_verified',
                  'policy_chronology_verified','family_complete_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            assert q[k] is False
        for p in r['proposal']['reserved_point_ids']:
            ys={dict(t)[p] for t in s}
            assert q['reserved_consensus_predictions'][p]==(next(iter(ys)) if len(ys)==1 else None)
        p=choice(s,remaining,balance,policy)
        if policy=='minimax':
            assert q['minimax_worst_terminal_survivors']==worst(s,remaining,balance,policy)
        else:assert q['minimax_worst_terminal_survivors'] is None
        if p is None:
            assert q['next_observation'] is None
            break
        assert q['status']=='request_observation'
        bs=branches(s,p)
        assert q['next_observation']=={'point':p,'cost':design['costs'][p],'branch_survivor_counts':list(map(len,bs))}
        # Simulated acquisition strictly after selection. Never pass source to plan.
        y=source[p]
        if noise and not transcript['observations']:y^=1
        transcript['observations'].append({'point':p,'observed':y})
        s=bs[y];remaining=remaining-{p};balance-=design['costs'][p]
    return q,transcript,s,initial_worst


def score(q,s,truth):
    target=signature(truth);cons=q['reserved_consensus_predictions'];covered=[p for p,y in cons.items() if y is not None]
    return {'survivors':len(s),'truth_retained':target in s,'singleton_correct':len(s)==1 and target in s,
            'singleton_false':len(s)==1 and target not in s,'refuted':not s,'ambiguous':len(s)>1,
            'validation_complete':q['validation_complete'],'reserved_total':len(cons),
            'reserved_covered':len(covered),'reserved_correct':sum(cons[p]==truth[p] for p in covered)}


def metric(q,transcript,s,w,truth):
    return {**score(q,s,truth),'cost':q['spent'],'observations':len(transcript['observations']),'worst_residual':w}


def aggregate(rows):
    return {'worlds':len(rows),**{k:sum(x[k] for x in rows) for k in rows[0]}}


def write_example(case,r,d,t,write):
    folder=ROOT/'examples/validation_design'
    for name,obj in [('contract',case['contract']),('discovery',case['discovery']),('proposal',r['proposal']),('design',d),('transcript',t)]:
        write_or_verify(folder/f'{name}.json',obj,write)
        path=folder/f'{name}.sha256';content=_digest(obj)+'\n'
        if write:path.write_text(content)
        else:assert path.read_text()==content


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    report={'schema':1,'experiment':'E-041','frozen_induction_sha256':sha256((ROOT/'src/athenas_zero/induction.py').read_bytes()).hexdigest(),
            'phase_order':'all proposals and empty histories; simulator selected responses; complete reference scoring last',
            'splits':{}}
    prepared={};runs={};datasets={}
    for split in ('calibration','test'):
        ds=read('cases',split);datasets[split]=ds
        for c in ds['cases']:
            r=propose(c['contract'],c['contract_sha256'],c['discovery'],c['discovery_sha256'])
            expected=oracle(c['contract'],c['discovery'],'structured')
            assert {signature(x['predictions']) for x in r['proposal']['candidates']}==expected
            designs={m:make_design(c,r['proposal_sha256'],m) for m in STRATEGIES}
            tree=independent_tree(expected,c['costs'])
            for d in designs.values():
                q=invoke(c,r,d,{'schema':1,'design_sha256':_digest(d),'observations':[]})
                assert q['steps']==[]
            prepared[c['id']]=(r,expected,designs,tree)
    for split,ds in datasets.items():
        outcomes=read('outcomes',split);sources={x['id']:x['outcomes'] for x in outcomes['outcomes']}
        for c in ds['cases']:
            r,e,designs,tree=prepared[c['id']];source=sources[c['id']]
            run={m:simulate(c,r,d,e,source,tree) for m,d in designs.items()}
            assert run['minimax'][3]<=min(run['fixed'][3],run['greedy'][3])
            # Full-validation diagnostic costs exceed the cap in this corpus.
            all_obs=[{'point':p,'observed':source[p]} for p in sorted(source)]
            v={'schema':1,'contract_sha256':c['contract_sha256'],'proposal_sha256':r['proposal_sha256'],'observations':all_obs}
            q=validate(c['contract'],c['contract_sha256'],c['discovery'],c['discovery_sha256'],r['proposal'],r['proposal_sha256'],v,_digest(v))
            full={t for t in e if all(dict(t)[p]==y for p,y in source.items())}
            assert {signature(x['predictions']) for x in r['proposal']['candidates'] if x['id'] in q['survivor_ids']}==full
            assert sum(c['costs'].values())>c['budget']
            run['full']=(q,v,full,0)
            noisy={m:simulate(c,r,d,e,source,tree,noise=True) for m,d in designs.items()} if c['family']=='known_base' else {}
            runs[c['id']]=(run,noisy)
            if c['id']=='test_interaction_00':
                t={'schema':1,'design_sha256':_digest(designs['minimax']),'observations':[]}
                write_example(c,r,designs['minimax'],t,args.write_report)
    # Truth paths are read only after all runs (including simulated noise).
    for split,ds in datasets.items():
        refs_doc=read('references',split);refs={x['id']:x for x in refs_doc['references']}
        all_rows=defaultdict(list);rep=defaultdict(list);out=defaultdict(list)
        families=defaultdict(lambda:defaultdict(list));details=[];stress_out=defaultdict(list);stress_noise=defaultdict(list)
        better_fixed=better_greedy=0
        for c in ds['cases']:
            r,e,designs,_=prepared[c['id']];run,noisy=runs[c['id']];ref=refs[c['id']];truth=ref['truth']
            assert (signature(truth) in e)==ref['representable']
            better_fixed+=run['minimax'][3]<run['fixed'][3]
            better_greedy+=run['minimax'][3]<run['greedy'][3]
            detail={'id':c['id'],'family':c['family'],'representable':ref['representable'],'proposal_sha256':r['proposal_sha256'],'policies':{}}
            for m,(q,t,s,w) in run.items():
                if m=='full':
                    result={**score(q,s,truth),'cost':sum(c['costs'].values()),'observations':len(t['observations']),'worst_residual':0}
                else:
                    result=metric(q,t,s,w,truth)
                if ref['representable']:
                    assert result['truth_retained'] and not result['singleton_false']
                    if m!='full':assert result['survivors']<=w
                else:assert not result['truth_retained']
                all_rows[m].append(result);(rep if ref['representable'] else out)[m].append(result)
                families[c['family']][m].append(result)
                detail['policies'][m]={**result,'status':q['status'],'observed':t['observations'],'survivor_ids':q['survivor_ids'],
                    'consensus':q['reserved_consensus_predictions']}
                if m!='full':detail['policies'][m]['design_sha256']=_digest(designs[m])
                if c['family']=='known_base' and m!='full':
                    altered=dict(truth);altered[r['proposal']['reserved_point_ids'][0]]^=1
                    assert signature(altered) not in e
                    stress_out[m].append(score(q,s,altered))
                    nq,nt,ns,nw=noisy[m]
                    assert nt['observations'] and signature(truth) not in ns
                    stress_noise[m].append(score(nq,ns,truth))
            details.append(detail)
        def group(d):return {m:aggregate(rows) for m,rows in d.items()}
        summary={'worlds':len(details),'oracle_equal_worlds':len(details),'policies':group(all_rows),
                 'representable':group(rep),'outside_family':group(out),'families':{f:group(v) for f,v in families.items()},
                 'minimax_strictly_better_worst_vs_fixed':better_fixed,'minimax_strictly_better_worst_vs_greedy':better_greedy,
                 'coherent_outside_stress':group(stress_out),'first_observation_noise_stress':group(stress_noise),
                 'checks':{'policy_and_survivors_match_oracle':True,'minimax_dominates_worst_residual':True,
                           'representable_truth_preserved':True,'budget_and_partition_preserved':True,'no_promotion':True},
                 'cases_sha256':_digest(ds),'outcomes_sha256':_digest(read('outcomes',split)),'references_sha256':_digest(refs_doc)}
        # Full residual worst not computed; do not publish the placeholder as a guarantee.
        for g in [summary['policies'],summary['representable'],summary['outside_family'],*summary['families'].values()]:
            g['full'].pop('worst_residual')
        for detail in details:detail['policies']['full'].pop('worst_residual')
        report['splits'][split]=summary
        write_or_verify(OUT/f'validation_design_cases_{split}_v1.json',{'experiment':'E-041','split':split,'cases':details},args.write_report)
        print(split,json.dumps(summary['policies']), 'strict improvements',better_fixed,better_greedy,flush=True)
    write_or_verify(OUT/'validation_design_v1.json',report,args.write_report)


if __name__=='__main__':main()
