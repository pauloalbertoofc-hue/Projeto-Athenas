"""E-056 prospective designs, matched potential observations, separated references."""
import importlib.util
import json
from pathlib import Path
import random

from athenas_zero.portuguese import _digest
from athenas_zero.reference_audit import MODES
from athenas_zero.shared_bias_controls import prepare

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('e055_corpus', ROOT.parent/'shared_bias_controls_v1'/'build_corpus.py')
e055 = importlib.util.module_from_spec(spec); spec.loader.exec_module(e055)
PHASES = ('discovery', 'validation')


def design_for(c):
    bd = e055.make_design(c)
    bp = {'schema': 1, 'kind': 'shared_bias_control_policy', 'design_sha256': _digest(bd), 'mode': 'discriminant_optimal'}
    plan = prepare(c, _digest(c), bd, _digest(bd), bp, _digest(bp))
    selected = plan['selected_control_ids']
    catalog = {b['id']: b['control_flips'] for b in bd['profiles']}
    refs = [{'id': 'valid_reference', 'control_flips': []}]
    for name in ('a', 'b', 'global', 'weak'):
        refs.append({'id': 'bad_'+name, 'control_flips': catalog['bias_'+name]})
    cap = int(len(c['features']) > 2)
    checks = []
    for role in ('shared', 'diverse'):
        for target in selected:
            checks.append({'id': role+'_'+target, 'target': target, 'mechanism': role+'_mechanism',
                           'role': role, 'cost': 1,
                           'bias_profiles': sorted(b for b, flips in catalog.items() if target in flips)
                           if role == 'shared' else []})
    return {'schema': 1, 'kind': 'reference_audit_design', 'contract_sha256': _digest(c),
            'base_design': bd, 'base_policy': bp, 'reference_profiles': refs,
            'mechanisms': [{'id': role+'_mechanism', 'max_errors': {p: cap for p in PHASES}}
                           for role in ('shared', 'diverse')],
            'checks': checks, 'check_budget': len(selected)}


def policies(d):
    return {mode: {'schema': 1, 'kind': 'reference_audit_policy', 'design_sha256': _digest(d), 'mode': mode}
            for mode in MODES}


def potential(c, d, truth, rng):
    bd = d['base_design']
    profiles = {p['id']: p for p in bd['profiles']}
    refs = {p['id']: set(p['control_flips']) for p in d['reference_profiles']}
    ctrl = {p['id']: p for p in bd['controls']}
    caps = {(p,s['id']): s['max_errors'][p] for s in bd['sources']+d['mechanisms'] for p in PHASES}
    events = []
    for p in c['points']:
        if p['role'] != 'reserved':
            for s in bd['sources']:
                events.append((f"point:{s['id']}:{p['id']}", p['role'], s['id'], 'point', p['id']))
    for t, r in ctrl.items():
        events.append((f"control:{r['source']}:{t}", r['phase'], r['source'], 'control', t))
    checks = {a['id']: a for a in d['checks']}
    for t, a in checks.items():
        events.append((f"verification:{a['mechanism']}:{t}", ctrl[a['target']]['phase'], a['mechanism'], 'verification', t))
    events.sort(); out = {}; labels = {}

    def produce(name, b, ref, noise=False, stress=None):
        local = set()
        if noise:
            for lane, cap in caps.items():
                # Draw from all potential measurements before any policy is run.
                eligible = [e[0] for e in events if e[1:3] == lane]
                local.update(rng.sample(eligible, min(cap, len(eligible))))
        if stress == 'point_overflow':
            pts = sorted(p['id'] for p in c['points'] if p['role'] == 'discovery')
            local.update('point:s0:'+p for p in pts[:caps['discovery','s0']+1])
        p = profiles[b]; corrupt = refs[ref]; flip = set(p['control_flips']); point_flip = set(p['point_flips'])
        values = {}
        for key, _, _, kind, t in events:
            if kind == 'point':
                y = truth[t] ^ int(t in point_flip)
            elif kind == 'control':
                y = ctrl[t]['expected'] ^ int(t in corrupt) ^ int(t in flip)
            else:
                a = checks[t]; target = a['target']
                exposed = b in a['bias_profiles']
                if stress == 'hidden_dependency' and a['role'] == 'diverse':
                    exposed = target in flip
                y = ctrl[target]['expected'] ^ int(target in corrupt) ^ int(exposed)
            values[key] = y ^ int(key in local)
        out[name] = values
        labels[name] = {'bias_id': b, 'reference_id': ref, 'local_error_events': sorted(local),
                        'within_model': stress is None, 'stress': stress}

    for b, ref in [('no_bias','valid_reference'), ('bias_a','valid_reference'), ('bias_b','valid_reference'),
                   ('bias_unanchored','valid_reference'), ('no_bias','bad_a'), ('no_bias','bad_b'),
                   ('no_bias','bad_global'), ('no_bias','bad_weak'), ('bias_a','bad_a'), ('bias_b','bad_a')]:
        for noisy in (False, True):
            produce(b+'__'+ref+('__bounded' if noisy else '__clean'), b, ref, noisy)
    produce('hidden_dependency', 'bias_a', 'valid_reference', stress='hidden_dependency')
    produce('point_overflow', 'no_bias', 'valid_reference', stress='point_overflow')
    return out, labels


def main():
    for split, seed, n in [('calibration',8562027,4), ('test',9562027,8)]:
        worlds, answers, _ = e055.module.build(seed, n)
        cases = []; outcomes = {}; references = {}; rng = random.Random(seed+806)
        for world in worlds:
            c = world['contract']; cid = world['id']; d = design_for(c); truth = answers[cid]
            assert set(truth) == {p['id'] for p in c['points'] if p['role'] != 'reserved'}
            cases.append({'id': cid, 'size': world['size'], 'contract': c, 'design': d, 'policies': policies(d)})
            outcomes[cid], labels = potential(c, d, truth, rng)
            references[cid] = {'observable_truth': truth, 'scenarios': labels}
        for name, obj in [('cases',cases), ('outcomes',outcomes), ('references',references)]:
            (ROOT/f'{name}_{split}.json').write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')


if __name__ == '__main__':
    main()
