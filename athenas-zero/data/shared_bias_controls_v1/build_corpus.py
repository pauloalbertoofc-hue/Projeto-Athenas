"""E-055 new worlds with prospective exposure signatures and matched potential outcomes."""
from pathlib import Path
import importlib.util,json,random
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def make_design(c):
    n=len(c['features'])
    caps=({'discovery':0,'validation':0},)*3 if n==2 else (
        {'discovery':1,'validation':1},{'discovery':1,'validation':0},{'discovery':0,'validation':1})
    sources=[{'id':f's{i}','max_errors':dict(p),'point_cost':1 if i==0 else 2} for i,p in enumerate(caps)]
    spec=[('s0','discovery',0,1,'ordinary'),('s0','discovery',1,1,'ordinary'),
          ('s0','validation',0,1,'ordinary'),('s0','validation',1,1,'ordinary'),
          ('s0','discovery',0,1,'discriminant'),('s0','discovery',1,1,'discriminant'),('s0','discovery',0,1,'discriminant'),
          ('s2','discovery',1,3,'discriminant'),('s1','validation',0,2,'discriminant'),('s1','validation',1,1,'discriminant'),
          ('s2','validation',0,2,'discriminant'),('s2','validation',1,1,'discriminant')]
    controls=[{'id':f'ctl{i:02d}','source':s,'phase':phase,'expected':y,'cost':cost,'role':role}
              for i,(s,phase,y,cost,role) in enumerate(spec)]
    d=sorted(p['id'] for p in c['points'] if p['role']=='discovery');v=sorted(p['id'] for p in c['points'] if p['role']=='validation')
    def row(name,points,indices):return {'id':name,'point_flips':sorted(points),'control_flips':sorted(f'ctl{i:02d}' for i in indices)}
    a=(4,5,6,7)
    profiles=[row('no_bias',[],[]),row('bias_a',d[:caps[0]['discovery']+1],a),row('bias_alias',[v[0]],a),
              row('bias_b',[v[-1]],(8,9)),row('bias_global',d+v,range(len(controls))),
              row('bias_weak',[d[-1]],(10,)),row('bias_unanchored',[v[0]],())]
    return {'schema':1,'kind':'shared_bias_control_design','contract_sha256':_digest(c),'sources':sources,
            'controls':controls,'profiles':profiles,'control_budget':6}


def potential(c,d,truth,rng):
    caps={(p,s['id']):s['max_errors'][p] for s in d['sources'] for p in ('discovery','validation')}
    points={p['id']:p['role'] for p in c['points'] if p['role']!='reserved'}
    ctr={r['id']:r for r in d['controls']}
    events=[]
    for p,phase in points.items():
        for s in d['sources']:events.append((f"p:{s['id']}:{p}",phase,s['id'],'point',p))
    for p,r in ctr.items():events.append((f'c:{p}',r['phase'],r['source'],'control',p))
    events.sort();out={};refs={}
    def produce(name,profile,noisy,stress=None):
        flips=set()
        if noisy:
            for lane,cap in caps.items():
                lane_events=[e[0] for e in events if e[1:3]==lane]
                flips.update(rng.sample(lane_events,cap))
        point_bias=set(profile['point_flips']);control_bias=set(profile['control_flips'])
        actual_control={p:r['expected'] for p,r in ctr.items()}
        if stress=='outside_model':
            dpts=sorted(p for p,phase in points.items() if phase=='discovery')
            flips.update(f'p:s0:{p}' for p in dpts[:caps['discovery','s0']+1])
        elif stress=='invalid_reference':
            # Actual controls differ from declared references with the same pattern
            # as bias_a; no instrument bias or point error is introduced.
            pattern=next(x for x in d['profiles'] if x['id']=='bias_a')['control_flips']
            for p in pattern:actual_control[p]^=1
        out[name]={key:((truth[p]^int(p in point_bias)) if kind=='point' else
                        (actual_control[p]^int(p in control_bias)))^int(key in flips)
                   for key,phase,s,kind,p in events}
        refs[name]={'actual_profile':profile['id'] if stress!='outside_model' else None,
                    'actual_control_truth':actual_control,'within_assumed_model':stress is None}
    for p in d['profiles']:
        produce(p['id']+'_clean',p,False);produce(p['id']+'_bounded',p,True)
    null=next(p for p in d['profiles'] if p['id']=='no_bias')
    produce('outside_model',null,False,'outside_model')
    produce('invalid_reference',null,False,'invalid_reference')
    return out,refs


if __name__=='__main__':
    for split,seed,n in [('calibration',8552027,4),('test',9552027,8)]:
        worlds,answers,_=module.build(seed,n);cases=[];outcomes={};refs={};rng=random.Random(seed+12345)
        for row in worlds:
            c=row['contract'];d=make_design(c);cid=row['id'];truth=answers[cid]
            assert set(truth)=={p['id'] for p in c['points'] if p['role']!='reserved'}
            policies={m:{'schema':1,'kind':'shared_bias_control_policy','design_sha256':_digest(d),'mode':m}
                      for m in ('ordinary_fixed','discriminant_optimal')}
            cases.append({'id':cid,'size':row['size'],'contract':c,'design':d,'policies':policies})
            outcomes[cid],scenario_refs=potential(c,d,truth,rng)
            refs[cid]={'observable_truth':truth,'scenarios':scenario_refs}
        for label,obj in [('cases',cases),('outcomes',outcomes),('references',refs)]:
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
