"""E-058 synthetic channel/contrast profiles and matched potential measurements."""
from pathlib import Path
import importlib.util,json,random
from athenas_zero.portuguese import _digest
from athenas_zero.provenance_integrity import MODES
from athenas_zero.dependency_audit import prepare as dependency_prepare

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e057_corpus',ROOT.parent/'dependency_audit_v1'/'build_corpus.py')
e057=importlib.util.module_from_spec(spec);spec.loader.exec_module(e057)
PHASES=('discovery','validation')


def design_for(c):
    dd=e057.design_for(c);dp={'schema':1,'kind':'dependency_audit_policy','design_sha256':_digest(dd),'mode':'discriminant_optimal'}
    selected=dependency_prepare(c,_digest(c),dd,_digest(dd),dp,_digest(dp))['selected_probe_ids']
    probes={p['id']:p for p in dd['probes']}
    primary=[p for p in selected if probes[p]['phase']=='discovery'];secondary=[p for p in selected if probes[p]['phase']=='validation']
    assert primary and secondary
    budget=2 if len(c['features'])==2 else 4
    def row(i,target,kind,expected,mechanism,role,cost):
        return {'id':i,'target':target,'kind':kind,'expected':expected,'mechanism':mechanism,'phase':probes[target]['phase'],
                'role':role,'cost':cost}
    ordinary=[row(f'repeat{i}',target,'replicate',None,'contrast_common','ordinary',1)
              for i,target in enumerate((primary+secondary)[:budget])]
    assert len(ordinary)==budget
    contrasts=ordinary+[row(f'challenge_p{i}',primary[i%len(primary)],'challenge',i%2,'contrast_common','discriminant',1) for i in range(3)]
    contrasts += [row('challenge_s',secondary[0],'challenge',1,'contrast_clear','discriminant',1),
                  row('replicate_p',primary[0],'replicate',None,'contrast_clear','discriminant',2),
                  row('replicate_s',secondary[0],'replicate',None,'contrast_clear','discriminant',2)]
    primary_all=sorted(p for p in probes if p in ('disc0','disc1','disc2'));secondary_all=['disc3']
    def channel(cid,primary_flip,secondary_flip,covert=False):
        marks=(primary_all if primary_flip else [])+(secondary_all if secondary_flip else [])
        affected=[]
        for a in contrasts:
            if a['role']=='ordinary' and a['target'] in marks:affected.append(a['id'])
            elif a['kind']=='challenge' and a['target'] in marks and not covert:affected.append(a['id'])
            elif a['id']=='replicate_p' and primary_flip and covert:affected.append(a['id'])
        return {'id':cid,'marker_flips':sorted(marks),'contrast_flips':sorted(affected)}
    channels=[channel('intact',False,False),channel('flip_primary',True,False),
              channel('flip_secondary',False,True),channel('flip_both',True,True),
              channel('covert_primary',True,False,True)]
    return {'schema':1,'kind':'provenance_integrity_design','contract_sha256':_digest(c),'dependency_design':dd,
            'channel_profiles':channels,'contrast_mechanisms':[
                {'id':'contrast_common','max_errors':dict.fromkeys(PHASES,int(len(c['features'])>2))},
                {'id':'contrast_clear','max_errors':dict.fromkeys(PHASES,0)}],
            'contrasts':contrasts,'contrast_budget':budget}


def policies(d):
    return {m:{'schema':1,'kind':'provenance_integrity_policy','design_sha256':_digest(d),'mode':m} for m in MODES}


