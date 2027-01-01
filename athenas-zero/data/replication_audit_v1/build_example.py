"""E-054 illustrative calibration scenarios; no truth reference read."""
from pathlib import Path
import json
from athenas_zero.replication_audit import assess
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'replication_audit_v1';EX=ROOT/'examples'/'replication_audit'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
if __name__=='__main__':
    cases=load(DATA/'cases_calibration.json');outcomes=load(DATA/'outcomes_calibration.json')
    case=next(c for c in cases if c['id']=='n3_w00');c,d=case['contract'],case['design']
    for scenario in ('primary_discovery_overflow','control_overflow','common_mode_point_bias','invalid_control_reference'):
        ans=outcomes[case['id']][scenario]
        t={'schema':1,'design_sha256':_digest(d),'observations':[{'measurement_id':r['id'],'observed':ans[r['id']]} for r in d['schedule']]}
        prefix={**t,'observations':t['observations'][:sum(x['phase']=='discovery' for x in d['schedule'])]}
        r=run(assess,c,d,t);pr=run(assess,c,d,prefix)
        assert r['conditional_conflict_detected']==(scenario!='common_mode_point_bias')
        assert not r['source_fault_attributed'] and pr['terminal_conflict_certificate_sha256'] is None
        for key,obj in [('contract',c),('design',d),('transcript_simulated',t),('discovery_prefix_simulated',prefix),
                        ('result',r),('prefix_result',pr)]:
            dump(EX/scenario,key,obj)
