"""Fixed E-047 simulated example with prospective policy and terminal report."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan
from athenas_zero.countermodel_planning import prepare,plan_validation
from athenas_zero.portuguese import _digest
ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'countermodel_planning_v1';EX=ROOT/'examples'/'countermodel_planning'

def dump(name,obj):
    EX.mkdir(parents=True,exist_ok=True)
    (EX/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (EX/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')

if __name__=='__main__':
    case=next(c for c in json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8')) if c['id']=='n4_w00')
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))[case['id']]
    c=case['contract'];cp=_digest(c);d={**case['design_fields'],'contract_sha256':cp};dp=_digest(d)
    pol={'schema':1,'kind':'countermodel_validation_policy','joint_design_sha256':dp,'mode':'countermodel_minimax'}
    pin=_digest(pol);dt={'schema':1,'design_sha256':dp,'observations':[]}
    dump('contract',c);dump('design',d);dump('policy',pol)
    while True:
        r=plan(c,cp,d,dp,dt,_digest(dt))
        if not r['next_observation']:break
        p=r['next_observation']['point'];dt['observations'].append({'point':p,'observed':outcomes[p]})
    prop=r['proposal'];pp=r['proposal_sha256']
    dump('discovery_transcript_simulated',dt);dump('proposal',prop)
    b=prepare(c,cp,d,dp,dt,_digest(dt),prop,pp,pol,pin)
    dump('validation_binding',b['binding'])
    vt={'schema':1,'design_sha256':b['binding_sha256'],'observations':[]};dump('transcript',vt)
    while True:
        q=plan_validation(c,cp,d,dp,dt,_digest(dt),prop,pp,pol,pin,vt,_digest(vt))
        if not q['next_observation']:break
        p=q['next_observation']['point'];vt['observations'].append({'point':p,'observed':outcomes[p]})
    dump('transcript_simulated',vt);dump('result',q)
