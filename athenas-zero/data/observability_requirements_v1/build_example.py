"""Three prospective cases: impossibility, fresh guarded template, and guard shadow."""
from pathlib import Path
import json
from athenas_zero.observability_requirements import assess
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'observability_requirements_v1';EX=ROOT/'examples'/'observability_requirements'
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
if __name__=='__main__':
    cases=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))
    for name,cid,status in [('impossible_reserve','n4_w00','reserve_constraint_impossible'),
                            ('guarded_fresh_design','probe_noiseless_reassign_00','guarded_universal_possible'),
                            ('guard_shadow','probe_guard_shadow_00','class_possible_guard_blocked')]:
        case=next(c for c in cases if c['id']==cid)
        c,d,p=[case[k] for k in ('contract','design','policy')]
        r=assess(c,_digest(c),d,_digest(d),p,_digest(p));assert r['status']==status
        for key,obj in [('source_contract',c),('source_design',d),('policy',p),('diagnostic',r)]:dump(EX/name,key,obj)
        t=r['affordable_class_template_for_fresh_experiment']
        if t is not None:
            for key in ('contract','design'):dump(EX/name,'fresh_class_'+key,t[key])
