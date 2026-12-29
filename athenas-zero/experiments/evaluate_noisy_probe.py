"""E-035 exhaustive admissible error placements and independent history-based tree oracle."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from athenas_zero.noisy_probe import plan,MODES
from athenas_zero.active_probe import plan as ideal_plan
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/noisy_probe_v1/contracts.json';OUT=ROOT/'experiments/results/noisy_probe_v1.json';DETAIL=ROOT/'experiments/results'
POLICIES=('E034',*MODES)

def oracle(ct):
    H={h['id']:h['predictions'] for h in ct['hypotheses']};P={p['id']:p['cost'] for p in ct['probes'] if p['available']};e=ct['max_errors']
    @lru_cache(None)
    def survivors(hist):return tuple(sorted(h for h in H if sum(H[h][p]!=y for p,y in hist)<=e))
    def choices(hist):
        used={p for p,y in hist}
        for p in P:
            if p in used:continue
            branches=tuple(q for y in (0,1) if survivors(q:=tuple(sorted((*hist,(p,y))))))
            # Explicit enumeration considers even one-answer choices.
            yield p,branches
    @lru_cache(None)
    def worst(hist,b):
        n=len(survivors(hist))
        if n<=1:return n
        return min([n]+[max(worst(q,b-P[p]) for q in branches) for p,branches in choices(hist) if P[p]<=b])
    @lru_cache(None)
    def guarantee(hist):
        if len(survivors(hist))<=1:return 0
        options=[]
        for p,branches in choices(hist):
            costs=[guarantee(q) for q in branches]
            if all(c is not None for c in costs):options.append(P[p]+max(costs))
        return min(options) if options else None
    return H,P,survivors,worst,guarantee

def make_runner(case,orc,examples):
    ct=case['contract'];pin=case['pin'];H,P,survivors,worst,guarantee=orc
    plain={**{k:v for k,v in ct.items() if k!='max_errors'},'kind':'finite_binary_probe'};pp=_digest(plain)
    @lru_cache(None)
    def get(mode,hist):
        use=plain if mode=='E034' else ct;cp=pp if mode=='E034' else pin
        tr={'schema':1,'contract_sha256':cp,'observations':[{'probe':p,'observed':y} for p,y in hist]}
        o=ideal_plan(use,cp,tr,_digest(tr)) if mode=='E034' else plan(use,cp,tr,_digest(tr),mode)
        assert o['spent']==sum(P[p] for p,y in hist) and o['spent']<=ct['budget'] and not o['observations_acquired'] and not o['hypothesis_truth_verified']
        if mode!='E034':
            key=tuple(sorted(hist));s=survivors(key);g=guarantee(key) if s else None
            assert tuple(o['survivors'])==s and o['optimal_worst_residual']==worst(key,o['remaining_budget']) and o['minimum_guaranteed_identification_cost']==g
            assert not o['error_bound_verified']
            if mode=='optimal' and o['recommendation']:assert o['recommendation']['optimal_residual_after_request']==o['optimal_worst_residual']
            if examples is not None and mode=='optimal':examples.setdefault(o['status'],(ct,pin,tr,o))
        return o
    def simulate(mode,truth,flips):
        hist=();trace=[];retained=True
        for _ in range(len(P)+1):
            o=get(mode,hist);retained &= truth in o['survivors']
            rec=o['recommendation']
            if rec is None:break
            p=rec['probe'];assert p in P and p not in {k for k,y in hist} and P[p]<=o['remaining_budget']
            y=H[truth][p]^int(p in flips);hist=hist+((p,y),);trace.append([p,y])
        else:raise ValueError('Nonterminating planner')
        identified=o['status'] in ('identified_relative_to_contract','identified_under_error_bound');correct=identified and o['survivors']==[truth]
        return {'truth':truth,'error_positions':sorted(flips),'observed_errors':sum(p in flips for p,y in hist),'status':o['status'],'survivors':o['survivors'],'correct':correct,'identified':identified,'truth_retained':bool(retained),'spent':o['spent'],'remaining':len(o['survivors']),'trace':trace}
    return get,simulate

def aggregate(v):
    return {'episodes':len(v),'correct':sum(x['correct'] for x in v),'wrong_identified':sum(x['identified'] and not x['correct'] for x in v),'truth_lost':sum(not x['truth_retained'] for x in v),'refused_or_unresolved':sum(not x['identified'] for x in v),'worst_residual':max((x['remaining'] for x in v),default=0),'total_cost':sum(x['spent'] for x in v),'max_cost':max((x['spent'] for x in v),default=0)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-035','corpus_sha256':_digest(data),'frozen_E034_sha256':sha256((ROOT/'src/athenas_zero/active_probe.py').read_bytes()).hexdigest(),'splits':{}}
    examples={};details={};faults={}
    for split in data['seeds']:
        cases=[r for r in data['cases'] if r['split']==split];allrows=defaultdict(list);family=defaultdict(lambda:defaultdict(list));per=[];details[split]=[];faults[split]=[]
        checks={'worst_matches_oracle':True,'guaranteed_cost_matches_oracle':True,'constraints_all':True,'robust_truth_retained':True,'no_robust_wrong_identifications':True,'guaranteed_identification':True,'never_worse_than_noisy_baselines':True,'zero_error_value_agreement_E034':True}
        for case in cases:
            ct=case['contract'];H,P,survivors,worst,guarantee=orc=oracle(ct);e=ct['max_errors'];b=ct['budget'];g=guarantee(());v=worst((),b)
            get,simulate=make_runner(case,orc,examples if split=='test' else None);initial=get('optimal',())
            checks['worst_matches_oracle'] &= initial['optimal_worst_residual']==v
            checks['guaranteed_cost_matches_oracle'] &= initial['minimum_guaranteed_identification_cost']==g
            if e==0:
                old=get('E034',());checks['zero_error_value_agreement_E034'] &= (old['optimal_worst_residual']==v and old['minimum_guaranteed_identification_cost']==g)
            flips=[frozenset(q) for k in range(min(e,len(P))+1) for q in combinations(sorted(P),k)]
            results={}
            for mode in POLICIES:
                rows=[simulate(mode,h,f) for h in sorted(H) for f in flips]
                allrows[mode].extend(rows);family[case['family']][mode].extend(rows);results[mode]=aggregate(rows)
                if mode!='E034':
                    checks['robust_truth_retained'] &= all(x['truth_retained'] for x in rows)
                    checks['no_robust_wrong_identifications'] &= all(not x['identified'] or x['correct'] for x in rows)
                if mode=='optimal':
                    checks['worst_matches_oracle'] &= results[mode]['worst_residual']==v
                    checks['guaranteed_identification'] &= g is None or g>b or all(x['correct'] for x in rows)
                details[split].append({'contract':case['id'],'family':case['family'],'budget':b,'max_errors':e,'oracle_worst_residual':v,'oracle_guaranteed_cost':g,'mode':mode,'episodes':rows})
            checks['never_worse_than_noisy_baselines'] &= all(results['optimal']['worst_residual']<=results[p]['worst_residual'] for p in ('fixed','greedy'))
            per.append({'id':case['id'],'family':case['family'],'budget':b,'max_errors':e,'oracle_worst_residual':v,'oracle_guaranteed_cost':g,'metrics':results})
            if case['budget_level']==1 and e>0 and g is not None and g<=b and len(H)>1:
                truth,reply=sorted(H)[:2];f={p for p in P if H[truth][p]!=H[reply][p]};assert len(f)>e
                row=simulate('optimal',truth,f);faults[split].append({'contract':case['id'],'reply_hypothesis':reply,**row})
        gains={p:sum(x['metrics']['optimal']['worst_residual']<x['metrics'][p]['worst_residual'] for x in per) for p in ('fixed','greedy')}
        report['splits'][split]={'contracts':len(cases),'matrices':len({x['base'] for x in cases}),'metrics':{p:aggregate(allrows[p]) for p in POLICIES},'families':{f:{p:aggregate(rows) for p,rows in md.items()} for f,md in sorted(family.items())},'per_contract':per,'strict_worst_residual_gains':gains,'guaranteed_contracts':sum(x['oracle_guaranteed_cost'] is not None and x['oracle_guaranteed_cost']<=x['budget'] for x in per),'guaranteed_episodes':sum(x['metrics']['optimal']['episodes'] for x in per if x['oracle_guaranteed_cost'] is not None and x['oracle_guaranteed_cost']<=x['budget']),'unseparable_contracts':sum(x['oracle_guaranteed_cost'] is None for x in per),'beyond_bound_faults':aggregate(faults[split]),'checks':checks,'pass':all(checks.values())}
        print(split,report['splits'][split]['metrics'],gains,checks,'beyond',aggregate(faults[split]),flush=True)
    # Inconsistent transcript: 2 discrepancies for both candidates, limit 1.
    ct={'schema':1,'kind':'finite_noisy_binary_probe','budget':4,'max_errors':1,'probes':[{'id':f'p{i}','cost':1,'available':True} for i in range(4)],
        'hypotheses':[{'id':f'h{j}','predictions':{f'p{i}':j for i in range(4)}} for j in (0,1)]}
    pin=_digest(ct);tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':f'p{i}','observed':i//2} for i in range(4)]}
    control=plan(ct,pin,tr,_digest(tr));assert control['status']=='inconsistent_under_error_bound';examples[control['status']]=(ct,pin,tr,control)
    cli=[]
    with tempfile.TemporaryDirectory() as tmp:
        cp=Path(tmp)/'contract';tp=Path(tmp)/'transcript'
        def run(ct,pin,tr,trpin):
            cp.write_text(json.dumps(ct,ensure_ascii=False));tp.write_text(json.dumps(tr,ensure_ascii=False))
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-noisy-probe','--probe-contract',str(cp),'--probe-contract-sha256',pin,'--transcript',str(tp),'--transcript-sha256',trpin],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
        for status,(ct,pin,tr,o) in sorted(examples.items()):
            q=run(ct,pin,tr,_digest(tr));code=0 if status in ('request_observation','identified_under_error_bound') else 4
            cli.append({'status':status,'pass':q.returncode==code and all(json.loads(q.stdout).get(k)==v for k,v in o.items()) and not {'state','trace','initial','terminal'}&json.loads(q.stdout).keys()})
        q=run(ct,pin,tr,'0'*64);cli.append({'status':'input_error_transcript_pin','pass':q.returncode==2 and not q.stdout and 'Transcript pin mismatch' in q.stderr})
        q=run(ct,'0'*64,tr,_digest(tr));cli.append({'status':'input_error_contract_pin','pass':q.returncode==2 and not q.stdout and 'Noisy contract pin mismatch' in q.stderr})
    assert all(x['pass'] for x in cli)
    report['cli']=cli;report['inconsistent_control']=control;report['finite_bounded_error_target_pass']=all(x['pass'] for x in report['splits'].values());report['truth_verifier_promoted']=False
    write_or_verify(OUT,report,a.write_report)
    for split in data['seeds']:
        # Keep individual reports small and independently downloadable; separate routes.
        for mode in POLICIES:
            write_or_verify(DETAIL/f'noisy_probe_cases_{split}_{mode}_v1.json',{'schema':1,'experiment':'E-035','split':split,'mode':mode,'cases':[x for x in details[split] if x['mode']==mode],'beyond_bound_faults':faults[split] if mode=='optimal' else []},a.write_report)
    print('CLI',len(cli),'finite_bounded_error_target_pass',report['finite_bounded_error_target_pass'],flush=True)
if __name__=='__main__':main()
