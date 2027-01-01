"""E-053 new worlds; policies and catalog independent of outcomes."""
from pathlib import Path
import importlib.util,json
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e052_corpus',ROOT.parent/'property_validation_planning_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def policies(c,d):
    vp,pp,ap,focus=module.policies(c,d)
    cp={'schema':1,'kind':'property_cost_policy','joint_design_sha256':_digest(d),
        'planner_policy_sha256':_digest(ap),'mode':'preserve_maximum_floor','target_count':None}
    return vp,pp,ap,cp,focus


if __name__=='__main__':
    for split,seed,n in [('calibration',8532027,4),('test',9532027,8)]:
        cases,outcomes,references=module.module.build(seed,n)
        for case in cases:
            c=case['contract'];d={**case.pop('design_fields'),'contract_sha256':_digest(c)}
            if case['size']==2:d['validation']['budget']=1
            vp,pp,ap,cp,focus=policies(c,d)
            case.update({'design':d,'validation_policy':vp,'property_policy':pp,'planner_policy':ap,'cost_policy':cp,'focus':focus})
            assert set(outcomes[case['id']])==set(d['discovery']['costs'])|set(d['validation']['costs'])
        for label,obj in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
