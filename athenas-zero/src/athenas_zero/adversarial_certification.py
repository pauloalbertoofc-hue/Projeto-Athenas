"""E-059: conditional certificates with explicit simultaneous premise-failure budgets."""
from __future__ import annotations
from itertools import combinations
from copy import deepcopy

from .provenance_integrity import _prepare as integrity_prepare, _prediction, GUARDS as OLD_GUARDS, NOMINAL, INTACT
from .dependency_audit import _reference_variant
from .reference_audit import _sealed, prepare as reference_prepare, assess as reference_assess, VALID
from .shared_bias_controls import NULL
from .portuguese import _digest
from .provenance import valid_id, valid_sha

GUARDS = OLD_GUARDS + ('premise_groups_complete_verified', 'failure_budget_verified', 'robust_certificate_promoted')
PROPERTIES = ('hidden_dependency', 'channel_compromise', 'shared_bias', 'reference_corruption')


def _prepare(contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin):
    prior, base, points, tops, channels, contrasts, caps = integrity_prepare(
        contract, contract_pin, design, design_pin, policy, policy_pin)
    if policy['mode'] != 'contrast_optimal':
        raise ValueError('E-059 requires open channels and prospectively optimal contrasts')
    _sealed(envelope, envelope_pin, {'schema', 'kind', 'integrity_binding_sha256', 'groups', 'max_budget'},
            'adversarial_premise_envelope')
    if envelope['integrity_binding_sha256'] != prior['binding_sha256']:
        raise ValueError('E-059 envelope bound to another schedule')
    schedule = prior['binding']['schedule']
    allowed = {e['target'] for e in schedule if e['kind'] in ('provenance', 'contrast')}
    groups = {}; footprints = set()
    if not isinstance(envelope['groups'], list) or not 1 <= len(envelope['groups']) <= 8:
        raise ValueError('E-059 requires 1–8 premise groups')
    for g in envelope['groups']:
        if (not isinstance(g, dict) or set(g) != {'id', 'targets', 'cost'} or not valid_id(g['id'])
                or g['id'] in groups or type(g['cost']) is not int or not 1 <= g['cost'] <= 4
                or not isinstance(g['targets'], list) or not g['targets']
                or any(not valid_id(t) or t not in allowed for t in g['targets'])
                or g['targets'] != sorted(set(g['targets'])) or tuple(g['targets']) in footprints):
            raise ValueError('Invalid E-059 premise group')
        groups[g['id']] = g; footprints.add(tuple(g['targets']))
    budget = envelope['max_budget']
    if type(budget) is not int or not 0 <= budget <= sum(g['cost'] for g in groups.values()):
        raise ValueError('Invalid E-059 failure budget')
    # All subsets are enumerated, including above the bound, to expose the exact
    # minimum cost for a countermodel in this finite fault catalog.
    subsets = sorted((sum(groups[i]['cost'] for i in ids), ids,
                      frozenset(t for i in ids for t in groups[i]['targets']))
                     for n in range(len(groups)+1) for ids in combinations(sorted(groups), n))
    binding = {'schema': 1, 'kind': 'adversarial_certification_binding',
               'contract_sha256': contract_pin, 'design_sha256': design_pin, 'policy_sha256': policy_pin,
               'integrity_binding_sha256': prior['binding_sha256'], 'envelope_sha256': envelope_pin,
               'schedule': schedule}
    plan = {'scope': 'experimental_advisory_adversarial_certification_only', 'binding': binding,
            'binding_sha256': _digest(binding), 'max_failure_budget': budget,
            'total_experimental_cost': prior['total_cost'], 'contrast_cost': prior['contrast_cost'],
            'failure_subset_count': len(subsets), 'total_catalog_failure_cost': sum(g['cost'] for g in groups.values()),
            'uncovered_marker_contrast_targets': sorted(allowed - set().union(*footprints)),
            'properties': list(PROPERTIES), **dict.fromkeys(GUARDS, False)}
    return plan, base, points, tops, channels, contrasts, caps, subsets


def prepare(contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin):
    return _prepare(contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin)[0]


def _minimum_failure(mismatches, caps, subsets):
    """Find a minimum-cost subset whose erased targets leave each lane in bounds."""
    for cost, ids, erased in subsets:
        residual = {lane: sorted(targets - erased) for lane, targets in mismatches.items()}
        if all(len(residual[lane]) <= cap for lane, cap in caps.items()):
            return {'cost': cost, 'failed_group_ids': list(ids),
                    'residual_discrepancies': [{'phase': p, 'mechanism': m, 'targets': residual[p, m], 'cap': k}
                                               for (p, m), k in caps.items()]}
    return None


def _property_values(q):
    return (q[0] != NOMINAL, q[1] != INTACT, q[2] != NULL, q[3] != VALID)


