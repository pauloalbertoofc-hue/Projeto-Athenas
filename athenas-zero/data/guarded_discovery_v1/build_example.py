"""Build a pinned E-045 example; discovery responses are explicitly simulated."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'data'/'guarded_discovery_v1'
EX=ROOT/'examples'/'guarded_discovery'


def dump(name,obj):
    EX.mkdir(parents=True,exist_ok=True)
    (EX/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (EX/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')


if __name__=='__main__':
    case=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))[2]
    y=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))[case['id']]
    c=case['contract'];cp=_digest(c)
    d={'schema':1,'kind':'guarded_discovery_design','contract_sha256':cp,
       **{role:{'strategy':'minimax','budget':8,'max_errors':1,'costs':case['costs'][role]}
          for role in ('discovery','validation')},'outside_patterns':case['outside_patterns']}
    dp=_digest(d);t={'schema':1,'design_sha256':dp,'observations':[]}
    dump('contract',c);dump('design',d);dump('transcript',t)
    while True:
        r=plan(c,cp,d,dp,t,_digest(t))
        if r['next_observation'] is None:break
        p=r['next_observation']['point']
        t['observations'].append({'point':p,'observed':y[p]^int(not t['observations'])})
    dump('transcript_simulated',t);dump('proposal',r['proposal'])
    dump('validation_binding',r['validation_binding'])
    dump('validation_transcript',{'schema':1,'design_sha256':r['validation_binding_sha256'],'observations':[]})
