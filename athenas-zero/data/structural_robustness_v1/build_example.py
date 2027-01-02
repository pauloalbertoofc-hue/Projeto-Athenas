"""Examples: fixed E-060 vs full-catalog redesigned acquisition, no labels."""
from pathlib import Path
import json
from athenas_zero.portuguese import _digest
from athenas_zero.structural_robustness import prepare,assess

DATA=Path(__file__).resolve().parent;ROOT=DATA.parents[1]
def run(fn,*objs):return fn(*(x for o in objs for x in (o,_digest(o))))
def write(f,n,o):
    (f/f'{n}.json').write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n')
    (f/f'{n}.sha256').write_text(_digest(o)+'\n')

def main():
    c=next(x for x in json.loads((DATA/'cases_calibration.json').read_text()) if x['id']=='n3_w00')
    data=json.loads((DATA/'outcomes_calibration.json').read_text())[c['id']]
    keys=('contract','design','policy','envelope','extension','catalog');args=tuple(c[k] for k in keys)
    choices={'common_mode':'unmodeled_common_mode','paired_failure':'right_plus_new','clean_compromised':'hidden_shared__flip_primary__bias_a__valid_reference__clean',
             'outside_budget':'common_plus_old_overlimit','outside_base':'point_overflow'}
    for name,scenario in choices.items():
        f=ROOT/'examples'/'structural_robustness'/name;f.mkdir(parents=True,exist_ok=True)
        for key,o in zip(keys,args):write(f,key,o)
        for mode in ('separated_fixed','full_fixed','full_optimal'):
            a=(*args,c['strategies'][mode]);p=run(prepare,*a);write(f,'strategy_'+mode,a[-1]);write(f,'plan_'+mode,p)
            obs=[{'measurement_id':e['id'],'observed':data[scenario][f"{e['kind']}:{e['source']}:{e['target']}"]} for e in p['binding']['schedule']]
            t={'schema':1,'binding_sha256':p['binding_sha256'],'observations':obs}
            write(f,'transcript_'+mode+'_simulated',t);write(f,'result_'+mode,run(assess,*a,t))
            if name=='common_mode' and mode=='full_optimal':
                pref={**t,'observations':obs[:-len(p['binding']['selected_ids'])]}
                write(f,'base_prefix_simulated',pref);write(f,'prefix_result',run(assess,*a,pref))
if __name__=='__main__':main()
