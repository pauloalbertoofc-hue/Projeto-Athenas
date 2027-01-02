"""E-062: exact conditional countermodel margins on a fixed E-061 transcript."""
from __future__ import annotations

from copy import deepcopy
from .structural_robustness import _prepare as structural_prepare, _feasible, _summary
from .structural_robustness import GUARDS as OLD_GUARDS
from .adversarial_design import SOURCE
from .adversarial_certification import PROPERTIES, _property_values
from .dependency_audit import _reference_variant
from .reference_audit import _sealed, prepare as reference_prepare, assess as reference_assess
from .portuguese import _digest
from .provenance import valid_sha

GUARDS = OLD_GUARDS + ('sensitivity_horizon_verified', 'selective_certificate_promoted')
SCOPE = 'experimental_advisory_failure_sensitivity_only'


def _prepare(contract, contract_pin, design, design_pin, policy, policy_pin,
             envelope, envelope_pin, extension, extension_pin, catalog, catalog_pin,
             strategy, strategy_pin, sensitivity, sensitivity_pin):
    prior, base, points, tops, channels, caps, ids, signatures, _ = structural_prepare(
        contract, contract_pin, design, design_pin, policy, policy_pin, envelope,
        envelope_pin, extension, extension_pin, catalog, catalog_pin, strategy, strategy_pin)
    _sealed(sensitivity, sensitivity_pin, {'schema', 'kind', 'structural_binding_sha256',
             'horizon', 'guard_budget'}, 'failure_sensitivity_policy')
    nominal = prior['failure_budget']
    horizon, guard = sensitivity['horizon'], sensitivity['guard_budget']
    if (sensitivity['structural_binding_sha256'] != prior['binding_sha256']
            or type(horizon) is not int or type(guard) is not int
            or not nominal <= guard <= horizon <= 6):
        raise ValueError('Invalid or unbound E-062 sensitivity policy')
    if set(strategy['structure_ids']) != {s['id'] for s in catalog['structures']}:
        raise ValueError('E-062 requires all declared structures')
    groups = {g['id']: (g['cost'], set(g['targets'])) for g in envelope['groups']}
    groups.update({g['id']: (g['cost'], set()) for g in extension['groups']})
    for a in extension['candidates']:
        for gid in a['group_ids']:
            groups[gid][1].add(a['id'])
    index = {p: i for i, p in enumerate(ids)}
    feasible = {}
    for s in sorted(catalog['structures'], key=lambda x: x['id']):
        gs = {**groups, **{g['id']: (g['cost'], set(g['targets'])) for g in s['added_groups']}}
        feasible[s['id']] = _feasible(gs, index, horizon)
    binding = {'schema': 1, 'kind': 'failure_sensitivity_binding',
               'structural_binding_sha256': prior['binding_sha256'],
               'sensitivity_sha256': sensitivity_pin, 'schedule': deepcopy(prior['binding']['schedule'])}
    plan = {'scope': SCOPE, 'binding': binding, 'binding_sha256': _digest(binding),
            'nominal_budget': nominal, 'guard_budget': guard, 'horizon': horizon,
            'total_experimental_cost': prior['total_experimental_cost'],
            'additional_acquisition_cost': prior['additional_cost'],
            'feasible_subsets_by_structure': {s: len(v) for s, v in feasible.items()},
            **dict.fromkeys(GUARDS, False)}
    return plan, base, points, tops, channels, caps, ids, signatures, feasible


def prepare(*args):
    return _prepare(*args)[0]


def _minimum(diff, lane_masks, caps, options, ids):
    for cost, picked, erased in options:
        residual = diff & ~erased
        if all((residual & lane_masks[lane]).bit_count() <= k for lane, k in caps.items()):
            return {'cost': cost, 'failed_group_ids': list(picked),
                    'residual_discrepancies': [
                        {'phase': p, 'mechanism': m, 'cap': k,
                         'targets': sorted(v for i, v in enumerate(ids)
                                           if residual & lane_masks[p, m] & (1 << i))}
                        for (p, m), k in caps.items()]}
    return None


def _select(baseline, relaxed):
    # Never emit a new certificate when the nominal model set was empty.
    return {p: (v if relaxed[p] == v else 'abstain_fragile')
            if v.startswith('certified_') else
            'abstain_no_nominal_model' if v == 'no_compatible_model' else v
            for p, v in baseline.items()}


