"""Two E-048 prospective certificates: simulated discovery, no V answers."""
from pathlib import Path
import json
from athenas_zero.guarded_discovery import plan
from athenas_zero.structural_identifiability import assess
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[2];DATA=ROOT/'data'/'structural_identifiability_v1';EX=ROOT/'examples'/'structural_identifiability'
def dump(folder,name,obj):
    folder.mkdir(parents=True,exist_ok=True)
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))

if __name__=='__main__':
    cases=json.loads((DATA/'cases_calibration.json').read_text(encoding='utf-8'))
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text(encoding='utf-8'))
    for name,cid in [('positive_possible','n2_w00'),('structural_limit','n4_w00')]:
        case=next(c for c in cases if c['id']==cid)
        c=case['contract'];d={**case['design_fields'],'contract_sha256':_digest(c)}
        observed={p:y for p,y in outcomes[cid].items() if p in d['discovery']['costs']}
        dt={'schema':1,'design_sha256':_digest(d),'observations':[]}
        while True:
            r=run(plan,c,d,dt)
            if r['next_observation'] is None:break
            point=r['next_observation']['point'];dt['observations'].append({'point':point,'observed':observed[point]})
        p=r['proposal'];q=run(assess,c,d,dt,p)
        assert q['status']==('positive_possible_within_budget' if name=='positive_possible' else 'structurally_unattainable')
        for key,obj in [('contract',c),('design',d),('discovery_transcript_simulated',dt),('proposal',p),('diagnostic',q)]:
            dump(EX/name,key,obj)
