"""E-052 fresh worlds; focused catalog and policies fixed before reading outcomes."""
from pathlib import Path
import importlib.util,json
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def policies(c,d):
    vp={'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':_digest(d),'mode':'countermodel_minimax'}
    roles={r:sorted(p['id'] for p in c['points'] if p['role']==r) for r in ('discovery','validation','reserved')}
    focus=roles['validation'][-1]
    ids=sorted(p['id'] for p in c['points'])
    defs=[];seen=set()
    def add(row):
        k=_digest(row)
        if k not in seen:seen.add(k);defs.append({'id':f'q{len(defs):02d}',**row})
    for p in ids:add({'kind':'point_is','point':p,'value':1})
    # Focus relationships fixed by IDs/roles, including an unknown reserved point.
    partners=[p for p in roles['discovery'][:2]+roles['validation'][:2]+roles['reserved'][:1] if p!=focus]
    for p in partners:
        group=sorted((p,focus))
        add({'kind':'count_in_range','points':group,'lower':0,'upper':0})
        add({'kind':'count_in_range','points':group,'lower':2,'upper':2})
        add({'kind':'parity_is','points':group,'value':0})
        add({'kind':'implies','antecedent':focus,'consequent':p})
        add({'kind':'implies','antecedent':p,'consequent':focus})
    for group in [roles['validation'],sorted(roles['discovery']+roles['validation']),ids]:
        n=len(group)
        for lo,hi in [(0,0),((n+1)//2,n),(0,n//2),(n,n)]:
            add({'kind':'count_in_range','points':list(group),'lower':lo,'upper':hi})
    assert len(defs)<=64
    pp={'schema':1,'kind':'partial_property_policy','joint_design_sha256':_digest(d),
        'validation_policy_sha256':_digest(vp),'properties':defs}
    ap={'schema':1,'kind':'property_validation_planner_policy','joint_design_sha256':_digest(d),
        'validation_policy_sha256':_digest(vp),'property_policy_sha256':_digest(pp),'mode':'property_minimax'}
    return vp,pp,ap,focus


if __name__=='__main__':
    for split,seed,n in [('calibration',8522027,4),('test',9522027,8)]:
        cases,outcomes,references=module.build(seed,n)
        for case in cases:
            c=case['contract'];d={**case.pop('design_fields'),'contract_sha256':_digest(c)}
            # Prospectively restrict the small stratum to one of two V points.
            if case['size']==2:d['validation']['budget']=1
            vp,pp,ap,focus=policies(c,d)
            case.update({'design':d,'validation_policy':vp,'property_policy':pp,'planner_policy':ap,'focus':focus})
            assert set(outcomes[case['id']])==set(d['discovery']['costs'])|set(d['validation']['costs'])
        for label,obj in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
