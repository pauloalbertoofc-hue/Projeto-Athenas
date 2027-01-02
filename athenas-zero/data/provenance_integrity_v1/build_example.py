"""Pinned synthetic calibration replay examples; no evaluator truth labels read."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.provenance_integrity import prepare,assess,MODES

DATA=Path(__file__).resolve().parent;ROOT=DATA.parents[1]


def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))


def write(folder,name,obj):
    (folder/f'{name}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')
    (folder/f'{name}.sha256').write_text(_digest(obj)+'\n',encoding='utf-8')


def main():
    case=next(x for x in json.loads((DATA/'cases_calibration.json').read_text()) if x['id']=='n3_w00')
    c,d=case['contract'],case['design'];outcomes=json.loads((DATA/'outcomes_calibration.json').read_text())[case['id']]
    choices={'masked_dependency':'hidden_shared__flip_primary__bias_a__valid_reference__clean',
             'false_dependency':'nominal__flip_primary__no_bias__bad_a__clean',
             'covert_compromise':'hidden_shared__covert_primary__bias_a__valid_reference__clean',
             'forged_contrasts':'forged_contrasts','masked_contrasts':'masked_contrasts','outside_model':'point_overflow'}
    for name,scenario in choices.items():
        folder=ROOT/'examples'/'provenance_integrity'/name;folder.mkdir(parents=True,exist_ok=True)
        write(folder,'contract',c);write(folder,'design',d)
        for mode in MODES:
            p=case['policies'][mode];plan=run(prepare,c,d,p);schedule=plan['binding']['schedule']
            obs=[{'measurement_id':e['id'],'observed':outcomes[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in schedule]
            t={'schema':1,'binding_sha256':plan['binding_sha256'],'observations':obs}
            write(folder,'policy_'+mode,p);write(folder,'transcript_'+mode+'_simulated',t)
            write(folder,'result_'+mode,run(assess,c,d,p,t))
            if mode=='contrast_optimal':
                pref={**t,'observations':obs[:sum(e['phase']=='discovery' for e in schedule)]}
                write(folder,'discovery_prefix_simulated',pref);write(folder,'prefix_result',run(assess,c,d,p,pref))


if __name__=='__main__':main()
