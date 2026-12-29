"""E-034 authored family matrices and distinct deterministic seeds; no planner."""
import json,random
from pathlib import Path
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).resolve().parent
FAMILIES=('boolean16','separable','weighted','blocked','twins','random')
SEEDS={'calibration':314159,'test':271828}
def build(family,i,rng):
    if family=='boolean16':
        p=4;masks=list(range(16));costs=[1+(i+j)%3 for j in range(p)];available=[True]*p
        rng.shuffle(costs)
    elif family=='separable':
        p=6;masks=rng.sample(range(1<<p),8);costs=[1+rng.randrange(3) for _ in range(p)];available=[True]*p
    elif family=='weighted':
        p=7;masks=rng.sample(range(1<<p),10);costs=[1,1,2,3,5,8,13];rng.shuffle(costs);available=[True]*p
    elif family=='blocked':
        p=6;roots=rng.sample(range(16),4);masks=[x+16*j for x in roots for j in (0,1)]
        costs=[1+rng.randrange(4) for _ in range(p)];available=[True]*4+[False]*2
    elif family=='twins':
        p=5;masks=[x for x in rng.sample(range(1<<p),5) for _ in range(2)]
        costs=[1+rng.randrange(4) for _ in range(p)];available=[True]*p
    else:
        p=8;masks=rng.sample(range(1<<p),6+i*3);costs=[1+rng.randrange(6) for _ in range(p)];available=[True]*6+[bool(rng.randrange(2)),True]
    rng.shuffle(masks)
    probes=[{'id':f'p{j:02d}','cost':c,'available':a} for j,(c,a) in enumerate(zip(costs,available))]
    hypotheses=[{'id':f'h{j:02d}','predictions':{f'p{k:02d}':(x>>k)&1 for k in range(p)}} for j,x in enumerate(masks)]
    total=sum(c for c,a in zip(costs,available) if a)
    budgets=sorted({min(costs),max(min(costs)+1,total//3),total})
    assert len(budgets)==3 and max(budgets)<=64
    return probes,hypotheses,budgets

def main():
    cases=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for family in FAMILIES:
            for i in range(3):
                probes,hypotheses,budgets=build(family,i,rng)
                base=f'{split}_{family}_{i}'
                for j,b in enumerate(budgets):
                    contract={'schema':1,'kind':'finite_binary_probe','budget':b,'probes':probes,'hypotheses':hypotheses}
                    cases.append({'id':base+'_'+str(j),'base':base,'family':family,'split':split,'budget_level':j,'contract':contract,'pin':_digest(contract)})
    obj={'schema':1,'experiment':'E-034','seeds':SEEDS,'cases':cases}
    (OUT/'contracts.json').write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    for split in SEEDS:
        cc=[x for x in cases if x['split']==split];print(split,len(cc),'bases',len({x['base'] for x in cc}),'oracle episodes',sum(len(x['contract']['hypotheses']) for x in cc))
    example=next(x for x in cases if x['id']=='test_boolean16_0_2')
    transcript={'schema':1,'contract_sha256':example['pin'],'observations':[]}
    simulated={'schema':1,'contract_sha256':example['pin'],'observations':[{'probe':'p01','observed':0}]}
    for f,o in [('contract.json',example['contract']),('transcript.json',transcript),('transcript_simulated.json',simulated)]:
        (ROOT/'examples/active_probe'/f).write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    for f,pin in [('contract.sha256',example['pin']),('transcript.sha256',_digest(transcript)),('transcript_simulated.sha256',_digest(simulated))]:(ROOT/'examples/active_probe'/f).write_text(pin+'\n')
if __name__=='__main__':main()
