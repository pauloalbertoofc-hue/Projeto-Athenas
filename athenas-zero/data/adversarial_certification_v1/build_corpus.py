"""Deterministic E-059 synthetic fault injection, separate labels from inputs."""
from pathlib import Path
import importlib.util, json, random
from athenas_zero.portuguese import _digest
from athenas_zero.provenance_integrity import prepare

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('e058_corpus', ROOT.parent/'provenance_integrity_v1'/'build_corpus.py')
e058 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e058)


def run(fn, *objs):
    return fn(*(v for obj in objs for v in (obj, _digest(obj))))


def envelope_for(plan):
    schedule = plan['binding']['schedule']; groups = []
    for phase, suffix in (('discovery', 'd'), ('validation', 'v')):
        for kind, prefix in (('provenance', 'marker'), ('contrast', 'contrast')):
            targets = sorted(e['target'] for e in schedule if e['kind']==kind and e['phase']==phase)
            assert targets
            groups.append({'id': prefix+'_'+suffix, 'targets': targets, 'cost': 1})
    groups.append({'id': 'cross_d', 'targets': sorted([groups[0]['targets'][0], groups[1]['targets'][0]]), 'cost': 2})
    return {'schema': 1, 'kind': 'adversarial_premise_envelope', 'integrity_binding_sha256': plan['binding_sha256'],
            'groups': sorted(groups, key=lambda x:x['id']), 'max_budget': 2}


BASE = ('nominal__intact__no_bias__valid_reference__clean',
        'nominal__intact__no_bias__bad_a__bounded',
        'hidden_shared__intact__bias_a__valid_reference__clean',
        'hidden_shared__flip_primary__bias_a__valid_reference__clean',
        'hidden_partial__flip_secondary__bias_b__valid_reference__bounded',
        'hidden_alias__flip_primary__bias_global__valid_reference__bounded',
        'hidden_shared__covert_primary__bias_a__valid_reference__clean',
        'nominal__covert_primary__no_bias__valid_reference__bounded')
ATTACKS = (
    ('double_contrast', BASE[0], ('contrast_d', 'contrast_v')),
    ('double_marker', BASE[3], ('marker_d', 'marker_v')),
    ('overlapping_double', BASE[2], ('cross_d', 'marker_d')),
    ('all_four', BASE[0], ('contrast_d', 'contrast_v', 'marker_d', 'marker_v')),
)
# The overlapping double has cost 3 and is an explicit over-budget stress.
# Add a mixed covered injection for two cost-one groups.
ATTACKS += (('mixed_double', BASE[1], ('marker_d', 'contrast_v')),)


def build(seed, per_size):
    worlds, answers, _ = e058.e057.e056.e055.module.build(seed, per_size)
    rng = random.Random(seed+59); cases=[]; outcomes={}; references={}
    for w in worlds:
        cid=w['id']; c=w['contract']; d=e058.design_for(c); p=e058.policies(d)['contrast_optimal']
        plan=run(prepare,c,d,p); envelope=envelope_for(plan)
        cases.append({'id':cid,'size':w['size'],'contract':c,'design':d,'policy':p,'envelope':envelope})
        truth=answers[cid]; data, labels=e058.potential(c,d,truth,rng)
        groups={g['id']:g for g in envelope['groups']}; entries={}; refs={}
        def store(name, orig, faults=(), outside=False, injected=None):
            entries[name]=data[orig] if injected is None else injected
            lab=labels[orig]; cost=sum(groups[g]['cost'] for g in faults)
            refs[name]={'actual':[lab[k] for k in ('topology_id','channel_id','bias_id','reference_id')],
                        'failed_group_ids':list(faults),'injected_failure_cost':cost,'outside_base_assumptions':outside,
                        'within_budget':not outside and cost<=envelope['max_budget']}
        for name in BASE:store(name,name)
        for name,orig in (('forged_contrasts','forged_contrasts'),('masked_contrasts','masked_contrasts')):
            # E-058 stress only changes selected contrasts. Group scope is
            # conservatively both discovery and validation contrasts.
            store(name,orig,('contrast_d','contrast_v'))
        for name,orig,faults in ATTACKS:
            affected={t for g in faults for t in groups[g]['targets']}
            values={key:y^(key.split(':')[-1] in affected and key.split(':')[0] in ('provenance','contrast'))
                    for key,y in data[orig].items()}
            store(name,orig,faults,injected=values)
        store('point_overflow','point_overflow',outside=True)
        outcomes[cid]=entries;references[cid]={'observable_truth':truth,'scenarios':refs}
    return cases,outcomes,references


def main():
    for split,seed,n in (('calibration',10592027,3),('test',20592027,6)):
        for name,obj in zip(('cases','outcomes','references'),build(seed,n)):
            (ROOT/f'{name}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')


if __name__=='__main__':main()
