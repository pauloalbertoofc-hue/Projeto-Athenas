"""E-035 deterministic abstract codebooks/costs; no inference or planner imported."""
import json,random
from pathlib import Path
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
FAMILIES=('triple_code','distance_five','short_distance','blocked_code','weighted_code','random','ideal')
SEEDS={'calibration':628319,'test':161803}
def hamming(data):
    v=[0]*8
    for i,j in enumerate((3,5,6,7)):v[j]=data>>i&1
    for i in (1,2,4):v[i]=sum(v[j] for j in range(1,8) if j&i)%2
    return tuple(v[1:])
def matrix(family,i,rng):
    if family in ('triple_code','blocked_code'):
        patterns=[(a,)*3+(b,)*3 for a in (0,1) for b in (0,1)];e=1
        available=[True]*6 if family=='triple_code' else [True,True,False,True,True,False]
        costs=[1+rng.randrange(3) for _ in range(6)]
    elif family=='distance_five':
        n=5+2*i;patterns=[(0,)*n,(1,)*n];e=2;available=[True]*n;costs=[1+rng.randrange(3) for _ in range(n)]
    elif family=='short_distance':
        patterns=[(a,)*2+(b,)*2 for a in (0,1) for b in (0,1)];e=1;available=[True]*4;costs=[1+rng.randrange(3) for _ in range(4)]
    elif family=='weighted_code':
        patterns=[hamming(x) for x in rng.sample(range(16),4+2*i)];e=1;available=[True]*7;costs=[1,1,2,3,5,8,13];rng.shuffle(costs)
    elif family=='random':
        n=6+i;patterns=[tuple(x>>j&1 for j in range(n)) for x in rng.sample(range(1<<n),6)];e=1+i;available=[True]*n;costs=[1+rng.randrange(4) for _ in range(n)]
    else:
        n=4;patterns=[tuple(x>>j&1 for j in range(n)) for x in rng.sample(range(16),4+2*i)];e=0;available=[True]*n;costs=[1+rng.randrange(3) for _ in range(n)]
    # Permute the probe columns, including costs and availability.
    order=list(range(len(costs)));rng.shuffle(order);rng.shuffle(patterns)
    probes=[{'id':f'p{k:02d}','cost':costs[j],'available':available[j]} for k,j in enumerate(order)]
    hyps=[{'id':f'h{k:02d}','predictions':{p['id']:row[j] for p,j in zip(probes,order)}} for k,row in enumerate(patterns)]
    total=sum(p['cost'] for p in probes if p['available']);return probes,hyps,e,[total//2,total]

def main():
    cases=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for f in FAMILIES:
            for i in range(2):
                p,h,e,budgets=matrix(f,i,rng);base=f'{split}_{f}_{i}'
                for j,b in enumerate(budgets):
                    ct={'schema':1,'kind':'finite_noisy_binary_probe','budget':b,'max_errors':e,'probes':p,'hypotheses':h}
                    cases.append({'id':base+'_'+str(j),'base':base,'split':split,'family':f,'budget_level':j,'contract':ct,'pin':_digest(ct)})
    obj={'schema':1,'experiment':'E-035','seeds':SEEDS,'cases':cases}
    (OUT/'contracts.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    for s in SEEDS:print(s,len([x for x in cases if x['split']==s]))
    ex=next(x for x in cases if x['id']=='test_triple_code_0_1');ct=ex['contract'];pin=ex['pin']
    t={'schema':1,'contract_sha256':pin,'observations':[]}
    # Explicit simulation: first available probe has output opposite h00.
    p=next(x['id'] for x in ct['probes'] if x['available']);y=ct['hypotheses'][0]['predictions'][p]^1
    sim={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y}]}
    for f,o in [('contract.json',ct),('transcript.json',t),('transcript_simulated.json',sim)]:(ROOT/'examples/noisy_probe'/f).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    for f,d in [('contract.sha256',pin),('transcript.sha256',_digest(t)),('transcript_simulated.sha256',_digest(sim))]:(ROOT/'examples/noisy_probe'/f).write_text(d+'\n')
if __name__=='__main__':main()
