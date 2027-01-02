"""E-056: conditional joint audit of measurement and reference assumptions."""
from __future__ import annotations

from copy import deepcopy
from .countermodel_planning import _transition
from .portuguese import _digest
from .provenance import valid_id, valid_sha
from .shared_bias_controls import _prepare as base_prepare, _ones, PHASES, NULL

VALID = 'valid_reference'
MODES = ('trusted', 'joint', 'shared', 'diverse')


def _sealed(obj, pin, keys, kind):
    if (not valid_sha(pin) or not isinstance(obj, dict) or set(obj) != keys
            or type(obj['schema']) is not int or obj['schema'] != 1
            or obj['kind'] != kind or _digest(obj) != pin):
        raise ValueError('Invalid or unbound E-056 ' + kind)


def _category(bias, reference):
    return ('both' if bias != NULL and reference != VALID else
            'bias_only' if bias != NULL else 'reference_only' if reference != VALID else 'neither')


def _prepare(contract, contract_pin, design, design_pin, policy, policy_pin):
    _sealed(design, design_pin, {'schema', 'kind', 'contract_sha256', 'base_design', 'base_policy',
                               'reference_profiles', 'mechanisms', 'checks', 'check_budget'},
            'reference_audit_design')
    if design['contract_sha256'] != contract_pin:
        raise ValueError('E-056 contract mismatch')
    bd, bp = design['base_design'], design['base_policy']
    base, points, sources, controls, biases, reserved = base_prepare(
        contract, contract_pin, bd, _digest(bd), bp, _digest(bp))
    if bp['mode'] != 'discriminant_optimal':
        raise ValueError('E-056 requires the discriminant E-055 comparator')
    selected = set(base['selected_control_ids'])
    refs = {}
    definitions = set()
    if not isinstance(design['reference_profiles'], list) or not 1 <= len(design['reference_profiles']) <= 8:
        raise ValueError('Invalid E-056 reference catalog')
    for r in design['reference_profiles']:
        if (not isinstance(r, dict) or set(r) != {'id', 'control_flips'}
                or not valid_id(r['id']) or r['id'] in refs or not isinstance(r['control_flips'], list)
                or any(not valid_id(x) or x not in controls for x in r['control_flips'])
                or r['control_flips'] != sorted(set(r['control_flips']))
                or (r['id'] == VALID) != (not r['control_flips'])):
            raise ValueError('Invalid E-056 reference profile')
        sig = tuple(r['control_flips'])
        if sig in definitions:
            raise ValueError('Duplicate E-056 reference profile')
        definitions.add(sig); refs[r['id']] = r
    if VALID not in refs:
        raise ValueError('Missing valid-reference comparator')
    mechanisms = {}
    if not isinstance(design['mechanisms'], list) or not 2 <= len(design['mechanisms']) <= 4:
        raise ValueError('Invalid E-056 mechanisms')
    for m in design['mechanisms']:
        if (not isinstance(m, dict) or set(m) != {'id', 'max_errors'} or not valid_id(m['id'])
                or m['id'] in mechanisms or m['id'] in sources or not isinstance(m['max_errors'], dict)
                or set(m['max_errors']) != set(PHASES)
                or any(type(k) is not int or not 0 <= k <= 2 for k in m['max_errors'].values())):
            raise ValueError('Invalid E-056 mechanism caps')
        mechanisms[m['id']] = m
    checks = {}
    if not isinstance(design['checks'], list) or len(design['checks']) > 32:
        raise ValueError('Invalid E-056 checks')
    for a in design['checks']:
        if (not isinstance(a, dict) or set(a) != {'id', 'target', 'mechanism', 'bias_profiles', 'role', 'cost'}
                or not valid_id(a['id']) or a['id'] in checks or a['id'] in controls or any(a['id'] == p['id'] for p in contract['points'])
                or not valid_id(a['target']) or a['target'] not in selected
                or not valid_id(a['mechanism']) or a['mechanism'] not in mechanisms
                or not isinstance(a['bias_profiles'], list)
                or any(not valid_id(b) or b not in biases or b == NULL for b in a['bias_profiles'])
                or a['bias_profiles'] != sorted(set(a['bias_profiles']))
                or a['role'] not in ('shared', 'diverse')
                or type(a['cost']) is not int or not 1 <= a['cost'] <= 5):
            raise ValueError('Invalid E-056 verification check')
        checks[a['id']] = a
    costs = {}
    for role in ('shared', 'diverse'):
        rows = [a for a in checks.values() if a['role'] == role]
        if sorted(a['target'] for a in rows) != sorted(selected):
            raise ValueError('Each E-056 policy must check every selected control exactly once')
        costs[role] = sum(a['cost'] for a in rows)
    if (type(design['check_budget']) is not int or not 0 <= design['check_budget'] <= 80
            or costs['shared'] != costs['diverse'] or costs['shared'] > design['check_budget']):
        raise ValueError('E-056 comparison not equal-cost or affordable')
    _sealed(policy, policy_pin, {'schema', 'kind', 'design_sha256', 'mode'}, 'reference_audit_policy')
    if policy['design_sha256'] != design_pin or policy['mode'] not in MODES:
        raise ValueError('Invalid E-056 policy')
    mode = policy['mode']; schedule = []
    for phase in PHASES:
        for row in base['binding']['schedule']:
            if row['phase'] == phase:
                schedule.append({**row, 'id': f'm{len(schedule):03d}'})
        for a in sorted(checks.values(), key=lambda a: a['id']):
            if a['role'] == mode and controls[a['target']]['phase'] == phase:
                schedule.append({'id': f'm{len(schedule):03d}', 'phase': phase, 'source': a['mechanism'],
                                 'kind': 'verification', 'target': a['id'], 'cost': a['cost']})
    binding = {'schema': 1, 'kind': 'reference_audit_binding', 'contract_sha256': contract_pin,
               'design_sha256': design_pin, 'policy_sha256': policy_pin,
               'base_binding_sha256': base['binding_sha256'], 'schedule': schedule}
    plan = {'scope': 'experimental_advisory_reference_audit_only', 'binding': binding,
            'binding_sha256': _digest(binding), 'mode': mode,
            'verification_cost': sum(r['cost'] for r in schedule if r['kind'] == 'verification'),
            'total_cost': sum(r['cost'] for r in schedule),
            'assumed_reference_profile_ids': [VALID] if mode == 'trusted' else sorted(refs),
            'independence_verified': False, 'control_truth_verified': False,
            'policy_chronology_verified': False, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'scientific_acceptance': False, 'new_hypothesis_promoted': False}
    return plan, points, sources, controls, biases, refs, mechanisms, checks, reserved


