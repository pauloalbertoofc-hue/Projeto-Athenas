"""E-050 fresh native templates and independently constructed structural probes."""
from itertools import product
from pathlib import Path
import importlib.util,json,random
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
PROBES=('noiseless_reassign','budget_short','both_noisy','guard_shadow','one_noisy',
        'reserve_short','phase_capacity','full_family')


def policy(c,d,rng,unit=False):
    costs={**d['discovery']['costs'],**d['validation']['costs']}
    for p in c['points']:
        if p['role']=='reserved':costs[p['id']]=1 if unit or len(c['features'])==2 else rng.randint(1,5)
    return {'schema':1,'kind':'observability_requirements_policy',
            'source_contract_sha256':_digest(c),'source_design_sha256':_digest(d),
            'minimum_reserved_points':sum(p['role']=='reserved' for p in c['points']),'point_costs':costs}


def probe(kind,i,rng):
    n=3 if kind=='one_noisy' else 4 if kind=='phase_capacity' else 2
    fs=list('abcd'[:n]);N=2**n;vectors=list(product((0,1),repeat=n));rng.shuffle(vectors)
    ids=[f'p{j:02d}' for j in range(N)]
    roles=ids.copy();rng.shuffle(roles)
    nd={2:1,3:4,4:7}[n];d_ids=roles[:nd];v_ids=roles[nd:-1];r_ids=roles[-1:]
    obs=sorted(d_ids+v_ids)
    free=() if kind=='reserve_short' else tuple(obs[:2] if n>2 else obs[:1])
    essential=sorted(set(ids)-set(free))
    table={p:rng.randrange(2) for p in ids}
    bases=[]
    if kind=='full_family':
        table=dict.fromkeys(ids,0);z=ids[vectors.index((0,)*n)]
        bases=[{'id':'b0','predictions':table},{'id':'b1','predictions':{p:int(p==z) for p in ids}}]
    else:
        for j,flips in enumerate(product((0,1),repeat=len(free))):
            b=dict(table)
            for p,x in zip(free,flips):b[p]^=x
            bases.append({'id':f'b{j}','predictions':b})
    c={'schema':1,'kind':'finite_sparse_correction','features':fs,'max_degree':2,
       'max_terms':2 if kind=='full_family' else 0,
       'points':[{'id':p,'values':dict(zip(fs,vec)),
                  'role':'discovery' if p in d_ids else 'validation' if p in v_ids else 'reserved'} for p,vec in zip(ids,vectors)],
       'bases':bases}
    dc,vc=(1,1) if kind in ('both_noisy','full_family') else (0,1) if kind in ('one_noisy','phase_capacity') else (0,0)
    db,vb=(1,1) if kind in ('budget_short','full_family') else (6,1) if kind=='one_noisy' else (16,16) if kind=='phase_capacity' else (2,2)
    pattern=dict.fromkeys(obs)
    if kind not in ('guard_shadow','full_family'):
        point=next(p for p in essential if p in obs);pattern[point]=table[point]^1
    d={'schema':1,'kind':'guarded_discovery_design','contract_sha256':_digest(c),
       'discovery':{'strategy':'minimax','budget':db,'max_errors':dc,'costs':dict.fromkeys(d_ids,1)},
       'validation':{'strategy':'minimax','budget':vb,'max_errors':vc,'costs':dict.fromkeys(v_ids,1)},
       'outside_patterns':[{'id':'ext_0','predictions':pattern}]}
    return {'id':f'probe_{kind}_{i:02d}','group':'probe','probe_kind':kind,'size':n,
            'contract':c,'design':d,'policy':policy(c,d,rng,True)}


if __name__=='__main__':
    for split,seed,count,variants in [('calibration',8502026,4,1),('test',9502026,8,2)]:
        native,_,_=module.build(seed,count);rng=random.Random(seed+100_000)
        cases=[]
        for case in native:
            c=case['contract'];d={**case['design_fields'],'contract_sha256':_digest(c)}
            cases.append({'id':case['id'],'group':'native','size':case['size'],'contract':c,'design':d,'policy':policy(c,d,rng)})
        for kind in PROBES:
            for i in range(variants):cases.append(probe(kind,i,rng))
        (ROOT/f'cases_{split}.json').write_text(json.dumps(cases,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
