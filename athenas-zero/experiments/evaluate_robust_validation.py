"""E-042 prospective experiment with independent explicit-set decision oracle."""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from athenas_zero.induction import propose
from athenas_zero.validation_design import plan as exact_plan
from athenas_zero.robust_validation import plan as robust_plan
from athenas_zero.portuguese import _digest
from evaluate_induction import oracle,signature
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/robust_validation_v1'
OUT=ROOT/'experiments/results'
POLICIES=('exact','robust_closed','guard_fixed','guard_minimax')
SCENARIOS=('clean','one_error')


def read(name,split):
    return json.loads((DATA/f'{name}_{split}.json').read_text())


def design_for(c,r,policy):
    plain={'schema':1,'kind':'budgeted_validation_design','contract_sha256':c['contract_sha256'],
           'proposal_sha256':r['proposal_sha256'],'strategy':'fixed' if policy=='guard_fixed' else 'minimax',
           'budget':c['budget'],'costs':c['costs']}
    if policy!='exact':
        plain.update(kind='robust_validation_design',max_errors=1,
                     outside_patterns=[] if policy=='robust_closed' else c['outside_patterns'])
    if policy=='wildcard':
        plain['outside_patterns']=[*plain['outside_patterns'],{'id':'wildcard','predictions':dict.fromkeys(c['costs'])}]
    return plain


def independent_tree(expected,design):
    # Independent state: explicit (alternative ID, remaining allowance) pairs.
    # No bit masks or helpers from either evaluated module.
    tables={('known', 'h_'+_digest(dict(t))):dict(t) for t in expected}
    tables.update({('outside',p['id']):p['predictions'] for p in design.get('outside_patterns',[])})
    costs=design['costs']
    s=frozenset((key,design.get('max_errors',0)) for key in tables)
    remaining=frozenset(costs)
    def counts(state):
        return (sum(k[0]=='known' for k,e in state),sum(k[0]=='outside' for k,e in state))
    def score(state):
        k,e=counts(state)
        return int(k>0 and e>0),k
    @lru_cache(None)
    def branch(state,p,y):
        result=[]
        for key,allow in state:
            v=tables[key][p];new=allow-int(v is not None and v!=y)
            if new>=0:result.append((key,new))
        return frozenset(result)
    @lru_cache(None)
    def worst(state,points,budget):
        p=choose(state,points,budget)
        if p is None:return score(state)
        return max(worst(branch(state,p,y),points-{p},budget-costs[p]) for y in (0,1))
    def choose(state,points,budget):
        options=[p for p in points if costs[p]<=budget]
        if not state or not options:return None
        if design['strategy']=='fixed':return min(options,key=lambda p:(costs[p],p))
        def rank(p):
            branches=[branch(state,p,y) for y in (0,1)]
            return (max(worst(b,points-{p},budget-costs[p]) for b in branches),
                    max(score(b) for b in branches),costs[p],p)
        return min(options,key=rank)
    return tables,s,remaining,counts,score,branch,worst,choose


def invoke(c,r,d,t):
    fn=exact_plan if d['kind']=='budgeted_validation_design' else robust_plan
    return fn(c['contract'],c['contract_sha256'],c['discovery'],c['discovery_sha256'],r['proposal'],r['proposal_sha256'],
              d,_digest(d),t,_digest(t))


def label(k,e):
    return 'ambiguous' if k and e else 'known_only' if k else 'outside_only' if e else 'inconsistent'


def simulate(c,r,d,tree,source,errors):
    tables,s,remaining,counts,score,branch,worst,choose=tree
    budget=d['budget'];initial=worst(s,remaining,budget)
    exact=d['kind']=='budgeted_validation_design'
    t={'schema':1,'design_sha256':_digest(d),'observations':[]};flips=0;queries=0
    while True:
        q=invoke(c,r,d,t);queries+=1
        k,e=counts(s)
        known={name for (typ,name),allow in s if typ=='known'}
        outside={name for (typ,name),allow in s if typ=='outside'}
        assert set(q['survivor_ids'] if exact else q['known_survivor_ids'])==known
        assert (q['survivor_count'] if exact else q['known_survivor_count'])==k
        if not exact:
            assert set(q['outside_survivor_ids'])==outside and q['outside_survivor_count']==e
            assert q['coverage']==label(k,e)
            assert q['singleton_under_envelope']==(k==1 and not e)
            assert q['guarded_singleton_under_envelope']==(k==1 and not e and bool(d['outside_patterns']))
            assert q['unique_supported_conditionally']==(k==1 and not e and not remaining and bool(d['outside_patterns']))
            obs={x['point']:x['observed'] for x in t['observations']}
            for typ,key in tables:
                actual=(q['known_discrepancies'] if typ=='known' else q['outside_discrepancies'])[key]
                assert actual==sum(tables[typ,key][p] is not None and tables[typ,key][p]!=y for p,y in obs.items())
            if d['strategy']=='minimax':
                assert q['minimax_worst_terminal_score']==list(worst(s,remaining,budget))
        else:
            assert q['minimax_worst_terminal_survivors']==worst(s,remaining,budget)[1]
        assert q['pending_validation_point_ids']==sorted(remaining)
        assert q['balance']==budget and q['spent']==d['budget']-budget and budget>=0
        assert q['validation_complete']==(not remaining)
        for flag in ('reserved_outcomes_used','observations_acquired','policy_chronology_verified',
                     'validation_independence_verified','hypothesis_truth_verified','new_hypothesis_promoted'):
            assert q[flag] is False
        if not exact:assert not q['error_bound_verified'] and not q['outside_coverage_verified']
        for p in r['proposal']['reserved_point_ids']:
            ys={tables['known',h][p] for h in known}
            assert q['reserved_consensus_predictions'][p]==(next(iter(ys)) if not e and len(ys)==1 else None)
        p=choose(s,remaining,budget)
        if p is None:
            assert q['next_observation'] is None
            break
        assert q['status']=='request_observation'
        b=[branch(s,p,y) for y in (0,1)]
        if exact:
            assert q['next_observation']=={'point':p,'cost':d['costs'][p],'branch_survivor_counts':[counts(x)[0] for x in b]}
        else:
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
            'status':q['status'],'decision_checks':queries,'design_sha256':_digest(d),'transcript_sha256':_digest(t)}


