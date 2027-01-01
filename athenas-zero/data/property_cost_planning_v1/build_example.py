"""E-053 calibration examples of early stop and cheaper action; no truth references."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan as discovery
from athenas_zero.property_validation_planning import prepare as prior_prepare,plan as prior_plan
from athenas_zero.property_cost_planning import prepare,plan
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'property_cost_planning_v1';EX=ROOT/'examples'/'property_cost_planning'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
if __name__=='__main__':
    cases=load(DATA/'cases_calibration.json');outcomes=load(DATA/'outcomes_calibration.json')
    for name,cid in [('early_stop_same_coverage','n4_w01'),('cheaper_worst_case','n4_w03')]:
        case=next(x for x in cases if x['id']==cid)
        c,d,vp,pp,ap,cp=[case[k] for k in ('contract','design','validation_policy','property_policy','planner_policy','cost_policy')]
        ans=outcomes[cid];dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
        while True:
            dr=run(discovery,c,d,dt)
            if not dr['next_observation']:break
            p=dr['next_observation']['point'];dt['observations'].append({'point':p,'observed':ans[p]})
        prop=dr['proposal'];prepared=run(prepare,c,d,dt,prop,vp,pp,ap,cp)
        empty={'schema':1,'design_sha256':prepared['binding_sha256'],'observations':[]}
        prefix=run(plan,c,d,dt,prop,vp,pp,ap,cp,empty);vt={**empty,'observations':[]}
        while True:
            r=run(plan,c,d,dt,prop,vp,pp,ap,cp,vt);nxt=r['planning']['next_observation']
            if not nxt:break
            p=nxt['point'];vt['observations'].append({'point':p,'observed':ans[p]})
        pprep=run(prior_prepare,c,d,dt,prop,vp,pp,ap)
        pt={'schema':1,'design_sha256':pprep['binding_sha256'],'observations':[]}
        while True:
            old=run(prior_plan,c,d,dt,prop,vp,pp,ap,pt);nxt=old['planning']['next_observation']
            if not nxt:break
            p=nxt['point'];pt['observations'].append({'point':p,'observed':ans[p]})
        assert old['planning']['spent']>r['planning']['spent']
        assert old['property_assessment']['terminal_certified_property_count']==r['property_assessment']['terminal_certified_property_count']
        assert not prefix['property_assessment']['terminal_certified_property_count']
        if name=='early_stop_same_coverage':assert r['planning']['voluntary_stop']
        for key,obj in [('contract',c),('design',d),('discovery_transcript_simulated',dt),('proposal',prop),('validation_policy',vp),
                        ('property_policy',pp),('planner_policy',ap),('cost_policy',cp),('binding',prepared),('empty_transcript',empty),
                        ('prefix_result',prefix),('validation_transcript_simulated',vt),('result',r),
                        ('prior_transcript_simulated',pt),('prior_result',old)]:
            dump(EX/name,key,obj)
