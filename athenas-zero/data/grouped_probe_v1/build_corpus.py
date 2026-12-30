"""Deterministic synthetic source partitions; no planner imported."""
import json
import random
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SEEDS = {'calibration': 3141592, 'test': 2718281}
FAMILIES = ('restricted_origin', 'global_only', 'crossed_profiles', 'redundant_origin', 'blocked', 'random')


def matrix(family, i, rng):
    if family == 'restricted_origin':
        # Two accurate discriminants, noisy copies from another origin.
        patterns = [(a,b,a,a,b,b) for a in (0,1) for b in (0,1)]
        groups = ['g0','g0','g1','g1','g1','g1']
        bounds = [(1,0,1), (2,0,2)]
    elif family == 'global_only':
        n = 5+i
        patterns = [(0,)*n, (1,)*n] + ([(0,1)*3] if i else [])
        groups = ['g0','g0']+['g1']*(n-2)
        bounds = [(1+i,1+i,1+i)]
    elif family == 'crossed_profiles':
        # One of two origins may be faulty, not both; profile is fixed.
        patterns = [(a,a,a,b,b,b) for a in (0,1) for b in (0,1)]
        groups = ['g0']*3+['g1']*3
        bounds = [(2,2,0), (2,0,2)]
    elif family == 'redundant_origin':
        patterns = [(a,a,a,a,b,b) for a in (0,1) for b in (0,1)]
        groups = ['g0']*4+['g1']*2
        bounds = [(2,2,0), (2,2,1)]
    elif family == 'blocked':
        patterns = [(a,b,a,a,b,b) for a in (0,1) for b in (0,1)]
        groups = ['g0','g0','g1','g1','g1','g1']
        bounds = [(1,0,1), (2,0,2)]
    else:
        n=6+i
        patterns = [tuple(v>>j&1 for j in range(n)) for v in rng.sample(range(1<<n),5+i)]
        groups = ['g0']*3+['g1']*(n-3)
        bounds = [(1,1,0), (2,1,2), (1,0,1)]
    n=len(groups)
    availability=[True]*n
    if family=='blocked':
        availability[i]=False
        availability[4]=False
    costs=[1+rng.randrange(4) for _ in range(n)]
    order=list(range(n));rng.shuffle(order);rng.shuffle(patterns)
    probes=[{'id':f'p{k:02d}','cost':costs[j],'available':availability[j]} for k,j in enumerate(order)]
    hypotheses=[{'id':f'h{k:02d}','predictions':{p['id']:row[j] for p,j in zip(probes,order)}} for k,row in enumerate(patterns)]
    origins={p['id']:groups[j] for p,j in zip(probes,order)}
    profiles=[{'id':f'assumption{k}','global_max_errors':e,'group_max_errors':{'g0':a,'g1':b}} for k,(e,a,b) in enumerate(bounds)]
    total=sum(p['cost'] for p in probes if p['available'])
    return probes,hypotheses,origins,profiles,[total//2,total]


def save(path,obj,indent=None):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=indent,separators=None if indent else (',',':'))+'\n')


def main():
    cases=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for f in FAMILIES:
            for i in range(2):
                p,h,g,profiles,budgets=matrix(f,i,rng)
                base=f'{split}_{f}_{i}'
                for j,b in enumerate(budgets):
                    c={'schema':1,'kind':'finite_grouped_binary_probe','budget':b,'probes':p,'hypotheses':h,'origins':g,'profiles':profiles}
                    cases.append({'id':f'{base}_{j}','base':base,'split':split,'family':f,'budget_level':j,'contract':c,'pin':_digest(c)})
    save(HERE/'contracts.json',{'schema':1,'experiment':'E-036','seeds':SEEDS,'cases':cases})
    # Simulated correction: one flip in origin g1 of crossed profiles.
    ex=next(x for x in cases if x['id']=='test_crossed_profiles_0_1')
    c=ex['contract'];pin=ex['pin'];p=next(p['id'] for p in c['probes'] if c['origins'][p['id']]=='g1')
    y=c['hypotheses'][0]['predictions'][p]^1
    empty={'schema':1,'contract_sha256':pin,'observations':[]}
    sim={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y}]}
    for name,obj in [('contract',c),('transcript',empty),('transcript_simulated',sim)]:
        save(ROOT/'examples/grouped_probe'/f'{name}.json',obj,indent=2)
        (ROOT/'examples/grouped_probe'/f'{name}.sha256').write_text(_digest(obj)+'\n')
    print('contracts',len(cases))

if __name__=='__main__':
    main()
