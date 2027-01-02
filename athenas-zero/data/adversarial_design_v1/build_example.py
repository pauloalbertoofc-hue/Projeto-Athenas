"""Calibration examples for the two equal-cost strategies and a strict prefix."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.adversarial_design import prepare,assess

DATA=Path(__file__).resolve().parent;ROOT=DATA.parents[1]
def run(fn,*objs):return fn(*(x for obj in objs for x in (obj,_digest(obj))))
def write(f,n,obj):
    (f/f'{n}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
    (f/f'{n}.sha256').write_text(_digest(obj)+'\n')

def main():
    case=next(x for x in json.loads((DATA/'cases_calibration.json').read_text()) if x['id']=='n3_w00')
    data=json.loads((DATA/'outcomes_calibration.json').read_text())[case['id']]
    keys=('contract','design','policy','envelope','extension');args=tuple(case[k] for k in keys)
    choices={'normal':'hidden_shared__flip_primary__bias_a__valid_reference__clean','two_new_failures':'new_paths_double',
             'forged_contrasts':'forged_contrasts','unmodeled_common_mode':'unmodeled_common_mode','outside_base':'point_overflow'}
    for name,scenario in choices.items():
        folder=ROOT/'examples'/'adversarial_design'/name;folder.mkdir(parents=True,exist_ok=True)
        for key,obj in zip(keys,args):write(folder,key,obj)
        for mode in ('ordinary_fixed','robust_optimal'):
            a=(*args,case['strategies'][mode]);p=run(prepare,*a);write(folder,'strategy_'+mode,a[-1]);write(folder,'plan_'+mode,p)
            obs=[{'measurement_id':e['id'],'observed':data[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in p['binding']['schedule']]
            t={'schema':1,'binding_sha256':p['binding_sha256'],'observations':obs}
            write(folder,'transcript_'+mode+'_simulated',t);write(folder,'result_'+mode,run(assess,*a,t))
            if name=='two_new_failures' and mode=='robust_optimal':
                pref={**t,'observations':obs[:-len(p['binding']['selected_ids'])]}
                write(folder,'base_prefix_simulated',pref);write(folder,'prefix_result',run(assess,*a,pref))
if __name__=='__main__':main()
