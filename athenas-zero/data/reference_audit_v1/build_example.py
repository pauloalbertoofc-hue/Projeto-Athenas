"""Pinned, clearly synthetic calibration replays for manual study."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.reference_audit import prepare, assess

DATA=Path(__file__).resolve().parent
ROOT=DATA.parents[1]


def run(fn,*objs):
    return fn(*(x for obj in objs for x in (obj,_digest(obj))))


def write(folder,name,obj):
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')


def main():
    case=next(x for x in json.loads((DATA/'cases_calibration.json').read_text()) if x['id']=='n3_w00')
    c,d=case['contract'],case['design'];outcomes=json.loads((DATA/'outcomes_calibration.json').read_text())[case['id']]
    choices={'reference_corruption':'no_bias__bad_a__clean','instrument_bias':'bias_a__valid_reference__clean',
             'mixed_cancellation':'bias_a__bad_a__clean','local_errors':'no_bias__valid_reference__bounded',
             'hidden_dependency':'hidden_dependency','outside_model':'point_overflow'}
    for name,scenario in choices.items():
        folder=ROOT/'examples'/'reference_audit'/name;folder.mkdir(parents=True,exist_ok=True)
        write(folder,'contract',c);write(folder,'design',d)
        for mode in ('trusted','joint','shared','diverse'):
            p=case['policies'][mode];plan=run(prepare,c,d,p);schedule=plan['binding']['schedule']
            obs=[{'measurement_id':e['id'],'observed':outcomes[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
            t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
            write(folder,'policy_'+mode,p);write(folder,'transcript_'+mode+'_simulated',t)
            write(folder,'result_'+mode,run(assess,c,d,p,t))
            if mode=='diverse':
                prefix={**t,'observations':obs[:sum(e['phase']=='discovery' for e in schedule)]}
                write(folder,'discovery_prefix_simulated',prefix)
                write(folder,'prefix_result',run(assess,c,d,p,prefix))


if __name__=='__main__':
    main()
