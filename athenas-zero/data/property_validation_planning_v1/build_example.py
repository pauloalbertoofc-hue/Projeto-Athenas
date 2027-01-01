"""E-052 two calibration examples with differing recommendations; no references loaded."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.countermodel_planning import prepare as base_prepare,plan_validation
from athenas_zero.property_validation_planning import prepare,plan
from athenas_zero.partial_property_certification import assess
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'property_validation_planning_v1';EX=ROOT/'examples'/'property_validation_planning'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
if __name__=='__main__':
    cases=load(DATA/'cases_calibration.json');outcomes=load(DATA/'outcomes_calibration.json')
    for name,cid in [('single_observation_focus','n2_w00'),('cost_budget_focus','n3_w00')]:
        case=next(x for x in cases if x['id']==cid)
        c,d,vp,pp,ap=[case[k] for k in ('contract','design','validation_policy','property_policy','planner_policy')]
        ans=outcomes[cid];dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
        while True:
            dr=run(discovery,c,d,dt)
            if not dr['next_observation']:break
            p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':ans[p]})
        prop=dr['proposal'];prepared=run(prepare,c,d,dt,prop,vp,pp,ap)
        empty={'schema':1,'design_sha256':prepared['binding_sha256'],'observations':[]}
        prefix=run(plan,c,d,dt,prop,vp,pp,ap,empty);vt={**empty,'observations':[]}
        while True:
            r=run(plan,c,d,dt,prop,vp,pp,ap,vt);nxt=r['planning']['next_observation']
            if not nxt:break
            p=nxt['point'];vt['observations'].append({'point':p,'observed':ans[p]})
        bp=run(base_prepare,c,d,dt,prop,vp)
        bt={'schema':1,'design_sha256':bp['binding_sha256'],'observations':[]}
        while True:
            br=run(plan_validation,c,d,dt,prop,vp,bt)
            if not br['next_observation']:break
            p=br['next_observation']['point'];bt['observations'].append({'point':p,'observed':ans[p]})
        baseline=run(assess,c,d,dt,prop,vp,bt,pp)
        assert baseline['terminal_certified_property_count']<r['property_assessment']['terminal_certified_property_count']
        assert not prefix['property_assessment']['terminal_certified_property_count']
        assert vt['observations'][0]['point']!=bt['observations'][0]['point']
        for key,obj in [('contract',c),('design',d),('discovery_transcript_simulated',dt),('proposal',prop),('validation_policy',vp),
                        ('property_policy',pp),('planner_policy',ap),('binding',prepared),('empty_transcript',empty),
                        ('prefix_result',prefix),('validation_transcript_simulated',vt),('result',r),
                        ('baseline_transcript_simulated',bt),('baseline_result',baseline)]:
            dump(EX/name,key,obj)
