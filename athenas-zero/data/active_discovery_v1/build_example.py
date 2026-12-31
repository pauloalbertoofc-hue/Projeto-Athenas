"""Build pinned synthetic E-044 example from first calibration world."""
from pathlib import Path
import json
from athenas_zero.active_discovery import plan
from athenas_zero.portuguese import _digest

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT/'data'/'active_discovery_v1'
EXAMPLE = ROOT/'examples'/'active_discovery'


def write(name, value):
    EXAMPLE.mkdir(parents=True,exist_ok=True)
    (EXAMPLE/f'{name}.json').write_text(json.dumps(value,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (EXAMPLE/f'{name}.sha256').write_text(_digest(value)+'\n',encoding='utf-8')


if __name__ == '__main__':
    case=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))[0]
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))[case['id']]
    c=case['contract'];cp=_digest(c)
    d={'schema':1,'kind':'active_discovery_design','contract_sha256':cp,
       'max_errors':1,'strategy':'minimax','budget':8,'costs':case['discovery_costs']}
    dp=_digest(d);t={'schema':1,'design_sha256':dp,'observations':[]}
    write('contract',c);write('design',d);write('transcript',t)
    while True:
        r=plan(c,cp,d,dp,t,_digest(t))
        if r['next_observation'] is None:break
        p=r['next_observation']['point']
        t['observations'].append({'point':p,'observed':outcomes[p]^int(not t['observations'])})
    write('transcript_simulated',t);write('proposal',r['proposal'])
    v={'schema':1,'kind':'robust_validation_design','contract_sha256':cp,'proposal_sha256':r['proposal_sha256'],
       'strategy':'minimax','budget':8,'max_errors':1,'costs':case['validation_costs'],
       'outside_patterns':case['outside_patterns']}
    write('validation_design',v);write('validation_transcript',{'schema':1,'design_sha256':_digest(v),'observations':[]})
