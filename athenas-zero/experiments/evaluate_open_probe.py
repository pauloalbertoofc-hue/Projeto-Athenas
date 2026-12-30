"""E-039: exhaustive admissible internal/external episodes and independent oracle."""
from __future__ import annotations
import argparse
import json
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations,product
from pathlib import Path
from athenas_zero.open_probe import plan
from athenas_zero.audit_probe import plan as frozen_plan
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data/open_probe_v1/contracts.json'
OUT=ROOT/'experiments/results'
POLICIES=('E038_closed','posthoc','greedy','optimal')
TARGETS=('coverage','content_decision','pair_decision')
COLUMNS=('truth_kind','truth_annotation','word','trace','decision','accepted_pair','coverage','known_pairs',
         'outside_pattern_ids','correct_known_pair','false_known_pair','correct_outside','false_outside','retained','spent','terminal_score')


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
    patterns={p['id']:p for p in c['outside_patterns']}
    pairs=tuple((h,k) for h in sorted(H) for k in sorted(C))
    def expected(pair,p):
        h,k=pair
        return H[h][p] if channels[p]=='content' else C[k]['audit_predictions'][p]
    @lru_cache(None)
    def known(hist):
        return tuple(pair for pair in pairs if accepts(C[pair[1]],channels,{p for p,y in hist if expected(pair,p)!=y}))
    @lru_cache(None)
    def outside(hist):
        return tuple(k for k,p in sorted(patterns.items()) if all(p['responses'][j] is None or p['responses'][j]==y for j,y in hist))
    @lru_cache(None)
    def score(hist):
        ps=known(hist)
        return int(bool(ps) and bool(outside(hist))),len({h for h,k in ps}),len(ps)
    def coverage(hist):
        a,b=bool(known(hist)),bool(outside(hist))
        return 'ambiguous' if a and b else 'inside_only' if a else 'outside_only' if b else 'inconsistent'
    def choices(hist):
        used=dict(hist)
        for p in P:
            if p in used:continue
            yield p,tuple(q for y in (0,1) if known(q:=tuple(sorted((*hist,(p,y))))) or outside(q))
    @lru_cache(None)
    def worst(hist,b):
        v=score(hist)
        if v[0]==0 and v[2]<=1:return v
        return min([v]+[max(worst(q,b-P[p]) for q in branches) for p,branches in choices(hist) if P[p]<=b])
    @lru_cache(None)
    def labels(hist,target):
        values={('inside',) if target=='coverage' else ('inside',h) if target=='content_decision' else ('inside',h,k)
                for h,k in known(hist)}
        if outside(hist):values.add(('outside',))
        return frozenset(values)
    @lru_cache(None)
    def guarantee(hist,target):
        n=len(labels(hist,target))
        if n<=1:return 0 if n else None
        options=[]
        for p,branches in choices(hist):
            costs=[guarantee(q,target) for q in branches]
            if all(v is not None for v in costs):options.append(P[p]+max(costs))
        return min(options) if options else None
    return H,C,P,channels,patterns,pairs,expected,known,outside,score,coverage,worst,guarantee


def known_contract(c):
    return {**{k:c[k] for k in ('schema','budget','probes','hypotheses','configurations')},'kind':'finite_audit_binary_probe'}


