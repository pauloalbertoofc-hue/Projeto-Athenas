"""Pinned illustrative calibration replays; no labels read."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_certification import prepare,assess

DATA=Path(__file__).resolve().parent;ROOT=DATA.parents[1]


def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))


def write(folder,name,obj):
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n')


def main():
    cases=json.loads((DATA/'cases_calibration.json').read_text())
    case=next(x for x in cases if x['id']=='n3_w00')
    outcomes=json.loads((DATA/'outcomes_calibration.json').read_text())[case['id']]
    a=tuple(case[k] for k in ('contract','design','policy','envelope'));plan=run(prepare,*a)
    choices={'ordinary':'hidden_shared__flip_primary__bias_a__valid_reference__clean',
             'forged_contrasts':'forged_contrasts','double_marker':'double_marker','double_contrast':'double_contrast',
             'mixed_double':'mixed_double','outside_budget':'all_four','outside_base':'point_overflow'}
    for name,scenario in choices.items():
        folder=ROOT/'examples'/'adversarial_certification'/name;folder.mkdir(parents=True,exist_ok=True)
        for key,obj in zip(('contract','design','policy','envelope'),a):write(folder,key,obj)
        write(folder,'plan',plan)
        schedule=plan['binding']['schedule']
        obs=[{'measurement_id':e['id'],'observed':outcomes[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
        t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
        write(folder,'transcript_simulated',t);write(folder,'result',run(assess,*a,t))
        if name=='forged_contrasts':
            pref={**t,'observations':obs[:sum(e['phase']=='discovery' for e in schedule)]}
            write(folder,'discovery_prefix_simulated',pref);write(folder,'prefix_result',run(assess,*a,pref))


if __name__=='__main__':main()