def score(row,truth):
    target='h_'+_digest(truth);known=row['known'];outside=row['outside'];singleton=len(known)==1 and not outside
    cons=row['consensus'];covered=[p for p,y in cons.items() if y is not None]
    return {'truth_retained':target in known,'singleton_correct':singleton and target in known,
            'singleton_false':singleton and target not in known,'known_survivors':len(known),'outside_survivors':len(outside),
            'known_only':row['coverage']=='known_only','outside_only':row['coverage']=='outside_only',
            'ambiguous_coverage':row['coverage']=='ambiguous','inconsistent':row['coverage']=='inconsistent',
            'cost':row['cost'],'observations':len(row['observations']),'flips':row['flips'],'complete':row['complete'],
            'worst_mixed':row['initial_worst'][0],'worst_known':row['initial_worst'][1],
            'reserved_total':len(cons),'reserved_covered':len(covered),'reserved_correct':sum(cons[p]==truth[p] for p in covered),
            'decision_checks':row['decision_checks']}


def aggregate(rows):
    return {'worlds':len(rows),**{k:sum(r[k] for r in rows) for k in rows[0]}}


def groups(rows):
    return {m:aggregate(v) for m,v in rows.items()}


def example(c,r,d,write):
    root=ROOT/'examples/robust_validation'
    t={'schema':1,'design_sha256':_digest(d),'observations':[]}
    for name,obj in [('contract',c['contract']),('discovery',c['discovery']),('proposal',r['proposal']),('design',d),('transcript',t)]:
        write_or_verify(root/f'{name}.json',obj,write)
        f=root/f'{name}.sha256';content=_digest(obj)+'\n'
        if write:f.write_text(content)
        else:assert f.read_text()==content


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    report={'schema':1,'experiment':'E-042','frozen_induction_sha256':sha256((ROOT/'src/athenas_zero/induction.py').read_bytes()).hexdigest(),
            'frozen_validation_design_sha256':sha256((ROOT/'src/athenas_zero/validation_design.py').read_bytes()).hexdigest(),
            'phase_order':'all proposals and designs before simulator; all trajectories before reference scoring','splits':{}}
    prepared={};data={};run={}
    for split in ('calibration','test'):
        ds=read('cases',split);data[split]=ds
        for c in ds['cases']:
            r=propose(c['contract'],c['contract_sha256'],c['discovery'],c['discovery_sha256'])
            expected=oracle(c['contract'],c['discovery'],'structured')
            assert {signature(x['predictions']) for x in r['proposal']['candidates']}==expected
            designs={m:design_for(c,r,m) for m in (*POLICIES, 'wildcard') if m!='wildcard' or c['family']=='known_base'}
            for d in designs.values():
                q=invoke(c,r,d,{'schema':1,'design_sha256':_digest(d),'observations':[]});assert q['steps']==[]
            prepared[c['id']]=(r,expected,designs)
    for split,ds in data.items():
        outcomes=read('outcomes',split)
        sources={x['id']:x['outcomes'] for x in outcomes['outcomes']}
        for c in ds['cases']:
            r,expected,designs=prepared[c['id']];source=sources[c['id']]
            trees={m:independent_tree(expected,d) for m,d in designs.items()}
            by_scenario={s:{m:simulate(c,r,designs[m],trees[m],source,int(s=='one_error')) for m in POLICIES} for s in SCENARIOS}
            assert by_scenario['clean']['guard_minimax']['initial_worst']<=by_scenario['clean']['guard_fixed']['initial_worst']
            if c['family']=='known_base':
                by_scenario['two_errors']={m:simulate(c,r,designs[m],trees[m],source,2) for m in POLICIES}
                by_scenario['wildcard']={'wildcard':simulate(c,r,designs['wildcard'],trees['wildcard'],source,0)}
                assert by_scenario['wildcard']['wildcard']['outside']
            run[c['id']]=by_scenario
            if c['id']=='test_interaction_00':example(c,r,designs['guard_minimax'],args.write_report)
        print('finished trajectories',split,flush=True)
    # Ground-truth files are opened only after both splits and all stresses.
    for split,ds in data.items():
        refs_doc=read('references',split);refs={x['id']:x for x in refs_doc['references']}
        summaries={s:defaultdict(list) for s in SCENARIOS}
        rep={s:defaultdict(list) for s in SCENARIOS};outside={s:defaultdict(list) for s in SCENARIOS}
        declared={s:defaultdict(list) for s in SCENARIOS};unmodeled={s:defaultdict(list) for s in SCENARIOS}
        stress=defaultdict(list);coherent=defaultdict(list);wildcard=defaultdict(list);details=[]
        strict=0;observable_unmodeled=0;observable_declared=0
        for c in ds['cases']:
            cid=c['id'];ref=refs[cid];truth=ref['truth'];r,expected,designs=prepared[cid];scenarios=run[cid]
            representable=ref['representable']
            assert (signature(truth) in expected)==representable
            matching={p['id'] for p in c['outside_patterns'] if all(y is None or y==truth[k] for k,y in p['predictions'].items())}
            if c['family']=='declared_outside':
                assert matching;observable_declared+=1
            if c['family']=='unmodeled_outside':observable_unmodeled+=bool(matching)
            strict+=scenarios['clean']['guard_minimax']['initial_worst']<scenarios['clean']['guard_fixed']['initial_worst']
            detail={'id':cid,'family':c['family'],'representable':representable,'external_ideal_matches':sorted(matching),
                    'proposal_sha256':r['proposal_sha256'],'scenarios':{}}
            for scenario,policies in scenarios.items():
                detail['scenarios'][scenario]={}
                for m,row in policies.items():
                    result=score(row,truth)
                    detail['scenarios'][scenario][m]={**row,**result}
                    if scenario in SCENARIOS:
                        summaries[scenario][m].append(result)
                        (rep if representable else outside)[scenario][m].append(result)
                        if not representable:
                            (declared if c['family']=='declared_outside' else unmodeled)[scenario][m].append(result)
                        if m!='exact' and representable:
                            assert result['truth_retained'] and not result['singleton_false'] and not result['outside_only']
                        if not representable:assert not result['truth_retained']
                        if scenario=='clean' and representable:assert result['truth_retained']
                        if scenario=='one_error' and m=='exact' and representable and row['flips']:assert not result['truth_retained']
                        if m.startswith('guard') and matching:
                            assert matching<=set(row['outside'])
                            if not representable:assert not result['singleton_false']
                    elif scenario=='two_errors':
                        stress[m].append(result)
                        if m!='exact' and row['flips']==2:assert not result['truth_retained']
                    else:
                        wildcard[m].append(result)
                        assert not result['known_only'] and not result['singleton_correct'] and not result['singleton_false']
                    if c['family']=='known_base' and scenario=='clean':
                        altered=dict(truth);altered[r['proposal']['reserved_point_ids'][0]]^=1
                        assert signature(altered) not in expected
                        coherent[m].append(score(row,altered))
            details.append(detail)
        summary={'worlds':len(details),'oracle_equal_worlds':len(details),'policies':{s:groups(v) for s,v in summaries.items()},
                 'representable':{s:groups(v) for s,v in rep.items()},'outside':{s:groups(v) for s,v in outside.items()},
                 'declared_outside':{s:groups(v) for s,v in declared.items()},'unmodeled_outside':{s:groups(v) for s,v in unmodeled.items()},
                 'observable_ideal_external_match':{'declared':observable_declared,'unmodeled':observable_unmodeled},
                 'minimax_strictly_better_worst_vs_guard_fixed':strict,'two_errors_stress':groups(stress),
                 'coherent_outside_stress':groups(coherent),'wildcard_stress':groups(wildcard),
                 'checks':{'all_decisions_and_survivors_match_oracle':True,'representable_truth_preserved_under_bound':True,
                           'declared_external_match_preserved_under_bound':True,'minimax_dominates_fixed_worst':True,
                           'budget_partition_replay_and_no_promotion':True},
                 'cases_sha256':_digest(ds),'outcomes_sha256':_digest(read('outcomes',split)),'references_sha256':_digest(refs_doc)}
        report['splits'][split]=summary
        # Compact per-world detail, one file per family to keep each artifact bounded.
        for family in sorted({x['family'] for x in details}):
            write_or_verify(OUT/f'robust_validation_{split}_{family}_v1.json',
                            {'experiment':'E-042','split':split,'family':family,'cases':[x for x in details if x['family']==family]},args.write_report)
        print(split,json.dumps(summary['policies']), 'strict',strict,flush=True)
    write_or_verify(OUT/'robust_validation_v1.json',report,args.write_report)


if __name__=='__main__':main()
