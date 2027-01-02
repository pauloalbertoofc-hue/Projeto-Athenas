"""E-060 new synthetic worlds, matched potential observations and fault injection."""
from pathlib import Path
import importlib.util,json,random
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_certification import prepare as prior_prepare
from athenas_zero.provenance_integrity import prepare as integrity_prepare
from athenas_zero.adversarial_design import MODES

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e059_corpus',ROOT.parent/'adversarial_certification_v1'/'build_corpus.py')
e059=importlib.util.module_from_spec(spec);spec.loader.exec_module(e059)


def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))


def extension_for(c,d,p,env):
    plan=run(prior_prepare,c,d,p,env)
    pri=next(e['target'] for e in plan['binding']['schedule'] if e['kind']=='provenance' and e['phase']=='discovery')
    sec=next(e['target'] for e in plan['binding']['schedule'] if e['kind']=='provenance' and e['phase']=='validation')
    profiles=d['channel_profiles']
    exposure=lambda target:sorted(ch['id'] for ch in profiles if target in ch['marker_flips'])
    def row(i,target,kind,expected,flips,groups,role):
        return {'id':i,'target':target,'kind':kind,'expected':expected,'channel_flips':flips,'group_ids':groups,'role':role,'cost':1}
    ordinary=[row(f'ordinary{i}',target,'replicate',None,exposure(target),['marker_d' if target==pri else 'marker_v'],'ordinary')
              for i,target in enumerate([pri,pri,sec,sec])]
    diverse=[]
    for i in range(4):
        # Alternate paths explicitly posit separate premise groups; not a measured
        # independence claim. Replicates isolate D; primary challenges isolate C.
        diverse += [row(f'alt_d{i}',pri,'replicate',None,[],[f'alt{i}'],'diverse'),
                    row(f'alt_c{i}',pri,'challenge',i%2,sorted(ch['id'] for ch in profiles if ch['id'] in ('flip_primary','flip_both')),
                        [f'alt{i}'],'diverse')]
    return {'schema':1,'kind':'adversarial_design_extension','adversarial_binding_sha256':plan['binding_sha256'],
            'groups':[{'id':f'alt{i}','cost':1} for i in range(4)],'candidates':ordinary+diverse,'acquisition_budget':4}


def strategies(ext):
    return {m:{'schema':1,'kind':'adversarial_design_strategy','extension_sha256':_digest(ext),'mode':m} for m in MODES}


def build(seed,per_size):
    cases,old_out,old_refs=e059.build(seed,per_size);new_cases=[];outcomes={};refs={};rng=random.Random(seed+60)
    for case in cases:
        cid=case['id'];c,d,p,env=(case[k] for k in ('contract','design','policy','envelope'))
        ext=extension_for(c,d,p,env);new_cases.append({**case,'extension':ext,'strategies':strategies(ext)})
        top={z['id']:z for z in d['dependency_design']['topologies']};rows={};labels={}
        # Include all E-059 regimes, plus distinct injections in extra groups.
        def produce(name,original,extra_faults=(),stress=False):
            lab=old_refs[cid]['scenarios'][original];actual=lab['actual'];tid,ch=actual[:2]
            failures=set(lab['failed_group_ids'])|set(extra_faults)
            # Need actual group corruptions in additional paths for ordinary
            # repetitions when their old marker group is compromised.
            values=dict(old_out[cid][original]);changed=[]
            for a in ext['candidates']:
                y=top[tid]['probe_predictions'][a['target']] if a['kind']=='replicate' else a['expected']
                y^=int(ch in a['channel_flips'])
                if failures.intersection(a['group_ids']):
                    y^=1;changed.append(a['id'])
                # Common-mode unmodeled corruption on all alternate paths.
                if stress and a['role']=='diverse':y^=1
                values['additional:e060_additional:'+a['id']]=int(y)
            extra_cost=sum(next(g['cost'] for g in ext['groups'] if g['id']==gid) for gid in extra_faults)
            cost=lab['injected_failure_cost']+extra_cost
            rows[name]=values;labels[name]={**lab,'failed_group_ids':sorted(failures),'injected_failure_cost':cost,
                  'within_budget':not stress and not lab['outside_base_assumptions'] and cost<=env['max_budget'],
                  'outside_base_assumptions':stress or lab['outside_base_assumptions'],'additional_flipped_targets':sorted(changed)}
        for name in sorted(old_out[cid]):produce(name,name)
        selected=['alt'+str(i) for i in rng.sample(range(4),2)]
        produce('new_paths_double',e059.BASE[3],tuple(selected))
        produce('old_and_new', 'forged_contrasts',('alt0',)) # injection cost 3; stress
        produce('one_new_path',e059.BASE[0],('alt1',))
        produce('unmodeled_common_mode',e059.BASE[0],stress=True)
        outcomes[cid]=rows;refs[cid]={'observable_truth':old_refs[cid]['observable_truth'],'scenarios':labels}
    return new_cases,outcomes,refs


def main():
    for split,seed,n in (('calibration',10602027,2),('test',20602027,4)):
        for name,obj in zip(('cases','outcomes','references'),build(seed,n)):
            (ROOT/f'{name}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':main()
