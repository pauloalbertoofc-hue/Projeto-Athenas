"""Pinned synthetic E-046 audit from a fixed calibration case, not a real measurement."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan,plan_validation
from athenas_zero.residual_abstention import assess
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'data'/'residual_abstention_v1'
EX=ROOT/'examples'/'residual_abstention'


def dump(name,obj):
    EX.mkdir(parents=True,exist_ok=True)
    (EX/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (EX/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')


if __name__=='__main__':
    case=next(c for c in json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8')) if c['id']=='n4_w00')
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))[case['id']]
    c=case['contract'];cp=_digest(c);d={**case['design_fields'],'contract_sha256':cp};dp=_digest(d)
    pol={'schema':1,'kind':'residual_abstention_policy','joint_design_sha256':dp,'mode':'residual_guarded'}
    dt={'schema':1,'design_sha256':dp,'observations':[]}
    dump('contract',c);dump('design',d);dump('policy',pol)
    while True:
        r=plan(c,cp,d,dp,dt,_digest(dt))
        if not r['next_observation']:break
        p=r['next_observation']['point'];dt['observations'].append({'point':p,'observed':outcomes[p]})
    prop=r['proposal'];pp=r['proposal_sha256'];vt={'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]}
    dump('discovery_transcript_simulated',dt);dump('proposal',prop);dump('validation_binding',r['validation_binding'])
    while True:
        q=plan_validation(c,cp,d,dp,dt,_digest(dt),prop,pp,vt,_digest(vt))
        if not q['next_observation']:break
        p=q['next_observation']['point'];vt['observations'].append({'point':p,'observed':outcomes[p]})
    dump('validation_transcript_simulated',vt)
    dump('assessment',assess(c,cp,d,dp,dt,_digest(dt),prop,pp,vt,_digest(vt),pol,_digest(pol)))