def prepare(contract, contract_pin, design, design_pin, policy, policy_pin):
    return _prepare(contract, contract_pin, design, design_pin, policy, policy_pin)[0]


def assess(contract, contract_pin, design, design_pin, policy, policy_pin, transcript, transcript_pin):
    plan, points, sources, controls, biases, refs, mechanisms, checks, reserved = _prepare(
        contract, contract_pin, design, design_pin, policy, policy_pin)
    schedule = plan['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'binding_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['binding_sha256'] != plan['binding_sha256']
            or not isinstance(transcript['observations'], list) or len(transcript['observations']) > len(schedule)
            or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound E-056 transcript')
    ids = tuple(sorted(points)); n = len(ids); universe = (1 << (1 << n)) - 1
    ones = {p: _ones(n, i) for i, p in enumerate(ids)}
    lanes = {(p, s): sources[s]['max_errors'][p] for p in PHASES for s in sorted(sources)}
    verify_caps = {(p, m): mechanisms[m]['max_errors'][p] for p in PHASES for m in sorted(mechanisms)}
    layers = {lane: (universe,) + (0,) * cap for lane, cap in lanes.items()}
    control_obs = {lane: [] for lane in lanes}; check_obs = {lane: [] for lane in verify_caps}
    spent = 0
    for o, event in zip(transcript['observations'], schedule):
        if (not isinstance(o, dict) or set(o) != {'measurement_id', 'observed'}
                or o['measurement_id'] != event['id'] or type(o['observed']) is not int or o['observed'] not in (0, 1)):
            raise ValueError('E-056 observations must be the exact committed prefix')
        lane = event['phase'], event['source']; target = event['target']; y = o['observed']; spent += event['cost']
        if event['kind'] == 'point':
            layers[lane] = _transition(layers[lane], ones[target] if y else universe ^ ones[target])
        elif event['kind'] == 'control':
            control_obs[lane].append((target, y))
        else:
            check_obs[lane].append((checks[target], y))
    rows = []; possible = {p: set() for p in ids}
    for b, bias in sorted(biases.items()):
        for r in plan['assumed_reference_profile_ids']:
            corrupt = set(refs[r]['control_flips']); flips = set(bias['control_flips'])
            point_flips = set(bias['point_flips']); mask = universe; exact = universe
            for lane, cap in lanes.items():
                diff = sum(y != (controls[t]['expected'] ^ int(t in corrupt) ^ int(t in flips))
                           for t, y in control_obs[lane])
                mask &= sum(layers[lane][:cap-diff+1]) if diff <= cap else 0
                exact &= layers[lane][0] if diff == 0 else 0
            for lane, cap in verify_caps.items():
                diff = sum(y != (controls[a['target']]['expected'] ^ int(a['target'] in corrupt)
                                 ^ int(b in a['bias_profiles'])) for a, y in check_obs[lane])
                if diff > cap:
                    mask = 0
                if diff:
                    exact = 0
            exact &= mask
            witness = None
            if mask:
                w = (mask & -mask).bit_length() - 1
                witness = {p: ((w >> i) & 1) ^ int(p in point_flips) for i, p in enumerate(ids)}
                for p in ids:
                    if mask & ones[p]:
                        possible[p].add(1 ^ int(p in point_flips))
                    if mask & (universe ^ ones[p]):
                        possible[p].add(int(p in point_flips))
            rows.append({'bias_id': b, 'reference_id': r, 'category': _category(b, r),
                         'compatible': bool(mask), 'zero_local_errors_possible': bool(exact),
                         'compatible_observable_assignment_count': mask.bit_count(),
                         'compatible_full_table_count': mask.bit_count() * (1 << reserved),
                         'observable_truth_witness': witness})
    survivors = [r for r in rows if r['compatible']]
    cats = sorted({r['category'] for r in survivors})
    complete = len(transcript['observations']) == len(schedule)
    valid = complete and bool(survivors)
    conclusion = {'conditional_unique_category': cats[0] if valid and len(cats) == 1 else None,
                  'conditional_bias_required': valid and all(r['bias_id'] != NULL for r in survivors),
                  'conditional_reference_corruption_required': valid and all(r['reference_id'] != VALID for r in survivors),
                  'conditional_local_measurement_error_required': valid and not any(r['zero_local_errors_possible'] for r in survivors),
                  'conditional_unique_pair': [survivors[0]['bias_id'], survivors[0]['reference_id']]
                  if valid and len(survivors) == 1 else None}
    pins = {'contract_sha256': contract_pin, 'design_sha256': design_pin, 'policy_sha256': policy_pin,
            'binding_sha256': plan['binding_sha256'], 'transcript_sha256': transcript_pin}
    return {'scope': 'experimental_advisory_reference_audit_only', **pins, 'plan': plan, 'complete': complete,
            'status': ('await_measurements' if not complete else 'no_declared_pair_compatible' if not survivors
                       else 'category_identified_conditionally' if len(cats) == 1 else 'cause_ambiguous'),
            'next_observation': None if complete else deepcopy(schedule[len(transcript['observations'])]),
            'spent': spent, 'observation_count': len(transcript['observations']), 'pairs': rows,
            'compatible_categories': cats, **conclusion,
            'conditional_observable_consensus': {p: next(iter(v)) if len(v) == 1 else None for p, v in possible.items()},
            'conditional_audit_sha256': _digest({'schema': 1, 'kind': 'reference_audit_terminal', **pins,
                                                'pairs': rows, 'conclusion': conclusion}) if complete else None,
            'control_truth_verified': False, 'independence_verified': False, 'error_bounds_verified': False,
            'model_complete_verified': False, 'source_fault_attributed': False, 'stable_target_verified': False,
            'policy_chronology_verified': False, 'reserved_outcomes_used': False, 'observations_acquired': False,
            'prior_membership_decision_changed': False, 'scientific_acceptance': False, 'new_hypothesis_promoted': False}
