"""E-039 deterministic known and explicitly outside synthetic response families."""
import json
import random
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SEEDS={'calibration':1618033,'test':3162277}
FAMILIES=('separating_sentinel','partial_overlap','wildcard','blocked_sentinel','missing_configuration','random_partial')


def matrix(family,i,rng):
    nc=4;na=2
    patterns=[(a,b,0,0) for a in (0,1) for b in (0,1)]
    e=1 if i or family=='partial_overlap' else 0
    specs=[(e,0,e,[([0,1],e),([2,3],e)],(0,0)),
           (e,0,e,[([0,1],e),([2,3],e)],(1,1))]
    # outside tuples (known hypothesis index or None, configuration index or None, observable pattern)
    outside=[(None,0,(None,None,1,1,0,0)),(None,1,(None,None,1,1,1,1))]
    blocked=[]
    if family=='partial_overlap':
        outside=[(None,0,(None,None,1,None,0,0)),(None,1,(None,None,None,1,1,1))]
    elif family=='wildcard':
        outside=[(None,None,(None,)*6)]
    elif family=='blocked_sentinel':
        blocked=[2]+([3] if i else [])
    elif family=='missing_configuration':
        outside=[(0,None,(None,None,None,None,0,1)),(None,None,(None,None,1,1,1,0))]
    elif family=='random_partial':
        nc=4+i;n=nc+na
        patterns=[tuple(x>>j&1 for j in range(nc)) for x in rng.sample(range(1<<nc),4+i)]
        specs=[]
        for k,word in enumerate((0,3)):
            p=list(range(nc));rng.shuffle(p)
            specs.append((1,1,1,[(p[:2],k),(p[2:],1)],tuple(word>>j&1 for j in range(na))))
        outside=[]
        for k in range(3):
            row=tuple(rng.choice((None,0,1)) for _ in range(n))
            outside.append((None,k%2,row) if k<2 else (0,None,row))
    n=nc+na
    costs=[1+rng.randrange(3) for _ in range(n)]
    order=list(range(n));rng.shuffle(order);rng.shuffle(patterns)
    probes=[{'id':f'p{k:02d}','cost':costs[j],'available':j not in blocked,'channel':'content' if j<nc else 'audit'}
            for k,j in enumerate(order)]
    ids={j:p['id'] for j,p in zip(order,probes)}
    hypotheses=[{'id':f'h{k:02d}','predictions':{ids[j]:row[j] for j in order if j<nc}} for k,row in enumerate(patterns)]
    configs=[]
    for k,(e,a,t,groups,word) in enumerate(specs):
        configs.append({'id':f'c{k:02d}','content_max_errors':e,'audit_max_errors':a,'total_max_errors':t,
            'groups':[{'id':f'g{g}','probes':sorted(ids[j] for j in subset),'max_errors':lim} for g,(subset,lim) in enumerate(groups)],
            'audit_predictions':{ids[j]:word[j-nc] for j in order if j>=nc}})
    external=[{'id':f'u{k:02d}','hypothesis':None if h is None else f'h{h:02d}',
               'configuration':None if c is None else f'c{c:02d}',
               'responses':{ids[j]:row[j] for j in order}} for k,(h,c,row) in enumerate(outside)]
    total=sum(p['cost'] for p in probes if p['available'])
    return probes,hypotheses,configs,external,[total//2,total]


def save(path,obj,indent=None):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=indent,separators=None if indent else (',',':'))+'\n')


def main():
    cases=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for family in FAMILIES:
            for i in range(2):
                p,h,cs,external,budgets=matrix(family,i,rng);base=f'{split}_{family}_{i}'
                for j,b in enumerate(budgets):
                    c={'schema':1,'kind':'finite_open_audit_probe','budget':b,'probes':p,'hypotheses':h,'configurations':cs,'outside_patterns':external}
                    cases.append({'id':f'{base}_{j}','base':base,'split':split,'family':family,'budget_level':j,'contract':c,'pin':_digest(c)})
    save(HERE/'contracts.json',{'schema':1,'experiment':'E-039','seeds':SEEDS,'cases':cases})
    ex=next(x for x in cases if x['id']=='test_separating_sentinel_0_1')
    c=ex['contract'];pin=ex['pin']
    sentinel=[p for p in c['outside_patterns'][0]['responses'] if c['outside_patterns'][0]['responses'][p]==1 and next(x for x in c['probes'] if x['id']==p)['channel']=='content']
    empty={'schema':1,'contract_sha256':pin,'observations':[]}
    sim={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':1} for p in sentinel]}
    for name,obj in [('contract',c),('transcript',empty),('transcript_simulated',sim)]:
        save(ROOT/'examples/open_probe'/f'{name}.json',obj,indent=2)
        (ROOT/'examples/open_probe'/f'{name}.sha256').write_text(_digest(obj)+'\n')
    print('contracts',len(cases))

if __name__=='__main__':
    main()
