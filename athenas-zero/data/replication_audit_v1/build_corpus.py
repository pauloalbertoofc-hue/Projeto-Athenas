"""E-054 prospective schedules; separated simulated observations and references."""
from pathlib import Path
import importlib.util,json,random
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
SCENARIOS=('clean','within_caps','primary_discovery_overflow','secondary_validation_overflow',
           'control_overflow','mixed_overflow','common_mode_point_bias','invalid_control_reference')


def make_design(c):
    n=len(c['features'])
    caps=({'discovery':0,'validation':0},)*3 if n==2 else (
        {'discovery':1,'validation':1},{'discovery':1,'validation':0},{'discovery':0,'validation':1})
    sources=[{'id':f's{i}','max_errors':dict(p)} for i,p in enumerate(caps)]
    controls=[{'id':f'ctrl_{phase[0]}{y}','phase':phase,'expected':y} for phase in ('discovery','validation') for y in (0,1)]
    schedule=[]
    for phase in ('discovery','validation'):
        targets=[('point',p['id']) for p in sorted(c['points'],key=lambda x:x['id']) if p['role']==phase]
        targets += [('control',p['id']) for p in controls if p['phase']==phase]
        for kind,target in targets:
            for i,s in enumerate(sources):
                schedule.append({'id':f'm{len(schedule):03d}','source':s['id'],'phase':phase,'kind':kind,'target':target,'cost':1 if i==0 else 2})
    return {'schema':1,'kind':'replicated_evidence_audit_design','contract_sha256':_digest(c),'primary_source':'s0',
            'sources':sources,'controls':controls,'schedule':schedule,'budget':sum(x['cost'] for x in schedule)}


def materialize(d,truth,rng):
    caps={x['id']:x['max_errors'] for x in d['sources']};controls={p['id']:p['expected'] for p in d['controls']}
    def events(source,phase,kind=None):return [x for x in d['schedule'] if x['source']==source and x['phase']==phase and (kind is None or x['kind']==kind)]
    def first(source,phase,kind,n):return {x['id'] for x in events(source,phase,kind)[:n]}
    within=set()
    for s in caps:
        for phase in ('discovery','validation'):
            within.update(x['id'] for x in rng.sample(events(s,phase),caps[s][phase]))
    n=caps['s0']['discovery']+1
    common_targets={x['target'] for x in events('s0','discovery','point')[:n]}
    common={x['id'] for x in d['schedule'] if x['kind']=='point' and x['target'] in common_targets}
    flips={
        'clean':set(),'within_caps':within,
        'primary_discovery_overflow':first('s0','discovery','point',n),
        'secondary_validation_overflow':first('s1','validation','point',caps['s1']['validation']+1),
        'control_overflow':first('s0','discovery','control',n),
        'mixed_overflow':first('s0','discovery','point',max(1,n-1))|first('s0','discovery','control',1),
        'common_mode_point_bias':common,'invalid_control_reference':set()}
    outputs={};ref={}
    for scenario in SCENARIOS:
        actual={p:y^int(scenario=='invalid_control_reference' and p.startswith('ctrl_d')) for p,y in controls.items()}
        outputs[scenario]={x['id']:(truth[x['target']] if x['kind']=='point' else actual[x['target']])^int(x['id'] in flips[scenario])
                           for x in d['schedule']}
        ref[scenario]=actual
    return outputs,ref


if __name__=='__main__':
    for split,seed,n in [('calibration',8542027,4),('test',9542027,8)]:
        worlds,answers,_=module.build(seed,n)
        cases=[];outcomes={};refs={};rng=random.Random(seed+12345)
        for row in worlds:
            c=row['contract'];d=make_design(c);cid=row['id'];truth=answers[cid]
            assert set(truth)=={p['id'] for p in c['points'] if p['role']!='reserved'}
            case={'id':cid,'size':row['size'],'contract':c,'design':d};cases.append(case)
            outcomes[cid],control_truth=materialize(d,truth,rng)
            refs[cid]={'observable_truth':truth,'actual_control_truth':control_truth}
        for label,obj in [('cases',cases),('outcomes',outcomes),('references',refs)]:
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
