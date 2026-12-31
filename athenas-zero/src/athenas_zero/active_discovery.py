"""E-044: prospective bounded discovery, then independently bounded validation."""
from __future__ import annotations

from .induction import read_contract, compile_candidates
from .portuguese import _digest
from .provenance import valid_id, valid_sha
from .robust_validation import _RobustPlanner, read_design, coverage


def read_discovery_design(design, pin, contract_pin, discovery_ids):
    keys = {'schema', 'kind', 'contract_sha256', 'strategy', 'budget', 'costs', 'max_errors'}
    if (not valid_sha(pin) or not isinstance(design, dict) or set(design) != keys
            or type(design['schema']) is not int or design['schema'] != 1
            or design['kind'] != 'active_discovery_design'
            or design['contract_sha256'] != contract_pin
            or design['strategy'] not in ('fixed', 'minimax')
            or type(design['budget']) is not int or not 0 <= design['budget'] <= 40
            or type(design['max_errors']) is not int or not 0 <= design['max_errors'] <= 2
            or not 1 <= len(discovery_ids) <= 8
            or not isinstance(design['costs'], dict) or set(design['costs']) != set(discovery_ids)
            or any(type(c) is not int or not 1 <= c <= 5 for c in design['costs'].values())
            or _digest(design) != pin):
        raise ValueError('Invalid or unbound active discovery design')


def _replay(candidates, external, design, design_pin, transcript, transcript_pin):
    """Recompute every prospective choice; each phase starts at discrepancy zero."""
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'design_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['design_sha256'] != design_pin
            or not isinstance(transcript['observations'], list)
            or len(transcript['observations']) > len(design['costs'])
            or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound active transcript')
    engine = _RobustPlanner(candidates, external, design['costs'], design['max_errors'])
    state, remaining, balance = engine.full, engine.remaining, design['budget']
    strategy = design['strategy']
    steps = []
    try:
        for obs in transcript['observations']:
            if (not isinstance(obs, dict) or set(obs) != {'point', 'observed'}
                    or not valid_id(obs['point']) or type(obs['observed']) is not int
                    or obs['observed'] not in (0, 1)):
                raise ValueError('Invalid active observation')
            i = engine.choose(state, remaining, balance, strategy)
            if i is None or obs['point'] != engine.ids[i]:
                raise ValueError('Observation violates committed active policy or terminal state')
            state = engine.transition(state, i, obs['observed'])
            remaining ^= 1 << i
            balance -= engine.costs[i]
            k, e = engine.counts(state)
            steps.append({**obs, 'cost': engine.costs[i], 'known_remaining': k, 'outside_remaining': e})
        mask = engine.alive(state)
        known = [c for j, c in enumerate(candidates) if mask & (1 << j)]
        outside = [name for j, name in enumerate(engine.external_ids) if mask & (1 << (len(candidates)+j))]
        pending = [p for j, p in enumerate(engine.ids) if remaining & (1 << j)]
        i = engine.choose(state, remaining, balance, strategy)
        next_observation = None
        if i is not None:
            branches = []
            for y in (0, 1):
                k, e = engine.counts(engine.transition(state, i, y))
                branches.append({'observed': y, 'known_remaining': k, 'outside_remaining': e})
            next_observation = {'point': engine.ids[i], 'cost': engine.costs[i], 'branches': branches}
        optimum = list(engine.optimum(state, remaining, balance)) if strategy == 'minimax' else None
        obs = {step['point']: step['observed'] for step in steps}
        def discrepancy(table):
            return sum(table[p] is not None and table[p] != y for p, y in obs.items())
        return {'known': known, 'outside': outside, 'pending': pending, 'steps': steps,
                'next_observation': next_observation, 'minimax_worst_terminal_score': optimum,
                'budget': design['budget'], 'spent': design['budget']-balance, 'balance': balance,
                'known_discrepancies': {c['id']: discrepancy(c['predictions']) for c in candidates},
                'outside_discrepancies': {k: discrepancy(v) for k, v in sorted(external.items())}}
    finally:
        engine.optimum.cache_clear()


