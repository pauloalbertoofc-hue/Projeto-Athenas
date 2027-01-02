"""Produce synthetic, pinned E-055 examples without reading evaluator references."""
from pathlib import Path
import json
from athenas_zero.shared_bias_controls import prepare,assess
from athenas_zero.portuguese import _digest
DATA=Path(__file__).resolve().parent
ROOT=DATA.parents[1]
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
def write(folder,name,obj):
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')

if __name__=='__main__':
    case=next(x for x in json.loads((DATA/'cases_calibration.json').read_text()) if x['id']=='n3_w00')
    c,d=case['contract'],case['design']
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text())[case['id']]
    for scenario in ('bias_a_clean','bias_unanchored_clean','invalid_reference','outside_model'):
        folder=ROOT/'examples'/'shared_bias_controls'/scenario;folder.mkdir(parents=True,exist_ok=True)
        write(folder,'contract',c);write(folder,'design',d)
        for label,mode in [('ordinary','ordinary_fixed'),('discriminant','discriminant_optimal')]:
            policy=case['policies'][mode];p=run(prepare,c,d,policy);schedule=p['binding']['schedule']
            obs=[{'measurement_id':r['id'],'observed':outcomes[scenario][f"p:{r['source']}:{r['target']}" if r['kind']=='point' else f"c:{r['target']}"]} for r in schedule]
            t={'schema':1,'binding_sha256':p['binding_sha256'],'observations':obs}
            result=run(assess,c,d,policy,t)
            for name,obj in [(f'policy_{label}',policy),(f'plan_{label}',p),(f'transcript_{label}_simulated',t),(f'result_{label}',result)]:write(folder,name,obj)
            if label=='discriminant':
                prefix={**t,'observations':obs[:sum(r['phase']=='discovery' for r in schedule)]}
                write(folder,'discovery_prefix_simulated',prefix)
                write(folder,'prefix_result',run(assess,c,d,policy,prefix))
                assert result['conditional_bias_required']==(scenario in ('bias_a_clean','invalid_reference'))
                assert bool(result['compatible_profile_ids'])==(scenario!='outside_model')
