"""New synthetic worlds with fixed guard policy; labels isolated from replay."""
from pathlib import Path
import importlib.util
import json
from athenas_zero.portuguese import _digest
from athenas_zero.structural_robustness import prepare

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('e061_corpus', ROOT.parent/'structural_robustness_v1'/'build_corpus.py')
e061 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e061)
KEYS = ('contract', 'design', 'policy', 'envelope', 'extension', 'catalog')


def run(fn, *objs):
    return fn(*(v for obj in objs for v in (obj, _digest(obj))))


def build(seed, n):
    cases, outcomes, refs = e061.build(seed, n)
    for c in cases:
        cid = c['id']
        strategy = c.pop('strategies')['full_optimal']
        c['strategy'] = strategy
        prior = run(prepare, *[c[k] for k in KEYS], strategy)
        c['sensitivity'] = {'schema': 1, 'kind': 'failure_sensitivity_policy',
                            'structural_binding_sha256': prior['binding_sha256'],
                            'horizon': 4, 'guard_budget': 3}
        base_scenario = e061.e060.e059.BASE[0]
        rows = outcomes[cid]
        labels = refs[cid]['scenarios']
        # Prefix fixed injections, computed from union of target footprints;
        # overlapping corruptions occur once, not twice.
        groups = {g['id']: (g['cost'], set(g['targets'])) for g in c['envelope']['groups']}
        groups.update({g['id']: (g['cost'], set()) for g in c['extension']['groups']})
        for a in c['extension']['candidates']:
            for gid in a['group_ids']:
                groups[gid][1].add(a['id'])
        shared = next(s for s in c['catalog']['structures'] if s['id'] == 'common')
        groups.update({g['id']: (g['cost'], set(g['targets'])) for g in shared['added_groups']})
        for name, ids in (('common_plus_alt', ('shared_all', 'alt0')),
                          ('common_plus_marker_alt', ('shared_all', 'marker_d', 'alt1'))):
            footprint = set().union(*(groups[g][1] for g in ids))
            rows[name] = {key: int(value) ^ int(key.split(':')[0] in ('provenance','contrast','additional')
                                                and key.split(':')[-1] in footprint)
                          for key, value in rows[base_scenario].items()}
            labels[name] = {**labels[base_scenario], 'actual_structure': 'common',
                            'failed_group_ids': sorted(ids), 'injected_failure_cost': sum(groups[g][0] for g in ids),
                            'within_budget': False, 'outside_base_assumptions': False,
                            'additional_flipped_targets': sorted(p for p in footprint if p.startswith(('alt_', 'ordinary')))}
    return cases, outcomes, refs


if __name__ == '__main__':
    for split, seed, n in (('calibration', 10622027, 2), ('test', 20622027, 4)):
        for key, o in zip(('cases', 'outcomes', 'references'), build(seed, n)):
            (ROOT/f'{key}_{split}.json').write_text(json.dumps(o, sort_keys=True, separators=(',', ':'))+'\n')
