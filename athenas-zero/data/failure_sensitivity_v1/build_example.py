"""Sealed E-062 examples, using only synthetic potential responses."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.failure_sensitivity import prepare, assess

DATA=Path(__file__).resolve().parent
ROOT=DATA.parents[1]
KEYS=('contract','design','policy','envelope','extension','catalog','strategy','sensitivity')


def run(fn,*objs):
    return fn(*(v for o in objs for v in (o,_digest(o))))


def write(folder,name,obj):
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n')


if __name__=='__main__':
    c=json.loads((DATA/'cases_calibration.json').read_text())[0]
    values=json.loads((DATA/'outcomes_calibration.json').read_text())[c['id']]
    args=[c[k] for k in KEYS]
    p=run(prepare,*args)
    folder=ROOT/'examples'/'failure_sensitivity'/'matched_history'
    folder.mkdir(parents=True,exist_ok=True)
    for key,o in zip(KEYS,args):
        write(folder,key,o)
    write(folder,'plan',p)
    for scenario in ('common_plus_old_overlimit','hidden_shared__flip_primary__bias_a__valid_reference__clean','point_overflow'):
        obs=[{'measurement_id':e['id'],'observed':values[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in p['binding']['schedule']]
        t={'schema':1,'binding_sha256':p['binding']['structural_binding_sha256'],'observations':obs}
        write(folder,scenario+'_transcript',t)
        write(folder,scenario+'_result',run(assess,*args,t))
    t['observations']=[]
    write(folder,'empty_prefix_transcript',t)
    write(folder,'empty_prefix_result',run(assess,*args,t))