def potential(c,d,truth,rng):
    dd=d['dependency_design'];rd=dd['reference_design'];bd=rd['base_design']
    biases={b['id']:b for b in bd['profiles']};refs={r['id']:set(r['control_flips']) for r in rd['reference_profiles']}
    ctrl={r['id']:r for r in bd['controls']};checks={a['id']:a for a in rd['checks'] if a['role']=='diverse'}
    tops={t['id']:t for t in dd['topologies']};channels={a['id']:a for a in d['channel_profiles']}
    contrasts={a['id']:a for a in d['contrasts']};caps={(phase,s['id']):s['max_errors'][phase]
        for s in bd['sources']+rd['mechanisms']+dd['probe_mechanisms']+d['contrast_mechanisms'] for phase in PHASES}
    events=[]
    for p in c['points']:
        if p['role']!='reserved':
            for s in bd['sources']:events.append((f"point:{s['id']}:{p['id']}",p['role'],s['id'],'point',p['id']))
    for t,r in ctrl.items():events.append((f"control:{r['source']}:{t}",r['phase'],r['source'],'control',t))
    for t,a in checks.items():events.append((f"verification:{a['mechanism']}:{t}",ctrl[a['target']]['phase'],a['mechanism'],'verification',t))
    for p in dd['probes']:events.append((f"provenance:{p['mechanism']}:{p['id']}",p['phase'],p['mechanism'],'provenance',p['id']))
    for a in contrasts.values():events.append((f"contrast:{a['mechanism']}:{a['id']}",a['phase'],a['mechanism'],'contrast',a['id']))
    events.sort();out={};labels={}
    def produce(name,did,cid,bid,rid,noise=False,stress=None):
        local=set()
        if noise:
            for lane,k in caps.items():
                eligible=[e[0] for e in events if e[1:3]==lane]
                local.update(rng.sample(eligible,min(k,len(eligible))))
        if stress=='point_overflow':
            pts=sorted(p['id'] for p in c['points'] if p['role']=='discovery')
            local.update('point:s0:'+p for p in pts[:caps['discovery','s0']+1])
        top=tops[did];channel=channels[cid];b=biases[bid];ref=refs[rid]
        contrast_top,contrast_channel=(tops['nominal'],channels['intact']) if stress=='masked_contrasts' else (
            (tops['hidden_shared'],channels['flip_primary']) if stress=='forged_contrasts' else (top,channel))
        values={}
        for key,_,_,kind,target in events:
            if kind=='point':y=truth[target]^int(target in b['point_flips'])
            elif kind=='control':y=ctrl[target]['expected']^int(target in ref)^int(target in b['control_flips'])
            elif kind=='verification':
                a=checks[target];ct=a['target']
                y=ctrl[ct]['expected']^int(ct in ref)^int(bid in a['bias_profiles'] or bid in top['verification_additions'].get(target,()))
            elif kind=='provenance':y=top['probe_predictions'][target]^int(target in channel['marker_flips'])
            else:
                a=contrasts[target]
                y=(contrast_top['probe_predictions'][a['target']] if a['kind']=='replicate' else a['expected'])^int(target in contrast_channel['contrast_flips'])
            values[key]=y^int(key in local)
        out[name]=values
        labels[name]={'topology_id':did,'channel_id':cid,'bias_id':bid,'reference_id':rid,'local_error_events':sorted(local),
                      'within_model':stress is None,'stress':stress}
    scenarios=[
        ('nominal','intact','no_bias','valid_reference'),('nominal','intact','no_bias','bad_a'),
        ('nominal','intact','bias_a','valid_reference'),('hidden_shared','intact','bias_a','valid_reference'),
        ('hidden_partial','intact','bias_b','valid_reference'),('hidden_alias','intact','bias_global','valid_reference'),
        ('hidden_unanchored','intact','no_bias','valid_reference'),
        ('hidden_shared','flip_primary','bias_a','valid_reference'),('nominal','flip_primary','no_bias','bad_a'),
        ('hidden_alias','flip_primary','bias_global','valid_reference'),
        ('hidden_partial','flip_secondary','bias_b','valid_reference'),('nominal','flip_secondary','no_bias','bad_a'),
        ('hidden_shared','flip_both','bias_a','bad_a'),
        ('hidden_shared','covert_primary','bias_a','valid_reference'),('nominal','covert_primary','no_bias','valid_reference')]
    for did,cid,bid,rid in scenarios:
        for noise in (False,True):produce('__'.join((did,cid,bid,rid,'bounded' if noise else 'clean')),did,cid,bid,rid,noise)
    produce('masked_contrasts','hidden_shared','flip_primary','bias_a','valid_reference',stress='masked_contrasts')
    produce('forged_contrasts','nominal','intact','no_bias','bad_a',stress='forged_contrasts')
    produce('point_overflow','nominal','intact','no_bias','valid_reference',stress='point_overflow')
    return out,labels


def main():
    for split,seed,n in [('calibration',8582027,4),('test',9582027,8)]:
        worlds,answers,_=e057.e056.e055.module.build(seed,n);cases=[];outcomes={};references={};rng=random.Random(seed+808)
        for w in worlds:
            cid=w['id'];c=w['contract'];truth=answers[cid];d=design_for(c)
            assert set(truth)=={p['id'] for p in c['points'] if p['role']!='reserved'}
            cases.append({'id':cid,'size':w['size'],'contract':c,'design':d,'policies':policies(d)})
            outcomes[cid],labels=potential(c,d,truth,rng);references[cid]={'observable_truth':truth,'scenarios':labels}
        for name,obj in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (ROOT/f'{name}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':main()
