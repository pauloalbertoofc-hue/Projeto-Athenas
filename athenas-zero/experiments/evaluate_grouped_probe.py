"""E-036: independent direct-history oracle and exhaustive synthetic episodes."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from athenas_zero.grouped_probe import plan
from athenas_zero.noisy_probe import plan as frozen_plan
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/grouped_probe_v1/contracts.json'
OUT=ROOT/'experiments/results'
POLICIES=('E035_global','first_profile','greedy','optimal')


def accepts(profile, origins, flips):
    return len(flips)<=profile['global_max_errors'] and all(
        sum(origins[p]==g for p in flips)<=lim for g,lim in profile['group_max_errors'].items())


def oracle(c):
    H={h['id']:h['predictions'] for h in c['hypotheses']}
    P={p['id']:p['cost'] for p in c['probes'] if p['available']}
    G=c['origins'];profiles=c['profiles']
    @lru_cache(None)
    def by_profile(hist):
        # Recompute discrepancies from history, not response-word sets.
        r={p['id']:[] for p in profiles}
        for h in sorted(H):
            flips=[p for p,y in hist if H[h][p]!=y]
            for profile in profiles:
                if accepts(profile,G,flips):r[profile['id']].append(h)
        return r
    @lru_cache(None)
    def survivors(hist):
        return tuple(sorted(set().union(*by_profile(hist).values())))
    def choices(hist):
        used={p for p,y in hist}
        for p in P:
            if p in used:continue
            yield p,tuple(q for y in (0,1) if survivors(q:=tuple(sorted((*hist,(p,y))))))
    @lru_cache(None)
    def worst(hist,b):
        n=len(survivors(hist))
        if n<=1:return n
        return min([n]+[max(worst(q,b-P[p]) for q in branches) for p,branches in choices(hist) if P[p]<=b])
    @lru_cache(None)
    def guarantee(hist):
        n=len(survivors(hist))
        if n<=1:return 0 if n else None
        options=[]
        for p,branches in choices(hist):
            costs=[guarantee(q) for q in branches]
            if all(v is not None for v in costs):options.append(P[p]+max(costs))
        return min(options) if options else None
    return H,P,by_profile,survivors,worst,guarantee


def runner(case,orc):
    c=case['contract'];H,P,by_profile,survivors,worst,guarantee=orc
    first={**c,'profiles':c['profiles'][:1]}
    glob={k:c[k] for k in ('schema','budget','probes','hypotheses')}
    glob.update(kind='finite_noisy_binary_probe',max_errors=max(p['global_max_errors'] for p in c['profiles']))
    contracts={'E035_global':glob,'first_profile':first,'greedy':c,'optimal':c}
    pins={p:_digest(v) for p,v in contracts.items()}
    checked=set()
    @lru_cache(None)
    def get(policy,hist):
        u=contracts[policy];pin=pins[policy]
        tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        if policy=='E035_global':
            o=frozen_plan(u,pin,tr,_digest(tr))
        else:
            o=plan(u,pin,tr,_digest(tr),'greedy' if policy=='greedy' else 'optimal')
        assert o['spent']==sum(P[p] for p,y in hist)<=c['budget']
        assert not o['observations_acquired'] and not o['hypothesis_truth_verified']
        if policy in ('greedy','optimal'):
            assert not o['origin_assignments_verified'] and not o['error_bounds_verified']
            assert tuple(o['survivors'])==survivors(hist) and o['survivors_by_profile']==by_profile(hist)
            assert o['optimal_worst_residual']==worst(hist,o['remaining_budget'])
            assert o['minimum_guaranteed_identification_cost']==guarantee(hist)
            if policy=='optimal' and o['recommendation']:
                assert o['recommendation']['optimal_residual_after_request']==o['optimal_worst_residual']
            checked.add(hist)
        return o
    def simulate(policy,truth,flips):
        hist=();trace=[];retained=True;sensitive=False
        for _ in range(len(P)+1):
            o=get(policy,hist)
            retained &= truth in o['survivors']
            sensitive |= bool(o.get('profile_sensitive_hypotheses'))
            r=o['recommendation']
            if r is None:break
            p=r['probe'];assert p in P and p not in dict(hist) and P[p]<=o['remaining_budget']
            y=H[truth][p]^int(p in flips)
            trace.append([p,y]);hist=tuple(sorted((*hist,(p,y))))
        else:raise AssertionError('Nonterminating policy')
        identified=o['status'] in ('identified_under_error_bound','identified_under_profile_envelope')
        return {'truth':truth,'flips':sorted(flips),'trace':trace,'status':o['status'],
                'survivors':o['survivors'],'identified':identified,'correct':identified and o['survivors']==[truth],
                'truth_retained':bool(retained),'sensitive_seen':bool(sensitive),'spent':o['spent']}
    return get,simulate,checked


def aggregate(rows):
    return {'episodes':len(rows),'correct':sum(r['correct'] for r in rows),
            'wrong':sum(r['identified'] and not r['correct'] for r in rows),
            'unresolved':sum(not r['identified'] for r in rows),'truth_lost':sum(not r['truth_retained'] for r in rows),
            'sensitive_episodes':sum(r['sensitive_seen'] for r in rows),
            'worst_residual':max(len(r['survivors']) for r in rows), 'total_cost':sum(r['spent'] for r in rows)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-036','corpus_sha256':_digest(data),
        'frozen_E035_sha256':sha256((ROOT/'src/athenas_zero/noisy_probe.py').read_bytes()).hexdigest(),'splits':{}}
    for split in data['seeds']:
        rows=defaultdict(list);details=defaultdict(list);cases=[];stress=[];states=0;guaranteed=0;guaranteed_contracts=0
        gains={'worst_vs_global':0,'worst_vs_greedy':0,'guarantee_vs_global':0,'global_controls':0}
        for case in (x for x in data['cases'] if x['split']==split):
            c=case['contract'];H,P,by_profile,survivors,worst,guarantee=orc=oracle(c)
            get,simulate,checked=runner(case,orc);b=c['budget'];g=guarantee(());v=worst((),b)
            allowed=[frozenset(f) for k in range(len(P)+1) for f in combinations(sorted(P),k)
                     if any(accepts(p,c['origins'],f) for p in c['profiles'])]
            results={}
            for policy in POLICIES:
                episodes=[simulate(policy,h,f) for h in sorted(H) for f in allowed]
                rows[policy].extend(episodes);results[policy]=aggregate(episodes)
                details[policy].append({'id':case['id'],'episodes':episodes})
                if policy!='first_profile':
                    assert results[policy]['wrong']==results[policy]['truth_lost']==0
                if policy=='optimal':
                    assert results[policy]['worst_residual']==v
                    if g is not None and g<=b:
                        guaranteed_contracts+=1;guaranteed+=len(episodes)
                        assert all(r['correct'] for r in episodes)
            assert results['optimal']['worst_residual']<=results['greedy']['worst_residual']
            old=get('E035_global',());old_g=old['minimum_guaranteed_identification_cost'];old_v=old['optimal_worst_residual']
            assert v<=old_v
            if g is not None and (old_g is None or g<old_g):gains['guarantee_vs_global']+=1
            if v<old_v:gains['worst_vs_global']+=1
            if v<results['greedy']['worst_residual']:gains['worst_vs_greedy']+=1
            if case['family']=='global_only':
                assert (v,g)==(old_v,old_g);gains['global_controls']+=1
            cases.append({'id':case['id'],'family':case['family'],'budget':b,'admissible_error_patterns':len(allowed),
                          'oracle_worst_residual':v,'oracle_guaranteed_cost':g,'global_worst_residual':old_v,
                          'global_guaranteed_cost':old_g,'results':results})
            states+=len(checked)
            # One coherent out-of-envelope counterexample per high-budget base if such a pair exists.
            if case['budget_level']==1:
                pairs=[(h,k,frozenset(p for p in P if H[h][p]!=H[k][p])) for h in sorted(H) for k in sorted(H) if h!=k]
                outside=next(((h,k,f) for h,k,f in pairs if f not in allowed),None)
                if outside:
                    h,k,f=outside;out=simulate('optimal',h,f)
                    stress.append({'contract':case['id'],'mimicked_hypothesis':k,'episode':out})
            print(split,case['id'],len(allowed)*len(H),'episodes/policy',flush=True)
        summary={p:aggregate(rows[p]) for p in POLICIES}
        assert all(x['episodes']==summary['optimal']['episodes'] for x in summary.values())
        report['splits'][split]={'contracts':len(cases),'oracle_checked_distinct_histories':states,
            'oracle_equal_contracts':len(cases),'guaranteed_contracts':guaranteed_contracts,
            'guaranteed_episodes':guaranteed,'gains':gains,'policies':summary,'cases':cases,
            'outside_profile_stress':stress,
            'checks':{'oracle_equal_at_visited_histories':True,'zero_wrong_and_truth_loss_union_global':True,
                      'budget_available_unique':True,'all_guaranteed_identified':True,'minimax_not_worse_than_greedy':True,
                      'control_global_agreement':True}}
        for p in POLICIES:
            write_or_verify(OUT/f'grouped_probe_cases_{split}_{p}_v1.json',
                            {'experiment':'E-036','split':split,'policy':p,'cases':details[p]},args.write_report)
        print(split,json.dumps(summary,ensure_ascii=False),gains,flush=True)
    write_or_verify(OUT/'grouped_probe_v1.json',report,args.write_report)

if __name__=='__main__':
    main()