def plan(contract, contract_pin, design, design_pin, transcript, transcript_pin):
    fs, points, bases = read_contract(contract, contract_pin)
    discovery = sorted(p for p, v in points.items() if v['role'] == 'discovery')
    read_discovery_design(design, design_pin, contract_pin, discovery)
    family = compile_candidates(fs, points, bases, {}, contract['max_degree'], contract['max_terms'], 'structured')
    r = _replay(family, {}, design, design_pin, transcript, transcript_pin)
    known = r.pop('known')
    r.pop('outside')
    pending = r.pop('pending')
    r.pop('outside_discrepancies')
    status = ('request_observation' if r['next_observation'] is not None else
              'no_compatible_hypothesis' if not known else
              'discovery_complete' if not pending else 'budget_exhausted')
    proposal = None
    if r['next_observation'] is None:
        # Commit the entire terminal set, including empty sets. A partial history
        # is explicit: unobserved discovery points are not validation points.
        proposal = {'schema': 1, 'kind': 'active_discovery_proposal', 'contract_sha256': contract_pin,
                    'discovery_design_sha256': design_pin, 'discovery_transcript_sha256': transcript_pin,
                    'max_discovery_errors': design['max_errors'], 'grammar_candidate_count': len(family),
                    'discovery_complete': not pending, 'pending_discovery_point_ids': pending,
                    'validation_point_ids': sorted(p for p, v in points.items() if v['role'] == 'validation'),
                    'reserved_point_ids': sorted(p for p, v in points.items() if v['role'] == 'reserved'),
                    'candidates': [{**c, 'discovery_discrepancies': r['known_discrepancies'][c['id']]} for c in known]}
    return {**r, 'scope': 'experimental_advisory_active_discovery_only', 'status': status,
            'contract_sha256': contract_pin, 'design_sha256': design_pin, 'transcript_sha256': transcript_pin,
            'strategy': design['strategy'], 'max_discovery_errors': design['max_errors'],
            'grammar_candidate_count': len(family), 'candidate_count': len(known),
            'survivor_ids': [c['id'] for c in known], 'pending_discovery_point_ids': pending,
            'discovery_complete': not pending, 'proposal': proposal,
            'proposal_sha256': _digest(proposal) if proposal is not None else None,
            'validation_outcomes_used': False, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'policy_chronology_verified': False,
            'discovery_error_bound_verified': False, 'outside_coverage_verified': False,
            'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}


def plan_validation(contract, contract_pin, discovery_design, discovery_design_pin,
                    discovery_transcript, discovery_transcript_pin, proposal, proposal_pin,
                    design, design_pin, transcript, transcript_pin):
    rebuilt = plan(contract, contract_pin, discovery_design, discovery_design_pin,
                   discovery_transcript, discovery_transcript_pin)
    if (rebuilt['proposal'] is None or not valid_sha(proposal_pin) or not isinstance(proposal, dict)
            or proposal != rebuilt['proposal'] or _digest(proposal) != proposal_pin
            or rebuilt['proposal_sha256'] != proposal_pin):
        raise ValueError('Validation requires full terminal E-044 proposal and replay')
    external = read_design(design, design_pin, contract_pin, proposal_pin, proposal['validation_point_ids'])
    candidates = proposal['candidates']
    r = _replay(candidates, external, design, design_pin, transcript, transcript_pin)
    known, outside, pending = r.pop('known'), r.pop('outside'), r.pop('pending')
    k, e = len(known), len(outside)
    status = ('request_observation' if r['next_observation'] is not None else
              'no_compatible_alternative' if not (k or e) else
              'validation_complete' if not pending else 'budget_exhausted')
    consensus = {}
    for p in proposal['reserved_point_ids']:
        ys = {c['predictions'][p] for c in known}
        consensus[p] = next(iter(ys)) if not outside and len(ys) == 1 else None
    singleton = k == 1 and not e
    return {**r, 'scope': 'experimental_advisory_active_discovery_validation_only', 'status': status,
            'contract_sha256': contract_pin, 'proposal_sha256': proposal_pin, 'design_sha256': design_pin,
            'transcript_sha256': transcript_pin, 'discovery_design_sha256': discovery_design_pin,
            'discovery_transcript_sha256': discovery_transcript_pin,
            'discovery_complete': proposal['discovery_complete'],
            'max_discovery_errors': proposal['max_discovery_errors'], 'max_validation_errors': design['max_errors'],
            'discovery_spent': rebuilt['spent'], 'discovery_balance': rebuilt['balance'],
            'strategy': design['strategy'], 'coverage': coverage(k, e),
            'known_candidate_count': len(candidates), 'outside_pattern_count': len(external),
            'known_survivor_ids': [c['id'] for c in known], 'outside_survivor_ids': outside,
            'known_survivor_count': k, 'outside_survivor_count': e,
            'discovery_discrepancies': {c['id']: c['discovery_discrepancies'] for c in candidates},
            'pending_validation_point_ids': pending, 'validation_complete': not pending,
            'singleton_under_envelope': singleton, 'external_guard_declared': bool(external),
            'guarded_singleton_under_envelope': singleton and bool(external),
            'unique_supported_conditionally': singleton and bool(external) and not pending,
            'reserved_consensus_predictions': consensus, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'policy_chronology_verified': False,
            'validation_independence_verified': False, 'discovery_error_bound_verified': False,
            'validation_error_bound_verified': False, 'joint_error_budget_pooled': False,
            'outside_coverage_verified': False, 'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}
