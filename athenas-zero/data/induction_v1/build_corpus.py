"""E-040 synthetic Boolean phenomena and disjoint observation partitions."""
import json
import random
from itertools import product,combinations
from pathlib import Path
from athenas_zero.portuguese import _digest

HERE=Path(__file__).resolve().parent
SEEDS={'calibration':2645751,'test':3316624}
FAMILIES=('known_base','linear','interaction','two_terms','lookup_patch','outside_grammar')
FEATURES=('f0','f1','f2','f3')
POINTS=list(product((0,1),repeat=4))


def xor_term(values,term):
    return int(all(values[j] for j in term))


def correction(table,terms):
    return tuple(y^(sum(xor_term(x,t) for t in terms)%2) for x,y in zip(POINTS,table))


def matrix(family,rng):
    # Random affine baselines, distinct by coefficient vectors.
    coefficients=rng.sample(range(32),2)
    bases=[]
    for v in coefficients:
        bases.append(tuple((v&1)^ (sum((v>>(j+1)&1)*x[j] for j in range(4))%2) for x in POINTS))
    base=rng.choice(bases)
    roles=list(range(16));rng.shuffle(roles)
    discovery=set(roles[:4]);validation=set(roles[4:7])
    if family=='known_base':
        truth=base
    elif family=='linear':
        choices=[correction(base,[(j,)]) for j in range(4)]
        truth=rng.choice([t for t in choices if t not in bases])
    elif family=='interaction':
        truth=correction(base,[rng.choice(list(combinations(range(4),2)))])
    elif family=='two_terms':
        q=rng.choice(list(combinations(range(4),2)))
        l=rng.choice([()] + [(j,) for j in range(4)])
        truth=correction(base,[q,l])
    else:
        # A delta at an odd number of points has odd parity, hence nonzero
        # degree-4 coefficient. No degree <=2 correction of an affine table.
        flips={rng.choice(sorted(discovery))} if family=='lookup_patch' else set(rng.sample(range(16),3))
        truth=tuple(y^int(j in flips) for j,y in enumerate(base))
    order=list(range(16));rng.shuffle(order)
    ids={j:f'p{k:02d}' for k,j in enumerate(order)}
    points=[{'id':ids[j],'values':dict(zip(FEATURES,POINTS[j])),
             'role':'discovery' if j in discovery else 'validation' if j in validation else 'reserved'} for j in order]
    ct={'schema':1,'kind':'finite_sparse_correction','features':list(FEATURES),'max_degree':2,'max_terms':2,
        'points':points,'bases':[{'id':f'b{k:02d}','predictions':{ids[j]:row[j] for j in order}} for k,row in enumerate(bases)]}
    pin=_digest(ct)
    obs=lambda indices:[{'point':ids[j],'observed':truth[j]} for j in order if j in indices]
    d={'schema':1,'contract_sha256':pin,'observations':obs(discovery)}
    return ct,pin,d,obs(validation),{ids[j]:truth[j] for j in order}


def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')


def main():
    cases=[];references=[]
    for split,seed in SEEDS.items():
        rng=random.Random(seed)
        for family in FAMILIES:
            for i in range(16):
                c,cp,d,v,truth=matrix(family,rng);cid=f'{split}_{family}_{i:02d}'
                cases.append({'id':cid,'split':split,'family':family,'contract':c,'contract_sha256':cp,
                    'discovery':d,'discovery_sha256':_digest(d),'validation_observations':v})
                references.append({'id':cid,'truth':truth,'representable':family not in ('lookup_patch','outside_grammar')})
    save(HERE/'cases.json',{'schema':1,'experiment':'E-040','seeds':SEEDS,'cases':cases})
    save(HERE/'references.json',{'schema':1,'experiment':'E-040','references':references})
    print('cases',len(cases))

if __name__=='__main__':
    main()
