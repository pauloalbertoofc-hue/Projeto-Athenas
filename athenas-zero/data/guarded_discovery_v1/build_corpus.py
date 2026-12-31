"""E-045: prospective patterns, separate simulator responses and references."""
from itertools import combinations, product
from pathlib import Path
import json, random
ROOT=Path(__file__).resolve().parent
FEATURES=('a','b','c','d')
VECTORS=tuple(product((0,1),repeat=4))
TERMS=[t for d in range(3) for t in combinations(range(4),d)]


def build(seed,count):
    rng=random.Random(seed)
    cases,outcomes,refs=[],{},{}
    for i in range(count):
        cid=f'w{i:02d}'
        vectors=list(VECTORS);rng.shuffle(vectors)
        pts=[f'p{j:02d}' for j in range(16)]
        roles=['discovery']*6+['validation']*6+['reserved']*4;rng.shuffle(roles)
        points=[{'id':p,'role':role,'values':dict(zip(FEATURES,v))} for p,role,v in zip(pts,roles,vectors)]
        bases=[{'id':f'b{j}','predictions':{p:rng.randrange(2) for p in pts}} for j in range(2)]
        contract={'schema':1,'kind':'finite_sparse_correction','features':list(FEATURES),'points':points,
                  'bases':bases,'max_degree':2,'max_terms':2}
        costs={role:{p:rng.randint(1,5) for p,r in zip(pts,roles) if r==role}
               for role in ('discovery','validation')}
        ext=[]
        for j in range(3):
            pat={p:rng.randrange(2) for p,r in zip(pts,roles) if r!='reserved'}
            for role in ('discovery','validation'):
                pat[rng.choice(sorted(costs[role]))]=None
            ext.append({'id':f'ext_{j}','predictions':pat})
        cases.append({'id':cid,'contract':contract,'costs':costs,'outside_patterns':ext})
        # Only now choose the truth.
        family=set()
        for base in bases:
            for k in range(3):
                for terms in combinations(TERMS,k):
                    family.add(tuple(base['predictions'][p]^(sum(all(v[f] for f in t) for t in terms)%2)
                                     for p,v in zip(pts,vectors)))
        tag=('representable','representable','declared','unmodeled')[i%4]
        target=None
        if tag=='representable':
            truth=dict(zip(pts,rng.choice(sorted(family))))
        elif tag=='declared':
            row=rng.choice(ext);target=row['id']
            while True:
                truth={p:row['predictions'].get(p) if row['predictions'].get(p) is not None else rng.randrange(2) for p in pts}
                if tuple(truth[p] for p in pts) not in family:break
        else:
            while True:
                truth={p:rng.randrange(2) for p in pts}
                if tuple(truth[p] for p in pts) not in family and all(
                    any(y is not None and truth[p]!=y for p,y in row['predictions'].items()) for row in ext):
                    break
        outcomes[cid]={p:truth[p] for p,r in zip(pts,roles) if r!='reserved'}
        refs[cid]={'class':tag,'declared_id':target,'truth':truth}
    return cases,outcomes,refs


if __name__=='__main__':
    for split,seed,n in [('calibration',8452026,16),('test',9452026,24)]:
        for label,obj in zip(('cases','outcomes','references'),build(seed,n)):
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
