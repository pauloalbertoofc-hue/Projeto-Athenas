"""E-034 finite exhaustive simulation, baseline policies and independent oracle."""
from __future__ import annotations
import argparse,json,os,subprocess,sys,tempfile
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from athenas_zero.active_probe import plan,MODES
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data/active_probe_v1/contracts.json'
OUT=ROOT/'experiments/results/active_probe_v1.json';DETAIL=ROOT/'experiments/results'

def reference_oracle(contract):
    """Enumerate available decision trees with explicit remaining-test tuples."""
    H={h['id']:h['predictions'] for h in contract['hypotheses']};P={p['id']:p['cost'] for p in contract['probes'] if p['available']}
    @lru_cache(None)
    def bound(s,tests,budget):
        if len(s)<=1:return len(s)
        outcomes=[len(s)]
        for p in tests:
            if P[p]>budget:continue
            left=tuple(h for h in s if H[h][p]==0);right=tuple(h for h in s if H[h][p]==1)
            if not left or not right:continue
            remaining=tuple(x for x in tests if x!=p)
            outcomes.append(max(bound(left,remaining,budget-P[p]),bound(right,remaining,budget-P[p])))
        return min(outcomes)
    @lru_cache(None)
    def cost(s,tests):
        if len(s)<=1:return 0
        outcomes=[]
        for p in tests:
            left=tuple(h for h in s if H[h][p]==0);right=tuple(h for h in s if H[h][p]==1)
            if not left or not right:continue
            remaining=tuple(x for x in tests if x!=p);a=cost(left,remaining);b=cost(right,remaining)
            if a is not None and b is not None:outcomes.append(P[p]+max(a,b))
        return min(outcomes) if outcomes else None
    return H,P,bound,cost

def simulate(case,mode,truth,reply,oracle,examples=None):
    contract=case['contract'];pin=case['pin'];H,P,bound,cost=oracle
    tr={'schema':1,'contract_sha256':pin,'observations':[]};trace=[];ok=True;match=True
    for step in range(len(P)+1):
        o=plan(contract,pin,tr,_digest(tr),mode);s=tuple(o['survivors']);used={x['probe'] for x in tr['observations']};tests=tuple(sorted(set(P)-used))
        match &= (o['optimal_worst_residual']==bound(s,tests,o['remaining_budget']) and o['minimum_guaranteed_identification_cost']==(cost(s,tests) if s else None))
        ok &= (o['spent']==sum(P[x['probe']] for x in tr['observations']) and o['spent']<=contract['budget'] and not o['observations_acquired'] and not o['hypothesis_truth_verified'])
        if examples is not None:examples.setdefault(o['status'],(contract,pin,json.loads(json.dumps(tr)),o))
        if o['recommendation'] is None:break
        rec=o['recommendation'];p=rec['probe']
        if p not in P or p in used or P[p]>o['remaining_budget'] or not rec['if_0'] or not rec['if_1']:raise ValueError('Invalid requested experiment')
        if mode=='optimal':match &= rec['optimal_residual_after_request']==o['optimal_worst_residual']
        y=H[reply][p];trace.append({'probe':p,'response':y,'cost':P[p],'survivors_before':len(s),'optimal_remaining':o['optimal_worst_residual']})
        tr['observations'].append({'probe':p,'observed':y})
    else:raise ValueError('Simulation did not terminate')
    identified=o['status']=='identified_relative_to_contract';correct=identified and o['survivors']==[truth]
    equiv=sum(all(H[h][p]==H[truth][p] for p in P) for h in H)
    return {'truth':truth,'reply_hypothesis':reply,'mode':mode,'status':o['status'],'survivors':o['survivors'],'identified':identified,'correct':correct,'spent':o['spent'],'remaining':len(o['survivors']),'trace':trace,'constraints_pass':bool(ok),'oracle_match':bool(match),'truth_retained':truth in o['survivors'],'equivalent_class_size':equiv}

