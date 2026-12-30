"""E-038 deterministic synthetic content and audit observations."""
import json
import random
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SEEDS={'calibration':1414213,'test':2449489}
FAMILIES=('informative','noisy_redundant','uninformative','blocked','coupled_overlap','random')


def matrix(family,i,rng):
    nc=4;na=3
    patterns=[(a,b,a,b) for a in (0,1) for b in (0,1)]
    left=([0,1],0);right=([2,3],2)
    other=([0,1],2),([2,3],0)
    specs=[(2,0,2,[left,right],(0,0,0)),(2,0,2,list(other),(1,1,1))]
    blocked=[]
    if family=='noisy_redundant':
        specs=[(2,1,3,[left,right],(0,0,0)),(2,1,3,list(other),(1,1,1))]
    elif family=='uninformative':
        specs=[(2,0,2,[left,right],(0,0,0)),(2,0,2,list(other),(0,0,0))]
    elif family=='blocked':
        specs=[(2,1,3,[left,right],(0,0,0)),(2,1,3,list(other),(1,1,1))]
        blocked=[nc,nc+1]+([nc+2] if i else [])
    elif family=='coupled_overlap':
        specs=[(2,1,2-i,[([0,1],1),([2,3],1),([0,2],0)],(0,0,0)),
               (2,1,2-i,[([0,1],1),([2,3],1),([1,3],0)],(1,1,1))]
    elif family=='random':
        nc=4+i
        patterns=[tuple(x>>j&1 for j in range(nc)) for x in rng.sample(range(1<<nc),5+i)]
        specs=[]
        for k,word in enumerate(rng.sample(range(8),3)):
            p=list(range(nc));rng.shuffle(p)
            specs.append((2,1,2,[(p[:2],k%2),(p[2:],1),([p[0],p[-1]],k%2)],tuple(word>>j&1 for j in range(na))))
    n=nc+na
    costs=[1+rng.randrange(4) for _ in range(n)]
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
    total=sum(p['cost'] for p in probes if p['available'])
    return probes,hypotheses,configs,[total//2,total]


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
                    c={'schema':1,'kind':'finite_audit_binary_probe','budget':b,'probes':p,'hypotheses':h,'configurations':cs}
                    cases.append({'id':f'{base}_{j}','base':base,'split':split,'family':family,'budget_level':j,'contract':c,'pin':_digest(c)})
    save(HERE/'contracts.json',{'schema':1,'experiment':'E-038','seeds':SEEDS,'cases':cases})
    ex=next(x for x in cases if x['id']=='test_informative_0_1')
    c=ex['contract'];pin=ex['pin']
    p=next(p['id'] for p in c['probes'] if p['channel']=='audit')
    y=c['configurations'][0]['audit_predictions'][p]
    empty={'schema':1,'contract_sha256':pin,'observations':[]}
    sim={'schema':1,'contract_sha256':pin,'observations':[{'probe':p,'observed':y}]}
    for name,obj in [('contract',c),('transcript',empty),('transcript_simulated',sim)]:
        save(ROOT/'examples/audit_probe'/f'{name}.json',obj,indent=2)
        (ROOT/'examples/audit_probe'/f'{name}.sha256').write_text(_digest(obj)+'\n')
    print('contracts',len(cases))

if __name__=='__main__':main()
