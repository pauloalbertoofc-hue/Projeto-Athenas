"""E-046 finite-domain worlds, prospective envelopes and separated truth references."""
from itertools import combinations,product
from pathlib import Path
import json,random
ROOT=Path(__file__).resolve().parent


def build(seed,count_per_size):
    rng=random.Random(seed)
    cases,outcomes,refs=[],{},{}
    for n in (2,3,4):
        fs=tuple('abcd'[:n]);vectors=list(product((0,1),repeat=n));N=len(vectors)
        terms=[t for d in range(3) for t in combinations(range(n),d)]
        nd,nv,nr={2:(1,2,1),3:(3,3,2),4:(6,6,4)}[n]
        for i in range(count_per_size):
            cid=f'n{n}_w{i:02d}'
            rng.shuffle(vectors)
            pts=[f'p{j:02d}' for j in range(N)]
            roles=['discovery']*nd+['validation']*nv+['reserved']*nr;rng.shuffle(roles)
            points=[{'id':p,'role':role,'values':dict(zip(fs,v))} for p,role,v in zip(pts,roles,vectors)]
            bases=[{'id':f'b{j}','predictions':{p:rng.randrange(2) for p in pts}} for j in range(1 if n==2 else 2)]
            c={'schema':1,'kind':'finite_sparse_correction','features':list(fs),'points':points,'bases':bases,
               'max_degree':2,'max_terms':2}
            family=set()
            for base in bases:
                for k in range(3):
                    for ts in combinations(terms,k):
                        family.add(tuple(base['predictions'][p]^(sum(all(v[f] for f in t) for t in ts)%2)
                                         for p,v in zip(pts,vectors)))
            obs=[p for p,r in zip(pts,roles) if r!='reserved']
            costs={role:{p:1 if n==2 else rng.randint(1,5) for p,r in zip(pts,roles) if r==role}
                   for role in ('discovery','validation')}
            # Guard construction depends on the grammar/partition, never the selected truth.
            while True:
                ext=[]
                for j in range(1 if n==2 else 3):
                    pattern={p:rng.randrange(2) for p in obs}
                    if n>2:
                        for role in ('discovery','validation'):pattern[rng.choice(sorted(costs[role]))]=None
                    ext.append({'id':f'ext_{j}','predictions':pattern})
                def matches(table,row):
                    return all(y is None or table[p]==y for p,y in row['predictions'].items())
                # Small strata may have a nearly full grammar. Confirm both outside
                # structural categories exist before selecting any truth.
                if n==2:
                    outside=[dict(zip(pts,v)) for v in product((0,1),repeat=N) if v not in family]
                    if not any(matches(t,ext[0]) for t in outside) or not any(not matches(t,ext[0]) for t in outside):
                        continue
                break
            d={'schema':1,'kind':'guarded_discovery_design',
               'discovery':{'strategy':'minimax','budget':nd if n==2 else 8,'max_errors':0 if n==2 else 1,'costs':costs['discovery']},
               'validation':{'strategy':'minimax','budget':nv if n==2 else 8,'max_errors':0 if n==2 else 1,'costs':costs['validation']},
               'outside_patterns':ext}
            cases.append({'id':cid,'size':n,'contract':c,'design_fields':d})
            tag=('representable','representable','declared','unmodeled')[i%4]
            if tag=='representable':truth=dict(zip(pts,rng.choice(sorted(family))))
            elif tag=='declared':
                while True:
                    row=rng.choice(ext)
                    truth={p:row['predictions'].get(p) if row['predictions'].get(p) is not None else rng.randrange(2) for p in pts}
                    if tuple(truth[p] for p in pts) not in family:break
            else:
                while True:
                    truth={p:rng.randrange(2) for p in pts}
                    if tuple(truth[p] for p in pts) not in family and not any(matches(truth,row) for row in ext):break
            outcomes[cid]={p:truth[p] for p in obs}
            refs[cid]={'class':tag,'truth':truth}
    return cases,outcomes,refs


if __name__=='__main__':
    for split,seed,n in [('calibration',8462026,8),('test',9462026,12)]:
        for label,obj in zip(('cases','outcomes','references'),build(seed,n)):
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
