"""E-043: separate bounded discovery and validation with a committed full proposal."""
from __future__ import annotations

from .induction import read_contract, read_observations, compile_candidates
from .portuguese import _digest
from .provenance import valid_id, valid_sha
from .robust_validation import read_design, coverage, _RobustPlanner


def read_policy(policy, pin, contract_pin):
    if (not valid_sha(pin) or not isinstance(policy, dict)
            or set(policy) != {'schema', 'kind', 'contract_sha256', 'max_discovery_errors'}
            or type(policy['schema']) is not int or policy['schema'] != 1
            or policy['kind'] != 'bounded_discovery' or policy['contract_sha256'] != contract_pin
            or type(policy['max_discovery_errors']) is not int or not 0 <= policy['max_discovery_errors'] <= 2
            or _digest(policy) != pin):
        raise ValueError('Invalid or unbound discovery policy')
    return policy['max_discovery_errors']


def propose(contract, contract_pin, discovery, discovery_pin, policy, policy_pin):
    fs, points, bases = read_contract(contract, contract_pin)
    limit = read_policy(policy, policy_pin, contract_pin)
    obs, _ = read_observations(discovery, discovery_pin, contract_pin, points, 'discovery', complete=True)
    # Generate every deduplicated table before any discovery filtering.
    grammar = compile_candidates(fs, points, bases, {}, contract['max_degree'], contract['max_terms'], 'structured')
    candidates = []
    for c in grammar:
        discrepancies = sum(c['predictions'][p] != y for p, y in obs.items())
        if discrepancies <= limit:
            candidates.append({**c, 'discovery_discrepancies': discrepancies})
    proposal = {'schema': 1, 'kind': 'robust_correction_proposal', 'contract_sha256': contract_pin,
                'discovery_sha256': discovery_pin, 'discovery_policy_sha256': policy_pin,
                'max_discovery_errors': limit, 'grammar_candidate_count': len(grammar),
                'validation_point_ids': sorted(p for p, v in points.items() if v['role'] == 'validation'),
                'reserved_point_ids': sorted(p for p, v in points.items() if v['role'] == 'reserved'),
                'candidates': candidates}
    return {'scope': 'experimental_advisory_robust_hypothesis_proposal_only',
            'status': 'proposal_ready' if candidates else 'no_candidate_after_discovery',
            'proposal': proposal, 'proposal_sha256': _digest(proposal), 'discovery_count': len(obs),
            'grammar_candidate_count': len(grammar), 'candidate_count': len(candidates),
            'excluded_by_discovery_count': len(grammar)-len(candidates),
            'discovery_discrepancy_histogram': {str(i): sum(c['discovery_discrepancies'] == i for c in candidates)
                                                for i in range(limit+1)},
            'validation_outcomes_used': False, 'reserved_outcomes_used': False,
            'discovery_error_bound_verified': False, 'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}


def plan(contract, contract_pin, discovery, discovery_pin, policy, policy_pin, proposal, proposal_pin,
         design, design_pin, transcript, transcript_pin):
    rebuilt = propose(contract, contract_pin, discovery, discovery_pin, policy, policy_pin)
    if (not valid_sha(proposal_pin) or not isinstance(proposal, dict)
            or proposal != rebuilt['proposal'] or proposal_pin != rebuilt['proposal_sha256']
            or _digest(proposal) != proposal_pin):
        raise ValueError('Joint validation requires complete bounded-discovery E-043 proposal')
    external = read_design(design, design_pin, contract_pin, proposal_pin, proposal['validation_point_ids'])
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'design_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['design_sha256'] != design_pin or not isinstance(transcript['observations'], list)
            or len(transcript['observations']) > len(design['costs']) or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound robust validation transcript')
    candidates = proposal['candidates']
    engine = _RobustPlanner(candidates, external, design['costs'], design['max_errors'])
    # Start validation discrepancies from zero. Discovery tolerance is not transferred.
    state, remaining, balance = engine.full, engine.remaining, design['budget']
    strategy = design['strategy']
    steps = []
    for obs in transcript['observations']:
        if (not isinstance(obs, dict) or set(obs) != {'point', 'observed'} or not valid_id(obs['point'])
                or type(obs['observed']) is not int or obs['observed'] not in (0, 1)):
            raise ValueError('Invalid robust validation observation')
        i = engine.choose(state, remaining, balance, strategy)
        if i is None or obs['point'] != engine.ids[i]:
            raise ValueError('Observation violates committed robust policy or terminal state')
        state = engine.transition(state, i, obs['observed'])
        remaining ^= 1 << i
        balance -= engine.costs[i]
        k, e = engine.counts(state)
        steps.append({'point': obs['point'], 'observed': obs['observed'], 'cost': engine.costs[i],
                      'known_remaining': k, 'outside_remaining': e})
    mask = engine.alive(state)
    known = [c for j, c in enumerate(candidates) if mask & (1 << j)]
    outside = [name for j, name in enumerate(engine.external_ids) if mask & (1 << (len(candidates)+j))]
    k, e = len(known), len(outside)
    pending = [p for j, p in enumerate(engine.ids) if remaining & (1 << j)]
    i = engine.choose(state, remaining, balance, strategy)
    status = ('request_observation' if i is not None else 'no_compatible_alternative' if not (k or e)
              else 'validation_complete' if not pending else 'budget_exhausted')
    rec = None
    if i is not None:
        branches = []
        for y in (0, 1):
            bk, be = engine.counts(engine.transition(state, i, y))
            branches.append({'observed': y, 'known_remaining': bk, 'outside_remaining': be,
                             'coverage': coverage(bk, be)})
        rec = {'point': engine.ids[i], 'cost': engine.costs[i], 'branches': branches}
    # Derive all discrepancy counts from actual observations, even discarded alternatives.
    obs = {step['point']: step['observed'] for step in steps}
    discrepancies = lambda table: sum(table[p] is not None and table[p] != y for p, y in obs.items())
    consensus = {}
    for p in proposal['reserved_point_ids']:
        ys = {c['predictions'][p] for c in known}
        consensus[p] = next(iter(ys)) if not outside and len(ys) == 1 else None
    singleton = k == 1 and not e
    optimum = list(engine.optimum(state, remaining, balance)) if strategy == 'minimax' else None
    engine.optimum.cache_clear()
    return {'scope': 'experimental_advisory_separate_phase_validation_only', 'status': status, 'coverage': coverage(k, e),
            'contract_sha256': contract_pin, 'discovery_sha256': discovery_pin, 'proposal_sha256': proposal_pin,
            'design_sha256': design_pin, 'transcript_sha256': transcript_pin, 'strategy': strategy,
            'budget': design['budget'], 'spent': design['budget']-balance, 'balance': balance,
            'discovery_policy_sha256': policy_pin, 'max_discovery_errors': proposal['max_discovery_errors'],
            'max_validation_errors': design['max_errors'], 'known_candidate_count': len(candidates),
            'grammar_candidate_count': proposal['grammar_candidate_count'],
            'discovery_discrepancies': {c['id']: c['discovery_discrepancies'] for c in candidates},
            'outside_pattern_count': len(external), 'known_survivor_ids': [c['id'] for c in known],
            'outside_survivor_ids': outside, 'known_survivor_count': k, 'outside_survivor_count': e,
            'validation_discrepancies': {c['id']: discrepancies(c['predictions']) for c in candidates},
            'outside_discrepancies': {name: discrepancies(table) for name, table in sorted(external.items())},
            'pending_validation_point_ids': pending, 'steps': steps, 'next_observation': rec,
            'minimax_worst_terminal_score': optimum, 'validation_complete': not pending,
            'singleton_under_envelope': singleton, 'external_guard_declared': bool(external),
            'guarded_singleton_under_envelope': singleton and bool(external),
            'unique_supported_conditionally': singleton and bool(external) and not pending,
            'reserved_consensus_predictions': consensus, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'policy_chronology_verified': False,
            'validation_independence_verified': False, 'discovery_error_bound_verified': False, 'validation_error_bound_verified': False,
            'joint_error_budget_pooled': False,
            'outside_coverage_verified': False, 'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}
