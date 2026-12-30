"""E-037 synthetic topology alternatives; no planner imported."""
import json
import random
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SEEDS={'calibration':1732050,'test':2236067}
FAMILIES=('uncertain_partition','uncertain_trust','overlap','fixed_partition','blocked','random')


def matrix(family,i,rng):
    n=6
    A=[0,1,2];B=[3,4,5];C=[0,2,4];D=[1,3,5]
    availability=[True]*n
    if family=='uncertain_partition':
        patterns=[(a,a,b,b,a,b) for a in (0,1) for b in (0,1)]
        specs=[(2,[(A,1),(B,1)]),(2,[(C,1),(D,1)])]
    elif family=='uncertain_trust':
        patterns=[(a,b,a,b,a,b) for a in (0,1) for b in (0,1)]
        specs=[(2,[(A,0),(B,2)]),(2,[(C,0),(D,2)])]
    elif family=='overlap':
        patterns=[(a,b,a,b,a,b) for a in (0,1) for b in (0,1)]
        # Caps 0 on cross-origin subsets deliver information otherwise lost;
        # both configurations have some groups covering multiple origins.
        specs=[(2,[(A,1),(B,1),([0,3],0),([1,4],1)]),
               (2,[(A,1),(B,1),([0,3],0),([2,5],1)])]
    elif family=='fixed_partition':
        patterns=[(0,)*6,(1,)*6,(0,0,0,1,1,1),(1,1,1,0,0,0)]
        specs=[(2,[(A,1),(B,0)]),(2,[(A,0),(B,1)])]
    elif family=='blocked':
        patterns=[(a,b,a,b,a,b) for a in (0,1) for b in (0,1)]
        specs=[(2,[(A,0),(B,2)]),(2,[(C,0),(D,2)])]
        availability[i]=False;availability[4]=False
    else:
        n=6+i
        patterns=[tuple(x>>j&1 for j in range(n)) for x in rng.sample(range(1<<n),5+i)]
        availability=[True]*n
        a=list(range(n));b=list(range(n));rng.shuffle(a);rng.shuffle(b)
        specs=[(2,[(a[:3],1),(a[3:],1),([a[0],a[-1]],0)]),
               (2,[(b[:3],1),(b[3:],1),([b[1],b[-1]],1)]),
               (1,[(a[:3],0),(a[3:],1)])]
    costs=[1+rng.randrange(4) for _ in range(n)]
    order=list(range(n));rng.shuffle(order);rng.shuffle(patterns)
    ps=[{'id':f'p{k:02d}','cost':costs[j],'available':availability[j]} for k,j in enumerate(order)]
    ids={j:p['id'] for j,p in zip(order,ps)}
    hypotheses=[{'id':f'h{k:02d}','predictions':{p['id']:row[j] for p,j in zip(ps,order)}} for k,row in enumerate(patterns)]
    configurations=[]
    for k,(global_e,groups) in enumerate(specs):
        configurations.append({'id':f'configuration{k}','global_max_errors':global_e,
            'groups':[{'id':f'g{g}','probes':sorted(ids[j] for j in subset),'max_errors':e}
                      for g,(subset,e) in enumerate(groups)]})
    total=sum(p['cost'] for p in ps if p['available'])
    return ps,hypotheses,configurations,[total//2,total]


def save(path,obj,indent=None):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=indent,separators=None if indent else (',',':'))+'\n')


def main():
    cases=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for family in FAMILIES:
            for i in range(2):
                p,h,cs,budgets=matrix(family,i,rng);base=f'{split}_{family}_{i}'
                for j,b in enumerate(budgets):
                    c={'schema':1,'kind':'finite_topology_binary_probe','budget':b,'probes':p,'hypotheses':h,'configurations':cs}
                    cases.append({'id':f'{base}_{j}','base':base,'split':split,'family':family,'budget_level':j,'contract':c,'pin':_digest(c)})
    save(HERE/'contracts.json',{'schema':1,'experiment':'E-037','seeds':SEEDS,'cases':cases})
    ex=next(x for x in cases if x['id']=='test_uncertain_trust_0_1')
    c=ex['contract'];pin=ex['pin']
    p=next(p for p in c['configurations'][0]['groups'][0]['probes'] if p in c['configurations'][1]['groups'][1]['probes'])
    y=c['hypotheses'][0]['predictions'][p]^1
    empty={'schema':1,'contract_sha256':pin,'observations':[]}
    sim={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y}]}
    for name,obj in [('contract',c),('transcript',empty),('transcript_simulated',sim)]:
        save(ROOT/'examples/topology_probe'/f'{name}.json',obj,indent=2)
        (ROOT/'examples/topology_probe'/f'{name}.sha256').write_text(_digest(obj)+'\n')
    print('contracts',len(cases))

if __name__=='__main__':
    main()
