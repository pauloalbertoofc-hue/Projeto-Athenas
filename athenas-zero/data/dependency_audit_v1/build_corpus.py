"""Prospective topology designs, matched outcomes, and separated simulation labels."""
from pathlib import Path
import random,json,importlib.util
from athenas_zero.portuguese import _digest
from athenas_zero.dependency_audit import MODES

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e056_corpus',ROOT.parent/'reference_audit_v1'/'build_corpus.py')
e056=importlib.util.module_from_spec(spec);spec.loader.exec_module(e056)
PHASES=('discovery','validation')


def design_for(c):
    rd=e056.design_for(c); n=len(c['features']); count=2 if n==2 else 4
    shared={a['target']:a['bias_profiles'] for a in rd['checks'] if a['role']=='shared'}
    diverse={a['target']:a['id'] for a in rd['checks'] if a['role']=='diverse'}
    hidden={diverse[t]:bs for t,bs in shared.items() if bs}
    alias={diverse[t]:[b for b in bs if b!='bias_global'] for t,bs in shared.items() if any(b!='bias_global' for b in bs)}
    partial={diverse[t]:['bias_b'] for t,bs in shared.items() if 'bias_b' in bs}
    unanchored={diverse[min(diverse)]:['bias_unanchored']}
    probes=[{'id':f'ord{i}','mechanism':'prov0','phase':'discovery','role':'ordinary','cost':1} for i in range(count)]
    probes += [{'id':f'disc{i}','mechanism':'prov0','phase':'discovery','role':'discriminant','cost':1} for i in range(3)]
    probes += [{'id':'disc3','mechanism':'prov1','phase':'validation','role':'discriminant','cost':1},
               {'id':'disc4','mechanism':'prov1','phase':'validation','role':'discriminant','cost':3}]
    def topology(name,adds,signature):
        return {'id':name,'verification_additions':adds,
                'probe_predictions':{p['id']:int(p['id'] in signature) for p in probes}}
    tops=[topology('nominal',{},[]),topology('hidden_shared',hidden,['disc0','disc1','disc2']),
          topology('hidden_alias',alias,['disc0','disc1','disc2']),
          topology('hidden_partial',partial,['disc3']),topology('hidden_unanchored',unanchored,[])]
    return {'schema':1,'kind':'dependency_audit_design','contract_sha256':_digest(c),'reference_design':rd,
            'topologies':tops,'probe_mechanisms':[{'id':'prov0','max_errors':dict.fromkeys(PHASES,int(n>2))},
                                                {'id':'prov1','max_errors':dict.fromkeys(PHASES,0)}],
            'probes':probes,'probe_budget':count}


def policies(d):
    return {m:{'schema':1,'kind':'dependency_audit_policy','design_sha256':_digest(d),'mode':m} for m in MODES}


def potential(c,d,truth,rng):
    rd=d['reference_design'];bd=rd['base_design']
    profiles={x['id']:x for x in bd['profiles']};refs={x['id']:set(x['control_flips']) for x in rd['reference_profiles']}
    ctrl={x['id']:x for x in bd['controls']};checks={a['id']:a for a in rd['checks'] if a['role']=='diverse'}
    topologies={t['id']:t for t in d['topologies']}
    caps={(p,s['id']):s['max_errors'][p] for s in bd['sources']+rd['mechanisms']+d['probe_mechanisms'] for p in PHASES}
    events=[]
    for p in c['points']:
        if p['role']!='reserved':
            for s in bd['sources']:events.append((f"point:{s['id']}:{p['id']}",p['role'],s['id'],'point',p['id']))
    for t,r in ctrl.items():events.append((f"control:{r['source']}:{t}",r['phase'],r['source'],'control',t))
    for t,a in checks.items():events.append((f"verification:{a['mechanism']}:{t}",ctrl[a['target']]['phase'],a['mechanism'],'verification',t))
    for p in d['probes']:events.append((f"provenance:{p['mechanism']}:{p['id']}",p['phase'],p['mechanism'],'provenance',p['id']))
    events.sort();out={};labels={}
    def produce(name,top,b,ref,noise=False,stress=None):
        local=set()
        if noise:
            for lane,cap in caps.items():
                eligible=[e[0] for e in events if e[1:3]==lane]
                local.update(rng.sample(eligible,min(cap,len(eligible))))
        if stress=='point_overflow':
            pts=sorted(p['id'] for p in c['points'] if p['role']=='discovery')
            local.update('point:s0:'+p for p in pts[:caps['discovery','s0']+1])
        t=topologies[top];p=profiles[b];corrupt=refs[ref];flip=set(p['control_flips']);point_flip=set(p['point_flips'])
        marker_top=topologies['nominal' if stress=='masked_hidden_dependency' else
                             'hidden_shared' if stress=='false_dependency_marker' else top]
        values={}
        for key,_,_,kind,target in events:
            if kind=='point':y=truth[target]^int(target in point_flip)
            elif kind=='control':y=ctrl[target]['expected']^int(target in corrupt)^int(target in flip)
            elif kind=='verification':
                a=checks[target];ct=a['target'];exposed=b in a['bias_profiles'] or b in t['verification_additions'].get(target,())
                y=ctrl[ct]['expected']^int(ct in corrupt)^int(exposed)
            else:y=marker_top['probe_predictions'][target]
            values[key]=y^int(key in local)
        out[name]=values
        labels[name]={'topology_id':top,'bias_id':b,'reference_id':ref,'local_error_events':sorted(local),
                      'within_model':stress is None,'stress':stress}
    scenarios=[('nominal','no_bias','valid_reference'),('nominal','bias_a','valid_reference'),
               ('nominal','no_bias','bad_a'),('nominal','bias_a','bad_a'),
               ('hidden_shared','bias_a','valid_reference'),('hidden_shared','bias_global','valid_reference'),
               ('hidden_shared','no_bias','valid_reference'),('hidden_shared','bias_a','bad_a'),
               ('hidden_alias','bias_a','valid_reference'),('hidden_alias','bias_global','valid_reference'),
               ('hidden_partial','bias_b','valid_reference'),('hidden_partial','no_bias','bad_b'),
               ('hidden_unanchored','bias_unanchored','valid_reference'),('hidden_unanchored','no_bias','valid_reference')]
    for top,b,ref in scenarios:
        for noise in (False,True):produce('__'.join((top,b,ref,'bounded' if noise else 'clean')),top,b,ref,noise)
    produce('masked_hidden_dependency','hidden_shared','bias_a','valid_reference',stress='masked_hidden_dependency')
    produce('false_dependency_marker','nominal','no_bias','bad_a',stress='false_dependency_marker')
    produce('point_overflow','nominal','no_bias','valid_reference',stress='point_overflow')
    return out,labels


def main():
    for split,seed,n in [('calibration',8572027,4),('test',9572027,8)]:
        worlds,answers,_=e056.e055.module.build(seed,n)
        cases=[];outcomes={};references={};rng=random.Random(seed+807)
        for w in worlds:
            cid=w['id'];c=w['contract'];truth=answers[cid];d=design_for(c)
            assert set(truth)=={p['id'] for p in c['points'] if p['role']!='reserved'}
            cases.append({'id':cid,'size':w['size'],'contract':c,'design':d,'policies':policies(d)})
            outcomes[cid],labels=potential(c,d,truth,rng)
            references[cid]={'observable_truth':truth,'scenarios':labels}
        for name,obj in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (ROOT/f'{name}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':main()
