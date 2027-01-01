"""E-051 fixed simulated cases, no reference truth read."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.countermodel_planning import prepare,plan_validation
from athenas_zero.partial_property_certification import assess
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'partial_property_certification_v1';EX=ROOT/'examples'/'partial_property_certification'
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
if __name__=='__main__':
    cases=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))
    for name,cid in [('clean_partial','n2_w02'),('aggregate_under_caps','n4_w01')]:
        case=next(c for c in cases if c['id']==cid);c,d,vp,pp=[case[k] for k in ('contract','design','validation_policy','property_policy')]
        dt={'schema':1,'design_sha256':_digest(d),'observations':[]};ans=outcomes[cid]
        while True:
            dr=run(discovery,c,d,dt)
            if dr['next_observation'] is None:break
            p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':ans[p]})
        prop=dr['proposal'];binding=run(prepare,c,d,dt,prop,vp)
        vt={'schema':1,'design_sha256':binding['binding_sha256'],'observations':[]}
        while True:
            vr=run(plan_validation,c,d,dt,prop,vp,vt)
            if vr['next_observation'] is None:break
            p=vr['next_observation']['point'];vt['observations'].append({'point':p,'observed':ans[p]})
        result=run(assess,c,d,dt,prop,vp,vt,pp)
        assert result['membership_decision_unchanged']=='abstain' and result['terminal_certified_property_count']>0
        for key,obj in [('contract',c),('design',d),('discovery_transcript_simulated',dt),('proposal',prop),
                        ('validation_policy',vp),('validation_transcript_simulated',vt),('property_policy',pp),('result',result)]:
            dump(EX/name,key,obj)