def aggregate(items):
    return {'episodes':len(items),'identified':sum(x['identified'] for x in items),'correct':sum(x['correct'] for x in items),'wrong_identified':sum(x['identified'] and not x['correct'] for x in items),
            'worst_residual':max((x['remaining'] for x in items),default=0),'total_residual':sum(x['remaining'] for x in items),'total_cost':sum(x['spent'] for x in items),
            'max_cost':max((x['spent'] for x in items),default=0),'budget_limited':sum(x['status']=='budget_limited' for x in items),'indistinguishable':sum(x['status']=='indistinguishable' for x in items)}

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--write-report',action='store_true');a=ap.parse_args()
    data=json.loads(DATA.read_text());report={'schema':1,'experiment':'E-034','corpus_sha256':_digest(data),'frozen_E033_sha256':sha256((ROOT/'src/athenas_zero/replay.py').read_bytes()).hexdigest(),'splits':{}}
    details=[];examples={};faults=[]
    for split in data['seeds']:
        cases=[c for c in data['cases'] if c['split']==split];allitems=defaultdict(list);byfamily=defaultdict(lambda:defaultdict(list));per=[];checks={'worst_matches_oracle':True,'cost_matches_oracle':True,'constraints':True,'ideal_truth_never_lost':True,'no_wrong_ideal_identification':True,'guaranteed_identification':True,'no_identification_of_equivalents':True,'never_worse_than_baselines':True}
        fault_cases=[]
        for case in cases:
            ct=case['contract'];pin=case['pin'];oracle=reference_oracle(ct);H,P,bound,cost=oracle;allH=tuple(sorted(H));available=tuple(sorted(P))
            opt=bound(allH,available,ct['budget']);guarantee=cost(allH,available);start={'schema':1,'contract_sha256':pin,'observations':[]};initial=plan(ct,pin,start,_digest(start))
            checks['cost_matches_oracle'] &= initial['minimum_guaranteed_identification_cost']==guarantee
            checks['worst_matches_oracle'] &= initial['optimal_worst_residual']==opt
            results={}
            for mode in MODES:
                result=[simulate(case,mode,h,h,oracle,examples if split=='test' and mode=='optimal' else None) for h in allH]
                allitems[mode].extend(result);byfamily[case['family']][mode].extend(result);results[mode]=aggregate(result)
                checks['constraints'] &= all(x['constraints_pass'] for x in result)
                checks['ideal_truth_never_lost'] &= all(x['truth_retained'] for x in result)
                checks['no_wrong_ideal_identification'] &= all(not x['identified'] or x['correct'] for x in result)
                checks['no_identification_of_equivalents'] &= all(not x['identified'] for x in result if x['equivalent_class_size']>1)
                if mode=='optimal':
                    checks['worst_matches_oracle'] &= results[mode]['worst_residual']==opt and all(x['oracle_match'] for x in result)
                    checks['guaranteed_identification'] &= guarantee is None or guarantee>ct['budget'] or all(x['correct'] for x in result)
                details.append({'contract':case['id'],'split':split,'family':case['family'],'budget':ct['budget'],'oracle_worst_residual':opt,'oracle_guaranteed_cost':guarantee,'mode':mode,'episodes':result})
            checks['never_worse_than_baselines'] &= all(results['optimal']['worst_residual']<=results[p]['worst_residual'] for p in ('fixed','greedy'))
            per.append({'id':case['id'],'family':case['family'],'budget':ct['budget'],'oracle_worst_residual':opt,'oracle_guaranteed_cost':guarantee,'metrics':results})
            if case['budget_level']==2:
                # Coherent wrong responses: select a different hypothesis with
                # unique accessible vector, solely from declared matrix.
                unique=[h for h in allH if sum(all(H[h][p]==H[k][p] for p in P) for k in H)==1]
                if unique:
                    reply=unique[0];truth=next((h for h in allH if h!=reply),None)
                    if truth is not None:
                        v=simulate(case,'optimal',truth,reply,oracle);fault_cases.append(v);faults.append({'split':split,'contract':case['id'],**v})
        gains={p:sum(q['metrics']['optimal']['worst_residual']<q['metrics'][p]['worst_residual'] for q in per) for p in ('fixed','greedy')}
        checks['strict_gain_fixed']=gains['fixed']>0;checks['strict_gain_greedy']=gains['greedy']>0
        report['splits'][split]={'contracts':len(cases),'bases':len({c['base'] for c in cases}),'metrics':{p:aggregate(v) for p,v in allitems.items()},
                'families':{f:{p:aggregate(v) for p,v in md.items()} for f,md in sorted(byfamily.items())},'per_contract':per,'strict_worst_residual_gains':gains,
                'guaranteed_contracts':sum(q['oracle_guaranteed_cost'] is not None and q['oracle_guaranteed_cost']<=q['budget'] for q in per),
                'indistinguishable_contracts':sum(q['oracle_guaranteed_cost'] is None for q in per),'faults_coherent_wrong':aggregate(fault_cases),'checks':checks,'pass':all(checks.values())}
        print(split,report['splits'][split]['metrics'],gains,checks,'faults',aggregate(fault_cases),flush=True)
    # Explicit inconsistent observations from a transcript outside declared family.
    ct={'schema':1,'kind':'finite_binary_probe','budget':2,'probes':[{'id':p,'cost':1,'available':True} for p in ('p','q')],
        'hypotheses':[{'id':f'h{i}','predictions':{'p':i,'q':i}} for i in (0,1)]}
    pin=_digest(ct);tr={'schema':1,'contract_sha256':pin,'observations':[{'probe':'p','observed':0},{'probe':'q','observed':1}]}
    o=plan(ct,pin,tr,_digest(tr));assert o['status']=='inconsistent_observations' and not o['survivors'];examples[o['status']]=(ct,pin,tr,o);inconsistent_control=o
    cli=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);cp=tmp/'contract';tp=tmp/'transcript'
        def run(ct,pin,tr,trpin):
            cp.write_text(json.dumps(ct,ensure_ascii=False));tp.write_text(json.dumps(tr,ensure_ascii=False))
            return subprocess.run([sys.executable,'-m','athenas_zero','plan-active-probe','--probe-contract',str(cp),'--probe-contract-sha256',pin,'--transcript',str(tp),'--transcript-sha256',trpin],env=dict(os.environ,PYTHONPATH=str(ROOT/'src')),capture_output=True,text=True)
        for status,(ct,pin,tr,o) in sorted(examples.items()):
            q=run(ct,pin,tr,_digest(tr));expected=0 if status in ('request_observation','identified_relative_to_contract') else 4
            cli.append({'status':status,'pass':q.returncode==expected and all(json.loads(q.stdout).get(k)==v for k,v in o.items()) and not {'state','trace','initial','terminal'}&json.loads(q.stdout).keys()})
        q=run(ct,pin,tr,'0'*64);cli.append({'status':'input_error_transcript_pin','pass':q.returncode==2 and not q.stdout and 'Transcript pin mismatch' in q.stderr})
        q=run(ct,'0'*64,tr,_digest(tr));cli.append({'status':'input_error_contract_pin','pass':q.returncode==2 and not q.stdout and 'Probe contract pin mismatch' in q.stderr})
    assert all(q['pass'] for q in cli)
    report['cli']=cli;report['inconsistent_control']=inconsistent_control;report['finite_planning_target_pass']=all(v['pass'] for v in report['splits'].values());report['truth_verifier_promoted']=False
    write_or_verify(OUT,report,a.write_report)
    for split in data['seeds']:
        write_or_verify(DETAIL/f'active_probe_cases_{split}_v1.json',{'schema':1,'experiment':'E-034','split':split,'cases':[d for d in details if d['split']==split],'coherent_faults':[d for d in faults if d['split']==split]},a.write_report)
    print('CLI',len(cli),'finite_planning_target_pass',report['finite_planning_target_pass'],flush=True)
if __name__=='__main__':main()
