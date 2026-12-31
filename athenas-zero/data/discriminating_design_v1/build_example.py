"""Deterministic prospective E-049 examples; source & derived contracts fully pinned."""
from pathlib import Path
import json
from athenas_zero.discriminating_design import propose
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'discriminating_design_v1';EX=ROOT/'examples'/'discriminating_design'
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
if __name__=='__main__':
    cases=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))
    for name,cid,status in [('structural_limit','n2_w00','no_scientific_or_cost_improvement'),
                            ('repartition_improved','n4_w00','scientific_objective_improved')]:
        case=next(c for c in cases if c['id']==cid);c=case['contract'];d={**case['design_fields'],'contract_sha256':_digest(c)}
        r=propose(c,_digest(c),d,_digest(d));assert r['status']==status
        new=r['recommended_new_template']
        for key,obj in [('source_contract',c),('source_design',d),('diagnostic',r),
                        ('recommended_contract',new['contract']),('recommended_design',new['design'])]:dump(EX/name,key,obj)
