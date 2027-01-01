"""E-051 fresh E-046 worlds, property catalogs fixed from IDs/roles before outcomes."""
from pathlib import Path
import importlib.util,json
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e046_corpus',ROOT.parent/'residual_abstention_v1'/'build_corpus.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)


def policies(c,d):
    vp={'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':_digest(d),'mode':'countermodel_minimax'}
    ids=sorted(x['id'] for x in c['points'])
    roles={role:sorted(x['id'] for x in c['points'] if x['role']==role) for role in ('discovery','validation','reserved')}
    definitions=[];seen=set()
    def add(row):
        h=_digest(row)
        if h not in seen:
            seen.add(h);definitions.append({'id':f'q{len(definitions):02d}',**row})
    for p in ids:add({'kind':'point_is','point':p,'value':1})
    for group in [roles['discovery'],roles['validation'],roles['reserved'],sorted(roles['discovery']+roles['validation']),ids]:
        n=len(group)
        if n<2:continue
        add({'kind':'parity_is','points':group,'value':0})
        for lo,hi in [(0,0),(1,n),((n+1)//2,n),(0,n//2),(n,n),(0,n-1)]:
            add({'kind':'count_in_range','points':group,'lower':lo,'upper':hi})
    for a,b in [('discovery','validation'),('validation','reserved'),('reserved','discovery')]:
        add({'kind':'implies','antecedent':roles[a][0],'consequent':roles[b][0]})
    assert len(definitions)<=64
    pp={'schema':1,'kind':'partial_property_policy','joint_design_sha256':_digest(d),
        'validation_policy_sha256':_digest(vp),'properties':definitions}
    return vp,pp


if __name__=='__main__':
    for split,seed,n in [('calibration',8512027,4),('test',9512027,8)]:
        cases,outcomes,references=module.build(seed,n)
        for case in cases:
            c=case['contract'];d={**case.pop('design_fields'),'contract_sha256':_digest(c)}
            vp,pp=policies(c,d);case.update({'design':d,'validation_policy':vp,'property_policy':pp})
            assert set(outcomes[case['id']])==set(d['discovery']['costs'])|set(d['validation']['costs'])
        for label,obj in [('cases',cases),('outcomes',outcomes),('references',references)]:
            (ROOT/f'{label}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
