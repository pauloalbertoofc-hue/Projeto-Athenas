"""E-061 matched prospective synthetic worlds, rival failure structures."""
from pathlib import Path
import importlib.util,json
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('e060_corpus',ROOT.parent/'adversarial_design_v1'/'build_corpus.py')
e060=importlib.util.module_from_spec(spec);spec.loader.exec_module(e060)
METHODS=('separated_fixed','partial_fixed','partial_optimal','full_fixed','full_optimal')


def catalog_for(ext):
    cands={a['id']:a for a in ext['candidates']}
    def group(id,targets,cost):return {'id':id,'targets':sorted(targets),'cost':cost}
    return {'schema':1,'kind':'shared_failure_catalog','extension_sha256':_digest(ext),'structures':[
        {'id':'separated','added_groups':[]},
        {'id':'paired_left','added_groups':[group('shared_left',['alt_c0','alt_c1'],1)]},
        {'id':'paired_right','added_groups':[group('shared_right',['alt_c2','alt_c3'],1)]},
        {'id':'common','added_groups':[group('shared_all',[p for p in cands if cands[p]['role']=='diverse'],2)]}]}


def strategies(catalog):
    def s(ids,mode):return {'schema':1,'kind':'structural_robustness_strategy','catalog_sha256':_digest(catalog),'structure_ids':sorted(ids),'mode':mode}
    small=['separated'];mid=['separated','paired_left','paired_right'];full=mid+['common']
    return {'separated_fixed':s(small,'fixed_e060'),'partial_fixed':s(mid,'fixed_e060'),'partial_optimal':s(mid,'optimize'),
            'full_fixed':s(full,'fixed_e060'),'full_optimal':s(full,'optimize')}


def build(seed,per_size):
    cases,old_out,old_refs=e060.build(seed,per_size);new=[];outcomes={};references={}
    for case in cases:
        cid=case['id'];ext=case['extension'];catalog=catalog_for(ext);new.append({**{k:v for k,v in case.items() if k!='strategies'},'catalog':catalog,'strategies':strategies(catalog)})
        rows={};labels={}
        for name,values in old_out[cid].items():
            lab=old_refs[cid]['scenarios'][name]
            if name=='unmodeled_common_mode':
                # Same potential words as E-060, now covered by a declared common group.
                lab={**lab,'failed_group_ids':['shared_all'],'injected_failure_cost':2,
                     'outside_base_assumptions':False,'within_budget':True}
                structure='common'
            else:structure='separated'
            rows[name]=values;labels[name]={**lab,'actual_structure':structure}
        orig=e060.e059.BASE[0];base=old_out[cid][orig];actual=old_refs[cid]['scenarios'][orig]
        for name,s,group,single,pair in (
            ('left_plus_new','paired_left','shared_left','alt3',('alt_c0','alt_c1')),
            ('right_plus_new','paired_right','shared_right','alt0',('alt_c2','alt_c3'))):
            affected={a['id'] for a in ext['candidates'] if single in a['group_ids']}|set(pair)
            values=dict(base)
            for p in affected:values['additional:e060_additional:'+p]^=1
            rows[name]=values;labels[name]={**actual,'actual_structure':s,'failed_group_ids':sorted((single,group)),
                'injected_failure_cost':2,'within_budget':True,'outside_base_assumptions':False,'additional_flipped_targets':sorted(affected)}
        # Deliberate beyond-budget combination: old forged contrasts + all new diverse signals.
        values=dict(old_out[cid]['forged_contrasts']);affected=[a['id'] for a in ext['candidates'] if a['role']=='diverse']
        for p in affected:values['additional:e060_additional:'+p]^=1
        rows['common_plus_old_overlimit']=values
        labels['common_plus_old_overlimit']={**old_refs[cid]['scenarios']['forged_contrasts'],'actual_structure':'common',
            'failed_group_ids':['contrast_d','contrast_v','shared_all'],'injected_failure_cost':4,'within_budget':False,
            'additional_flipped_targets':sorted(affected)}
        outcomes[cid]=rows;references[cid]={'observable_truth':old_refs[cid]['observable_truth'],'scenarios':labels}
    return new,outcomes,references


def main():
    for split,seed,n in (('calibration',10612027,2),('test',20612027,4)):
        for key,obj in zip(('cases','outcomes','references'),build(seed,n)):
            (ROOT/f'{key}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':main()