def assess(contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin,
           transcript, transcript_pin):
    plan, base, points, tops, channels, contrasts, caps, subsets = _prepare(
        contract, contract_pin, design, design_pin, policy, policy_pin, envelope, envelope_pin)
    schedule = plan['binding']['schedule']
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'binding_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['binding_sha256'] != plan['binding_sha256']
            or not isinstance(transcript['observations'], list) or len(transcript['observations']) > len(schedule)
            or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound E-059 transcript')
    obs = []; markers = {lane: [] for lane in caps}; spent = 0
    for o, e in zip(transcript['observations'], schedule):
        if (not isinstance(o, dict) or set(o) != {'measurement_id', 'observed'}
                or o['measurement_id'] != e['id'] or type(o['observed']) is not int or o['observed'] not in (0, 1)):
            raise ValueError('E-059 observations must be the exact committed prefix')
        spent += e['cost']
        if e['kind'] in ('provenance', 'contrast'):
            markers[e['phase'], e['source']].append((e['target'], o['observed']))
        else:
            obs.append({'measurement_id': base['binding']['schedule'][len(obs)]['id'], 'observed': o['observed']})
    rows = []; candidates = []
    for tid, top in sorted(tops.items()):
        audit = None
        for cid, channel in sorted(channels.items()):
            mismatch = {lane: {t for t, y in events if y != _prediction(top, channel, t, contrasts.get(t))}
                        for lane, events in markers.items()}
            minimum = _minimum_failure(mismatch, caps, subsets)
            pairs = []; values = None
            if minimum is not None:
                if audit is None:
                    rd, rp, pol, pp = _reference_variant(design['dependency_design']['reference_design'], top)
                    vp = reference_prepare(contract, contract_pin, rd, rp, pol, pp)
                    if vp['binding']['schedule'] != base['binding']['schedule']:
                        raise ValueError('E-059 counterfactual schedule changed')
                    bt = {'schema': 1, 'binding_sha256': vp['binding_sha256'], 'observations': obs}
                    audit = reference_assess(contract, contract_pin, rd, rp, pol, pp, bt, _digest(bt))
                pairs = [r for r in audit['pairs'] if r['compatible']]
                if pairs:
                    values = audit['conditional_observable_consensus']
                    for r in pairs:
                        candidates.append((minimum['cost'], (tid, cid, r['bias_id'], r['reference_id']), minimum, r, values))
            rows.append({'topology_id': tid, 'channel_id': cid, 'minimum_failure': minimum,
                         'compatible_base_pairs': pairs, 'conditional_observable_consensus': values})
    candidates.sort(key=lambda x: (x[0], x[1]))
    complete = len(transcript['observations']) == len(schedule)
    costs = []
    for i, key in enumerate(PROPERTIES):
        minima = {}
        for truth in (False, True):
            candidate = next((x for x in candidates if _property_values(x[1])[i] == truth), None)
            minima[str(truth).lower()] = None if candidate is None else {
                'cost': candidate[0], 'quadruple': list(candidate[1]), 'failed_group_ids': candidate[2]['failed_group_ids'],
                'observable_truth_witness': candidate[3]['observable_truth_witness']}
        costs.append({'property': key, 'minimum_false': minima['false'], 'minimum_true': minima['true']})
    frontier = []
    for budget in range(envelope['max_budget'] + 1):
        eligible = [x for x in candidates if x[0] <= budget]
        bounds = {}
        for i, key in enumerate(PROPERTIES):
            values = {_property_values(x[1])[i] for x in eligible}
            bounds[key] = ('await_measurements' if not complete else 'no_compatible_model' if not values
                           else 'ambiguous' if len(values) == 2 else 'certified_true' if True in values else 'certified_false')
        consensus = {p: None for p in points}
        if complete and eligible:
            for p in points:
                poss = set()
                for x in eligible:
                    y = x[4][p]; poss.update((0, 1) if y is None else (y,))
                if len(poss) == 1:
                    consensus[p] = next(iter(poss))
        frontier.append({'failure_budget': budget, 'compatible_quadruple_count': len(eligible),
                         'compatible_joint_state_count': len({x[1][:2] for x in eligible}),
                         'properties': bounds, 'conditional_observable_consensus': consensus})
    final = frontier[-1]; ncert = sum(v.startswith('certified_') for v in final['properties'].values())
    status = ('await_measurements' if not complete else 'no_compatible_model' if not final['compatible_quadruple_count']
              else 'conditional_certificates' if ncert else 'abstain_all_properties')
    pins = {'binding_sha256': plan['binding_sha256'], 'transcript_sha256': transcript_pin,
            'envelope_sha256': envelope_pin}
    return {'scope': plan['scope'], **pins, 'plan': plan, 'status': status, 'complete': complete,
            'next_observation': None if complete else deepcopy(schedule[len(transcript['observations'])]),
            'spent': spent, 'observation_count': len(transcript['observations']), 'states': rows,
            'property_minimum_witnesses': costs, 'budget_frontier': frontier,
            'terminal_certification_sha256': _digest({'schema': 1, **pins, 'states': rows, 'minima': costs,
                                                     'frontier': frontier}) if complete else None,
            **dict.fromkeys(GUARDS, False)}