def assess(contract, contract_pin, design, design_pin, policy, policy_pin,
           envelope, envelope_pin, extension, extension_pin, catalog, catalog_pin,
           strategy, strategy_pin, sensitivity, sensitivity_pin, transcript, transcript_pin):
    plan, base, points, tops, channels, caps, ids, signatures, feasible = _prepare(
        contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin,
        extension, extension_pin, catalog, catalog_pin, strategy, strategy_pin, sensitivity, sensitivity_pin)
    schedule = plan['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'binding_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['binding_sha256'] != plan['binding']['structural_binding_sha256']
            or not isinstance(transcript['observations'], list)
            or len(transcript['observations']) > len(schedule) or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound E-062 E-061 transcript')
    caps = {**caps, ('validation', SOURCE): 0}
    index = {p: i for i, p in enumerate(ids)}
    lane_masks = dict.fromkeys(caps, 0)
    obs = []
    word = observed = spent = 0
    for o, e in zip(transcript['observations'], schedule):
        if (not isinstance(o, dict) or set(o) != {'measurement_id', 'observed'}
                or o['measurement_id'] != e['id'] or type(o['observed']) is not int
                or o['observed'] not in (0, 1)):
            raise ValueError('E-062 observations must be exact committed prefix')
        spent += e['cost']
        if e['kind'] in ('provenance', 'contrast', 'additional'):
            bit = 1 << index[e['target']]
            observed |= bit
            lane_masks[e['phase'], e['source']] |= bit
            if o['observed']:
                word |= bit
        else:
            obs.append({'measurement_id': base['binding']['schedule'][len(obs)]['id'],
                        'observed': o['observed']})
    complete = len(transcript['observations']) == len(schedule)
    candidates = {}
    states = []
    for tid, top in sorted(tops.items()):
        audit = None
        for cid in sorted(channels):
            diff = (word ^ signatures[tid, cid]) & observed
            minima = {s: _minimum(diff, lane_masks, caps, options, ids)
                      for s, options in feasible.items()}
            possible = [(m['cost'], s, m) for s, m in minima.items() if m is not None]
            pairs, values = [], None
            if possible:
                if audit is None:
                    rd, rp, pol, pp = _reference_variant(design['dependency_design']['reference_design'], top)
                    vp = reference_prepare(contract, contract_pin, rd, rp, pol, pp)
                    if vp['binding']['schedule'] != base['binding']['schedule']:
                        raise ValueError('E-062 counterfactual schedule changed')
                    bt = {'schema': 1, 'binding_sha256': vp['binding_sha256'], 'observations': obs}
                    audit = reference_assess(contract, contract_pin, rd, rp, pol, pp, bt, _digest(bt))
                pairs = [p for p in audit['pairs'] if p['compatible']]
                if pairs:
                    values = audit['conditional_observable_consensus']
                    cost, sid, minimum = min(possible, key=lambda x: x[:2])
                    for p in pairs:
                        q = (tid, cid, p['bias_id'], p['reference_id'])
                        candidates[q] = (cost, sid, minimum, values)
            states.append({'topology_id': tid, 'channel_id': cid,
                           'minimum_failure_by_structure': minima, 'compatible_base_pairs': pairs,
                           'conditional_observable_consensus': values})
    frontier = []
    for budget in range(plan['horizon'] + 1):
        eligible = [(q, v[3]) for q, v in candidates.items() if v[0] <= budget]
        frontier.append({'failure_budget': budget, **_summary(eligible, points, complete)})
    nominal = plan['nominal_budget']
    baseline = frontier[nominal]['properties']
    for level in frontier:
        level['selective_properties'] = (_select(baseline, level['properties'])
                                         if level['failure_budget'] >= nominal else None)
    margins = {}
    for i, p in enumerate(PROPERTIES):
        v = baseline[p]
        if not v.startswith('certified_'):
            margins[p] = {'status': v, 'minimum_opposing_cost': None, 'margin': None,
                          'margin_lower_bound': None, 'opposing_witness': None}
            continue
        polarity = v == 'certified_true'
        opposite = [(data[0], q, data[1], data[2]) for q, data in candidates.items()
                    if _property_values(q)[i] != polarity]
        if opposite:
            cost, q, sid, minimum = min(opposite, key=lambda x: x[:3])
            margins[p] = {'status': 'exact_within_horizon', 'minimum_opposing_cost': cost,
                          'margin': cost - nominal, 'margin_lower_bound': cost - nominal,
                          'opposing_witness': {'quadruple': list(q), 'structure_id': sid, **minimum}}
        else:
            margins[p] = {'status': 'right_censored', 'minimum_opposing_cost': None, 'margin': None,
                          'margin_lower_bound': plan['horizon'] - nominal + 1, 'opposing_witness': None}
    selected = frontier[plan['guard_budget']]['selective_properties']
    pins = {'binding_sha256': plan['binding_sha256'], 'transcript_sha256': transcript_pin}
    status = ('await_measurements' if not complete else 'no_nominal_model'
              if not frontier[nominal]['compatible_quadruple_count'] else
              'conditional_selective_certificates' if any(v.startswith('certified_') for v in selected.values())
              else 'abstain_all_properties')
    result = {'scope': SCOPE, **pins, 'plan': plan, 'complete': complete, 'spent': spent,
              'observation_count': len(transcript['observations']),
              'next_observation': None if complete else deepcopy(schedule[len(transcript['observations'])]),
              'states': states, 'budget_frontier': frontier, 'baseline_properties': baseline,
              'property_margins': margins, 'guarded_properties': selected, 'status': status,
              **dict.fromkeys(GUARDS, False)}
    result['terminal_sensitivity_sha256'] = _digest(result) if complete else None
    return result
