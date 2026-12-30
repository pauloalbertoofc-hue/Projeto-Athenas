"""E-037 exhaustive admissible histories and independent direct-discrepancy oracle."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from athenas_zero.topology_probe import plan
from athenas_zero.grouped_probe import plan as frozen_plan
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/topology_probe_v1/contracts.json'
OUT=ROOT/'experiments/results'
POLICIES=('E036_fixed','E036_global','partition_only','greedy','optimal')


def accepts(config, flips):
    return len(flips)<=config['global_max_errors'] and all(
        len(set(flips).intersection(g['probes']))<=g['max_errors'] for g in config['groups'])


def oracle(c):
    H={h['id']:h['predictions'] for h in c['hypotheses']}
    P={p['id']:p['cost'] for p in c['probes'] if p['available']}
    configs=c['configurations']
    @lru_cache(None)
    def by_config(hist):
        # Directly recompute observed discrepancies; no response-word bitsets.
        r={config['id']:[] for config in configs}
        for h in sorted(H):
            flips={p for p,y in hist if H[h][p]!=y}
            for config in configs:
                if accepts(config,flips):r[config['id']].append(h)
        return r
    @lru_cache(None)
    def survivors(hist):
        return tuple(sorted(set().union(*by_config(hist).values())))
    def choices(hist):
        used=dict(hist)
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
    return H,P,by_config,survivors,worst,guarantee


def partition_only(c):
    return {**c,'configurations':[{**config,'groups':config['groups'][:2]} for config in c['configurations']]}


def grouped(c,kind):
    """Frozen E-036 receives first declared partition; control uses all profiles."""
    first=c['configurations'][0]
    groups=first['groups'][:2]
    origins={p:g['id'] for g in groups for p in g['probes']}
    assert len(origins)==len(c['probes'])==sum(len(g['probes']) for g in groups)
    if kind=='global':
        e=max(config['global_max_errors'] for config in c['configurations'])
        profiles=[{'id':'global','global_max_errors':e,'group_max_errors':{g['id']:e for g in groups}}]
    else:
        configs=[first] if kind=='fixed' else c['configurations']
        profiles=[]
        for config in configs:
            assert origins=={p:g['id'] for g in config['groups'][:2] for p in g['probes']}
            profiles.append({'id':config['id'],'global_max_errors':config['global_max_errors'],
                             'group_max_errors':{g['id']:g['max_errors'] for g in config['groups'][:2]}})
    return {**{k:c[k] for k in ('schema','budget','probes','hypotheses')},
            'kind':'finite_grouped_binary_probe','origins':origins,'profiles':profiles}


def runner(case,orc,ablation,ab_orc):
    c=case['contract'];H,P,*_=orc
    contracts={'E036_fixed':grouped(c,'fixed'),'E036_global':grouped(c,'global'),
               'partition_only':ablation,'greedy':c,'optimal':c}
    pins={p:_digest(v) for p,v in contracts.items()}
    checked={'complete':set(),'ablation':set()}
    @lru_cache(None)
    def get(policy,hist):
        u=contracts[policy];pin=pins[policy]
        tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        if policy.startswith('E036'):
            o=frozen_plan(u,pin,tr,_digest(tr))
        else:
            o=plan(u,pin,tr,_digest(tr),'greedy' if policy=='greedy' else 'optimal')
        assert o['spent']==sum(P[p] for p,y in hist)<=c['budget']
        assert not o['observations_acquired'] and not o['hypothesis_truth_verified']
        if not policy.startswith('E036'):
            ref=ab_orc if policy=='partition_only' else orc
            _,_,by_config,survivors,worst,guarantee=ref
            assert not o['error_bounds_verified'] and not o['source_topology_verified'] and not o['source_independence_verified']
            assert tuple(o['survivors'])==survivors(hist) and o['survivors_by_configuration']==by_config(hist)
            assert o['optimal_worst_residual']==worst(hist,o['remaining_budget'])
            assert o['minimum_guaranteed_identification_cost']==guarantee(hist)
            assert o['compatible_configurations']==sorted(k for k,v in by_config(hist).items() if v)
            if policy!='greedy' and o['recommendation']:
                assert o['recommendation']['optimal_residual_after_request']==o['optimal_worst_residual']
            checked['ablation' if policy=='partition_only' else 'complete'].add(hist)
        return o
    def simulate(policy,truth,flips):
        hist=();trace=[];retained=True;hyp_sensitive=False;topology_sensitive=False
        for _ in range(len(P)+1):
            o=get(policy,hist)
            retained &= truth in o['survivors']
            hyp_sensitive |= bool(o.get('configuration_sensitive_hypotheses'))
            topology_sensitive |= any(p['status']=='configuration_sensitive' for p in o.get('constraint_co_membership_pairs',[]))
            r=o['recommendation']
            if r is None:break
            p=r['probe'];assert p in P and p not in dict(hist) and P[p]<=o['remaining_budget']
            y=H[truth][p]^int(p in flips)
            trace.append([p,y]);hist=tuple(sorted((*hist,(p,y))))
        else:raise AssertionError('Nonterminating policy')
        identified=o['status'] in ('identified_under_profile_envelope','identified_under_topology_envelope')
        return {'truth':truth,'flips':sorted(flips),'trace':trace,'status':o['status'],'survivors':o['survivors'],
                'identified':identified,'correct':identified and o['survivors']==[truth],
                'truth_retained':bool(retained),'hypothesis_sensitive_seen':bool(hyp_sensitive),
                'topology_sensitive_seen':bool(topology_sensitive),'spent':o['spent']}
    return get,simulate,checked


def aggregate(rows):
    return {'episodes':len(rows),'correct':sum(r['correct'] for r in rows),
            'wrong':sum(r['identified'] and not r['correct'] for r in rows),
            'unresolved':sum(not r['identified'] for r in rows),'truth_lost':sum(not r['truth_retained'] for r in rows),
            'hypothesis_sensitive_episodes':sum(r['hypothesis_sensitive_seen'] for r in rows),
            'topology_sensitive_episodes':sum(r['topology_sensitive_seen'] for r in rows),
            'worst_residual':max(len(r['survivors']) for r in rows),'total_cost':sum(r['spent'] for r in rows)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-037','corpus_sha256':_digest(data),
        'frozen_E036_sha256':sha256((ROOT/'src/athenas_zero/grouped_probe.py').read_bytes()).hexdigest(),'splits':{}}
    for split in data['seeds']:
        rows=defaultdict(list);details=defaultdict(list);cases=[];stress=[];states=defaultdict(int);guaranteed=0;guaranteed_contracts=0
        gains={'worst_vs_global':0,'worst_vs_greedy':0,'worst_vs_partition_only':0,
               'guarantee_vs_global':0,'guarantee_vs_partition_only':0,'fixed_partition_controls':0,
               'restrictions_reduce_error_patterns':0}
        for case in (x for x in data['cases'] if x['split']==split):
            c=case['contract'];ab=partition_only(c);ab_orc=oracle(ab)
            H,P,by_config,survivors,worst,guarantee=orc=oracle(c)
            get,simulate,checked=runner(case,orc,ab,ab_orc);b=c['budget'];g=guarantee(());v=worst((),b)
            all_flips=[frozenset(f) for k in range(len(P)+1) for f in combinations(sorted(P),k)]
            allowed=[f for f in all_flips if any(accepts(config,f) for config in c['configurations'])]
            ab_allowed=[f for f in all_flips if any(accepts(config,f) for config in ab['configurations'])]
            assert set(allowed)<=set(ab_allowed)
            gains['restrictions_reduce_error_patterns']+=len(allowed)<len(ab_allowed)
            results={}
            for policy in POLICIES:
                episodes=[simulate(policy,h,f) for h in sorted(H) for f in allowed]
                rows[policy].extend(episodes);results[policy]=aggregate(episodes)
                details[policy].append({'id':case['id'],'episodes':episodes})
                if policy!='E036_fixed':
                    assert results[policy]['wrong']==results[policy]['truth_lost']==0
                if policy=='optimal':
                    assert results[policy]['worst_residual']==v
                    if g is not None and g<=b:
                        guaranteed_contracts+=1;guaranteed+=len(episodes)
                        assert all(r['correct'] for r in episodes)
            assert results['optimal']['worst_residual']<=results['greedy']['worst_residual']
            old=get('E036_global',());old_g=old['minimum_guaranteed_identification_cost'];old_v=old['optimal_worst_residual']
            ab_o=get('partition_only',());ab_g=ab_o['minimum_guaranteed_identification_cost'];ab_v=ab_o['optimal_worst_residual']
            assert v<=old_v and v<=ab_v
            gains['worst_vs_global']+=v<old_v
            gains['worst_vs_greedy']+=v<results['greedy']['worst_residual']
            gains['worst_vs_partition_only']+=v<ab_v
            gains['guarantee_vs_global']+=g is not None and (old_g is None or g<old_g)
            gains['guarantee_vs_partition_only']+=g is not None and (ab_g is None or g<ab_g)
            if case['family']=='fixed_partition':
                control=grouped(c,'control');pin=_digest(control);t={'schema':1,'contract_sha256':pin,'observations':[]}
                ctrl=frozen_plan(control,pin,t,_digest(t))
                assert (v,g)==(ctrl['optimal_worst_residual'],ctrl['minimum_guaranteed_identification_cost'])
                gains['fixed_partition_controls']+=1
            cases.append({'id':case['id'],'family':case['family'],'budget':b,'admissible_error_patterns':len(allowed),
                'partition_only_error_patterns':len(ab_allowed),'oracle_worst_residual':v,'oracle_guaranteed_cost':g,
                'global_worst_residual':old_v,'global_guaranteed_cost':old_g,
                'partition_only_worst_residual':ab_v,'partition_only_guaranteed_cost':ab_g,'results':results})
            for k,s in checked.items():states[k]+=len(s)
            if case['budget_level']==1:
                pairs=[(h,k,frozenset(p for p in P if H[h][p]!=H[k][p])) for h in sorted(H) for k in sorted(H) if h!=k]
                outside=next(((h,k,f) for h,k,f in pairs if f not in allowed),None)
                if outside:
                    h,k,f=outside;out=simulate('optimal',h,f)
                    stress.append({'contract':case['id'],'mimicked_hypothesis':k,'episode':out})
            print(split,case['id'],len(allowed)*len(H),'episodes/policy',flush=True)
        summary={p:aggregate(rows[p]) for p in POLICIES}
        assert all(r['episodes']==summary['optimal']['episodes'] for r in summary.values())
        report['splits'][split]={'contracts':len(cases),'oracle_checked_distinct_histories':dict(states),
            'oracle_equal_contracts':len(cases),'guaranteed_contracts':guaranteed_contracts,
            'guaranteed_episodes':guaranteed,'gains':gains,'policies':summary,'cases':cases,'outside_configuration_stress':stress,
            'checks':{'oracle_equal_at_visited_histories':True,'zero_wrong_truth_loss_envelope_relaxations':True,
                      'budget_available_unique':True,'all_guaranteed_identified':True,
                      'minimax_not_worse_than_greedy_or_relaxations':True,'control_fixed_partition_agreement':True}}
        for p in POLICIES:
            write_or_verify(OUT/f'topology_probe_cases_{split}_{p}_v1.json',
                            {'experiment':'E-037','split':split,'policy':p,'cases':details[p]},args.write_report)
        print(split,json.dumps(summary,ensure_ascii=False),gains,flush=True)
    write_or_verify(OUT/'topology_probe_v1.json',report,args.write_report)

if __name__=='__main__':
    main()