def runner(case,orc):
    c=case['contract'];H,C,P,channels,patterns,pairs,expected,known,outside,score,coverage,worst,guarantee=orc
    old=known_contract(c);old_pin=_digest(old);pin=_digest(c);checked=set()
    @lru_cache(None)
    def get_closed(hist):
        tr={'schema':1,'contract_sha256':old_pin,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        o=frozen_plan(old,old_pin,tr,_digest(tr))
        assert o['spent']==sum(P[p] for p,y in hist)<=c['budget']
        assert not o['observations_acquired'] and not o['hypothesis_truth_verified']
        return o
    @lru_cache(None)
    def get_open(mode,hist):
        tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        o=plan(c,pin,tr,_digest(tr),mode)
        assert tuple((p['hypothesis'],p['configuration']) for p in o['surviving_known_pairs'])==known(hist)
        assert tuple(o['compatible_outside_pattern_ids'])==outside(hist)
        assert o['coverage']==coverage(hist)
        v=worst(hist,o['remaining_budget'])
        assert o['optimal_worst_residual']=={'coverage_ambiguity':v[0],'known_hypotheses':v[1],'known_pairs':v[2]}
        assert o['minimum_guaranteed_decision_costs']=={k:guarantee(hist,k) for k in TARGETS}
        assert o['spent']==sum(P[p] for p,y in hist)<=c['budget']
        assert not o['observations_acquired'] and not o['hypothesis_truth_verified'] and not o['outside_family_complete_verified']
        if mode=='optimal' and o['recommendation']:
            assert o['recommendation']['optimal_residual_after_request']==o['optimal_worst_residual']
        checked.add(hist)
        return o
    def simulate(policy,truth_kind,annotation,word):
        hist=();trace=[];retained=True
        expected_word=dict(zip(sorted(P),word))
        true_patterns={k for k,p in patterns.items() if (p['hypothesis'],p['configuration'])==annotation
                       and all(p['responses'][j] is None or p['responses'][j]==y for j,y in expected_word.items())}
        decision='refuse';accepted=None
        for _ in range(len(P)+1):
            # True-admissible world retention at every visited prefix.
            if truth_kind=='known':retained &= annotation in known(hist)
            elif truth_kind=='outside':retained &= bool(true_patterns.intersection(outside(hist)))
            if policy=='E038_closed':
                o=get_closed(hist)
                if truth_kind=='known':
                    retained &= annotation in [(p['hypothesis'],p['configuration']) for p in o['surviving_pairs']]
                elif truth_kind=='outside':
                    retained=False  # closed model has no outside state by definition
                if o['pair_identified_conditionally']:
                    p=o['surviving_pairs'][0];decision='accept_known';accepted=(p['hypothesis'],p['configuration']);break
                r=o['recommendation']
            else:
                o=get_open('optimal' if policy=='posthoc' else policy,hist)
                if o['known_pair_identified_conditionally']:
                    decision='accept_known';p=o['surviving_known_pairs'][0];accepted=(p['hypothesis'],p['configuration']);break
                if o['outside_only_conditionally']:
                    decision='declare_outside';break
                r=get_closed(hist)['recommendation'] if policy=='posthoc' else o['recommendation']
            if r is None:break
            p=r['probe'];assert p in P and p not in dict(hist) and P[p]<=c['budget']-sum(P[j] for j,y in hist)
            y=expected_word[p];trace.append([p,y]);hist=tuple(sorted((*hist,(p,y))))
        else:raise AssertionError('Nonterminating policy')
        return {'truth_kind':truth_kind,'truth_annotation':list(annotation),'word':list(word),'trace':trace,
            'decision':decision,'accepted_pair':list(accepted) if accepted else None,'coverage':coverage(hist),
            'known_pairs':[list(p) for p in known(hist)],'outside_pattern_ids':list(outside(hist)),
            'correct_known_pair':decision=='accept_known' and truth_kind=='known' and accepted==annotation,
            'false_known_pair':decision=='accept_known' and (truth_kind!='known' or accepted!=annotation),
            'correct_outside':decision=='declare_outside' and truth_kind!='known',
            'false_outside':decision=='declare_outside' and truth_kind=='known','retained':bool(retained),
            'spent':sum(P[p] for p,y in hist),'terminal_score':list(score(hist))}
    return simulate,checked


def compact_details(cases):
    for case in cases:
        assert all(set(r)==set(COLUMNS) for r in case['episodes'])
    return {'format':'columnar_v1','columns':list(COLUMNS),'word_order':'sorted accessible probe IDs',
            'cases':[{'id':c['id'],'rows':[[r[k] for k in COLUMNS] for r in c['episodes']]} for c in cases]}


def aggregate(rows):
    known=[r for r in rows if r['truth_kind']=='known'];outside=[r for r in rows if r['truth_kind']=='outside']
    return {'episodes':len(rows),'known_episodes':len(known),'outside_episodes':len(outside),
        'correct_known_pairs':sum(r['correct_known_pair'] for r in known),
        'false_known_pairs':sum(r['false_known_pair'] for r in known),
        'false_known_accepts_on_outside':sum(r['false_known_pair'] for r in outside),
        'correct_outside':sum(r['correct_outside'] for r in outside),
        'false_outside':sum(r['false_outside'] for r in known),
        'refused_known':sum(r['decision']=='refuse' for r in known),'refused_outside':sum(r['decision']=='refuse' for r in outside),
        'truth_lost':sum(not r['retained'] for r in rows),'total_cost':sum(r['spent'] for r in rows),
        'worst_terminal_score':list(max(tuple(r['terminal_score']) for r in rows))}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');args=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-039','corpus_sha256':_digest(data),
        'frozen_E038_sha256':sha256((ROOT/'src/athenas_zero/audit_probe.py').read_bytes()).hexdigest(),'splits':{}}
    for split in data['seeds']:
        rows=defaultdict(list);details=defaultdict(list);cases=[];stress=[];states=0
        guarantees={k:0 for k in TARGETS};guaranteed_contracts={k:0 for k in TARGETS}
        gains={'score_vs_greedy':0,'score_vs_posthoc':0,'wildcard_controls':0}
        for case in (x for x in data['cases'] if x['split']==split):
            c=case['contract'];H,C,P,channels,patterns,pairs,expected,known,outside,score,coverage,worst,guarantee=orc=oracle(c)
            simulate,checked=runner(case,orc)
            b=c['budget'];v=worst((),b);gs={k:guarantee((),k) for k in TARGETS}
            ps=sorted(P);masks=[frozenset(f) for k in range(len(P)+1) for f in combinations(ps,k)]
            internal=[('known',pair,tuple(expected(pair,p)^int(p in f) for p in ps)) for pair in pairs for f in masks
                      if accepts(C[pair[1]],channels,f)]
            external=[]
            # Deduplicate by annotation and observable word, not pattern ID.
            seen=set()
            for pat in sorted(patterns.values(),key=lambda x:x['id']):
                label=(pat['hypothesis'],pat['configuration'])
                for word in product((0,1),repeat=len(ps)):
                    if all(pat['responses'][p] is None or pat['responses'][p]==y for p,y in zip(ps,word)) and (label,word) not in seen:
                        seen.add((label,word));external.append(('outside',label,word))
            episodes=internal+external
            results={}
            for policy in POLICIES:
                batch=[simulate(policy,*e) for e in episodes]
                rows[policy].extend(batch);results[policy]=aggregate(batch)
                details[policy].append({'id':case['id'],'episodes':batch})
                if policy!='E038_closed':
                    assert not results[policy]['truth_lost']
                    assert all(results[policy][k]==0 for k in ('false_known_pairs','false_known_accepts_on_outside','false_outside'))
                if policy=='optimal':
                    assert tuple(results[policy]['worst_terminal_score'])==v
                    for target in TARGETS:
                        if gs[target] is not None and gs[target]<=b:
                            guarantees[target]+=len(batch);guaranteed_contracts[target]+=1
                            if target=='coverage':
                                assert all(r['coverage']==('inside_only' if r['truth_kind']=='known' else 'outside_only') for r in batch)
                            elif target=='content_decision':
                                assert all(r['correct_outside'] or (r['truth_kind']=='known' and r['coverage']=='inside_only'
                                    and {p[0] for p in r['known_pairs']}=={r['truth_annotation'][0]}) for r in batch)
                            else:
                                assert all(r['correct_known_pair'] or r['correct_outside'] for r in batch)
            for policy in ('greedy','posthoc'):
                r=tuple(results[policy]['worst_terminal_score'])
                assert v<=r;gains['score_vs_'+policy]+=v<r
            if case['family']=='wildcard':
                assert gs['coverage'] is None
                assert all(results[p]['correct_known_pairs']==0 and results[p]['false_known_accepts_on_outside']==0 for p in POLICIES if p!='E038_closed')
                gains['wildcard_controls']+=1
            cases.append({'id':case['id'],'family':case['family'],'budget':b,'internal_episodes':len(internal),
                'external_episodes':len(external),'oracle_score':list(v),'oracle_guaranteed_decision_costs':gs,'results':results})
            states+=len(checked)
            if case['budget_level']==1:
                unrepresented=next(((pair,word) for pair in pairs for word in [tuple(expected(pair,p) for p in ps)]
                    if not any(all(pat['responses'][p] is None or pat['responses'][p]==y for p,y in zip(ps,word)) for pat in patterns.values())),None)
                if unrepresented:
                    pair,word=unrepresented
                    stress.append({'contract':case['id'],'mimicked_known_pair':list(pair),'episode':simulate('optimal','unrepresented',(None,None),word)})
            print(split,case['id'],len(internal),len(external),'episodes/policy',flush=True)
        summary={p:aggregate(rows[p]) for p in POLICIES}
        assert all(r['episodes']==summary['optimal']['episodes'] for r in summary.values())
        report['splits'][split]={'contracts':len(cases),'oracle_equal_contracts':len(cases),'oracle_checked_distinct_histories':states,
            'guaranteed_contracts':guaranteed_contracts,'guaranteed_episodes':guarantees,'gains':gains,'policies':summary,
            'cases':cases,'unrepresented_coherent_stress':stress,
            'checks':{'oracle_equal_at_visited_histories':True,'zero_false_accepts_or_false_outside_in_guards':True,'truth_retained_in_guards':True,
                      'budget_available_unique':True,'all_guaranteed_decisions_achieved':True,'minimax_not_worse_than_greedy_or_posthoc':True,
                      'wildcard_controls_safe':True}}
        for p in POLICIES:
            write_or_verify(OUT/f'open_probe_cases_{split}_{p}_v1.json',
                {'experiment':'E-039','split':split,'policy':p,**compact_details(details[p])},args.write_report)
        print(split,json.dumps(summary,ensure_ascii=False),gains,flush=True)
    write_or_verify(OUT/'open_probe_v1.json',report,args.write_report)

if __name__=='__main__':
    main()
