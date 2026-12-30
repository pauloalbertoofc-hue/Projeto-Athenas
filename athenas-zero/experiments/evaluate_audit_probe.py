"""E-038 exhaustive joint episodes and independent history-based tree oracle."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from athenas_zero.audit_probe import plan
from athenas_zero.topology_probe import plan as frozen_plan
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/audit_probe_v1/contracts.json'
OUT=ROOT/'experiments/results'
POLICIES=('E037_content','audit_first','greedy','optimal')
TARGETS=('hypothesis','configuration','pair')
COLUMNS=('truth','flips','trace','status','surviving_pairs','hypotheses','configurations','pair_retained',
         'correct_hypothesis','false_hypothesis','correct_configuration','false_configuration',
         'correct_pair','false_pair','audit_count','spent')


def compact_detail(cases):
    # Lossless compact report: field names once, surviving pair objects as [h,c].
    result=[]
    for case in cases:
        rows=[]
        for episode in case['episodes']:
            assert set(episode)==set(COLUMNS)
            rows.append([[[p['hypothesis'],p['configuration']] for p in episode[key]]
                         if key=='surviving_pairs' else episode[key] for key in COLUMNS])
        result.append({'id':case['id'],'rows':rows})
    return {'format':'columnar_v1','columns':list(COLUMNS),'pair_encoding':['hypothesis','configuration'],'cases':result}


def accepts(c,channels,flips):
    fc={p for p in flips if channels[p]=='content'}
    fa=set(flips)-fc
    return len(fc)<=c['content_max_errors'] and len(fa)<=c['audit_max_errors'] and len(flips)<=c['total_max_errors'] and all(
        len(fc.intersection(g['probes']))<=g['max_errors'] for g in c['groups'])


def oracle(c):
    H={h['id']:h['predictions'] for h in c['hypotheses']}
    C={x['id']:x for x in c['configurations']}
    P={p['id']:p['cost'] for p in c['probes'] if p['available']}
    channels={p['id']:p['channel'] for p in c['probes']}
    pairs=tuple((h,k) for h in sorted(H) for k in sorted(C))
    def expected(pair,p):
        h,k=pair
        return H[h][p] if channels[p]=='content' else C[k]['audit_predictions'][p]
    @lru_cache(None)
    def survivors(hist):
        # Direct discrepancy recomputation per pair; independent from bitsets.
        return tuple(pair for pair in pairs if accepts(C[pair[1]],channels,{p for p,y in hist if expected(pair,p)!=y}))
    @lru_cache(None)
    def projection(hist,target):
        return tuple(sorted({p if target=='pair' else p[0 if target=='hypothesis' else 1] for p in survivors(hist)}))
    def choices(hist):
        used=dict(hist)
        for p in P:
            if p in used:continue
            yield p,tuple(q for y in (0,1) if survivors(q:=tuple(sorted((*hist,(p,y))))))
    @lru_cache(None)
    def worst(hist,b):
        score=(len(projection(hist,'hypothesis')),len(survivors(hist)))
        if score[1]<=1:return score
        return min([score]+[max(worst(q,b-P[p]) for q in branches) for p,branches in choices(hist) if P[p]<=b])
    @lru_cache(None)
    def guarantee(hist,target):
        n=len(projection(hist,target))
        if n<=1:return 0 if n else None
        options=[]
        for p,branches in choices(hist):
            costs=[guarantee(q,target) for q in branches]
            if all(v is not None for v in costs):options.append(P[p]+max(costs))
        return min(options) if options else None
    return H,C,P,channels,pairs,expected,survivors,projection,worst,guarantee


def content_contract(c):
    return {'schema':c['schema'],'kind':'finite_topology_binary_probe','budget':c['budget'],
        'probes':[{k:p[k] for k in ('id','cost','available')} for p in c['probes'] if p['channel']=='content'],
        'hypotheses':c['hypotheses'],'configurations':[{'id':x['id'],'global_max_errors':x['content_max_errors'],'groups':x['groups']} for x in c['configurations']]}


def pair_list(o):
    return tuple((p['hypothesis'],p['configuration']) for p in o['surviving_pairs'])


def runner(case,orc):
    c=case['contract'];H,C,P,channels,pairs,expected,survivors,projection,worst,guarantee=orc
    old=content_contract(c);old_pin=_digest(old);pin=_digest(c);checked=set()
    @lru_cache(None)
    def get(policy,hist):
        u,cp=(old,old_pin) if policy=='E037_content' else (c,pin)
        t={'schema':1,'contract_sha256':cp,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        if policy=='E037_content':
            o=frozen_plan(u,cp,t,_digest(t))
            ps=tuple(sorted((h,k) for k,hs in o['survivors_by_configuration'].items() for h in hs))
            o={**o,'surviving_pairs':[{'hypothesis':h,'configuration':k} for h,k in ps],
               'surviving_hypotheses':o['survivors'],'surviving_configurations':o['compatible_configurations']}
        else:
            o=plan(u,cp,t,_digest(t),policy)
            assert not o['error_bounds_verified'] and not o['source_configuration_verified'] and not o['audit_predictions_verified']
            assert pair_list(o)==survivors(hist)
            assert tuple(o['surviving_hypotheses'])==projection(hist,'hypothesis')
            assert tuple(o['surviving_configurations'])==projection(hist,'configuration')
            v=worst(hist,o['remaining_budget'])
            assert o['optimal_lexicographic_residual']=={'hypotheses':v[0],'pairs':v[1]}
            assert o['minimum_guaranteed_identification_costs']=={k:guarantee(hist,k) for k in TARGETS}
            if policy=='optimal' and o['recommendation']:
                assert o['recommendation']['optimal_lexicographic_residual_after_request']==o['optimal_lexicographic_residual']
            checked.add(hist)
        assert o['spent']==sum(P[p] for p,y in hist)<=c['budget']
        assert not o['observations_acquired'] and not o['hypothesis_truth_verified']
        return o
    def simulate(policy,truth,flips):
        hist=();trace=[];retained=True
        for _ in range(len(P)+1):
            o=get(policy,hist)
            retained &= truth in pair_list(o)
            r=o['recommendation']
            if r is None:break
            p=r['probe'];assert p in P and p not in dict(hist) and P[p]<=o['remaining_budget']
            if policy=='E037_content':assert channels[p]=='content'
            y=expected(truth,p)^int(p in flips)
            trace.append([p,y]);hist=tuple(sorted((*hist,(p,y))))
        else:raise AssertionError('Nonterminating policy')
        ps=pair_list(o);hs=o['surviving_hypotheses'];cs=o['surviving_configurations']
        return {'truth':list(truth),'flips':sorted(flips),'trace':trace,'status':o['status'],
            'surviving_pairs':o['surviving_pairs'],'hypotheses':hs,'configurations':cs,'pair_retained':bool(retained),
            'correct_hypothesis':hs==[truth[0]],'false_hypothesis':len(hs)==1 and hs!=[truth[0]],
            'correct_configuration':cs==[truth[1]],'false_configuration':len(cs)==1 and cs!=[truth[1]],
            'correct_pair':ps==(truth,),'false_pair':len(ps)==1 and ps!=(truth,),
            'audit_count':sum(channels[p]=='audit' for p,y in hist),'spent':o['spent']}
    return get,simulate,checked


def aggregate(rows):
    score=max((len(r['hypotheses']),len(r['surviving_pairs'])) for r in rows)
    return {'episodes':len(rows),**{key:sum(r[key] for r in rows) for key in (
        'correct_hypothesis','false_hypothesis','correct_configuration','false_configuration','correct_pair','false_pair')},
        'hypothesis_unresolved':sum(len(r['hypotheses'])!=1 for r in rows),
        'pair_unresolved':sum(len(r['surviving_pairs'])!=1 for r in rows),
        'truth_pair_lost':sum(not r['pair_retained'] for r in rows),
        'worst_lexicographic_residual':list(score),'audit_queries':sum(r['audit_count'] for r in rows),
        'episodes_using_audit':sum(r['audit_count']>0 for r in rows),'total_cost':sum(r['spent'] for r in rows)}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-038','corpus_sha256':_digest(data),
        'frozen_E037_sha256':sha256((ROOT/'src/athenas_zero/topology_probe.py').read_bytes()).hexdigest(),'splits':{}}
    for split in data['seeds']:
        rows=defaultdict(list);details=defaultdict(list);cases=[];stress=[];audit_spoofs=[];states=0
        guaranteed={'hypothesis':0,'pair':0};guaranteed_contracts={'hypothesis':0,'pair':0}
        gains={'primary_vs_E037':0,'lex_vs_greedy':0,'lex_vs_audit_first':0,'hypothesis_guarantee_vs_E037':0,
               'uninformative_controls':0}
        for case in (x for x in data['cases'] if x['split']==split):
            c=case['contract'];H,C,P,channels,pairs,expected,survivors,projection,worst,guarantee=orc=oracle(c)
            get,simulate,checked=runner(case,orc);b=c['budget'];v=worst((),b)
            gs={k:guarantee((),k) for k in TARGETS}
            masks=[frozenset(f) for k in range(len(P)+1) for f in combinations(sorted(P),k)]
            episodes=[(pair,f) for pair in pairs for f in masks if accepts(C[pair[1]],channels,f)]
            results={}
            for policy in POLICIES:
                batch=[simulate(policy,pair,f) for pair,f in episodes]
                rows[policy].extend(batch);results[policy]=aggregate(batch)
                details[policy].append({'id':case['id'],'episodes':batch})
                assert all(results[policy][k]==0 for k in ('false_hypothesis','false_configuration','false_pair','truth_pair_lost'))
                if policy=='optimal':
                    assert tuple(results[policy]['worst_lexicographic_residual'])==v
                    for target in ('hypothesis','pair'):
                        if gs[target] is not None and gs[target]<=b:
                            guaranteed[target]+=len(batch);guaranteed_contracts[target]+=1
                            assert all(r['correct_'+target] for r in batch)
            for baseline in ('greedy','audit_first'):
                bv=tuple(results[baseline]['worst_lexicographic_residual'])
                assert v<=bv
                gains['lex_vs_'+baseline]+=v<bv
            old=get('E037_content',());old_v=old['optimal_worst_residual'];old_g=old['minimum_guaranteed_identification_cost']
            assert v[0]<=old_v
            gains['primary_vs_E037']+=v[0]<old_v
            gains['hypothesis_guarantee_vs_E037']+=gs['hypothesis'] is not None and (old_g is None or gs['hypothesis']<old_g)
            if case['family']=='uninformative':
                assert (v[0],gs['hypothesis'])==(old_v,old_g)
                gains['uninformative_controls']+=1
            cases.append({'id':case['id'],'family':case['family'],'budget':b,'admissible_episodes':len(episodes),
                'oracle_lex_residual':list(v),'oracle_guaranteed_costs':gs,'E037_worst_hypotheses':old_v,
                'E037_minimum_hypothesis_guaranteed_cost':old_g,'results':results})
            states+=len(checked)
            if case['budget_level']==1:
                # First coherent vector that imitates a different content hypothesis
                # and is forbidden under the true pair's configuration.
                outside=next(((p,q,f) for p in pairs for q in pairs if p[0]!=q[0]
                              for f in [frozenset(k for k in P if expected(p,k)!=expected(q,k))]
                              if not accepts(C[p[1]],channels,f)),None)
                if outside:
                    p,q,f=outside
                    stress.append({'contract':case['id'],'mimicked_pair':list(q),'episode':simulate('optimal',p,f)})
                spoof=next(((p,q,f) for p in pairs for q in pairs if p[0]==q[0] and p[1]!=q[1]
                            for f in [frozenset(k for k in P if channels[k]=='audit' and expected(p,k)!=expected(q,k))]
                            if not accepts(C[p[1]],channels,f)),None)
                if spoof:
                    p,q,f=spoof
                    audit_spoofs.append({'contract':case['id'],'mimicked_pair':list(q),'episode':simulate('optimal',p,f)})
            print(split,case['id'],len(episodes),'episodes/policy',flush=True)
        summary={p:aggregate(rows[p]) for p in POLICIES}
        assert all(r['episodes']==summary['optimal']['episodes'] for r in summary.values())
        report['splits'][split]={'contracts':len(cases),'oracle_checked_distinct_histories':states,'oracle_equal_contracts':len(cases),
            'guaranteed_contracts':guaranteed_contracts,'guaranteed_episodes':guaranteed,'gains':gains,'policies':summary,
            'cases':cases,'outside_joint_stress':stress,'audit_only_spoof_stress':audit_spoofs,
            'checks':{'oracle_equal_at_visited_histories':True,'zero_false_identification_or_truth_pair_loss':True,
                      'budget_available_unique':True,'hypothesis_and_pair_guaranteed_identified':True,
                      'lex_minimax_not_worse_than_baselines':True,'uninformative_control_agreement':True}}
        for p in POLICIES:
            write_or_verify(OUT/f'audit_probe_cases_{split}_{p}_v1.json',
                {'experiment':'E-038','split':split,'policy':p,**compact_detail(details[p])},args.write_report)
        print(split,json.dumps(summary,ensure_ascii=False),gains,flush=True)
    write_or_verify(OUT/'audit_probe_v1.json',report,args.write_report)

if __name__=='__main__':
    main()
