"""E-041: replayable, budgeted validation of a frozen E-040 proposal."""
from __future__ import annotations

from fractions import Fraction
from functools import lru_cache
from .induction import propose
from .portuguese import _digest
from .provenance import valid_id, valid_sha

STRATEGIES = ('fixed', 'greedy', 'minimax')


def read_design(design, pin, contract_pin, proposal_pin, points):
    if (not valid_sha(pin) or not isinstance(design, dict)
            or set(design) != {'schema', 'kind', 'contract_sha256', 'proposal_sha256',
                               'strategy', 'budget', 'costs'}
            or type(design['schema']) is not int or design['schema'] != 1
            or design['kind'] != 'budgeted_validation_design'
            or design['contract_sha256'] != contract_pin or design['proposal_sha256'] != proposal_pin
            or design['strategy'] not in STRATEGIES
            or type(design['budget']) is not int or not 0 <= design['budget'] <= 40
            or not 1 <= len(points) <= 8 or not isinstance(design['costs'], dict)
            or set(design['costs']) != set(points)
            or any(type(c) is not int or not 1 <= c <= 5 for c in design['costs'].values())
            or _digest(design) != pin):
        raise ValueError('Invalid or unbound validation design')
    return design['strategy'], design['budget'], design['costs']


class _Planner:
    """One bounded decision problem, represented by bitsets of candidates."""
    def __init__(self, candidates, costs):
        self.ids = tuple(sorted(costs))
        self.costs = tuple(costs[p] for p in self.ids)
        self.ones = tuple(sum(1 << i for i, c in enumerate(candidates)
                              if c['predictions'][p]) for p in self.ids)
        self.full = (1 << len(candidates)) - 1
        self.remaining = (1 << len(self.ids)) - 1
        # Per-instance cache, released with this finite planning problem.
        self.optimum = lru_cache(None)(self._optimum)

    def branches(self, state, i):
        one = state & self.ones[i]
        return state ^ one, one

    def choices(self, state, remaining, balance):
        if not state:
            return []
        return [i for i, cost in enumerate(self.costs)
                if remaining & (1 << i) and cost <= balance]

    def immediate(self, state, i):
        return max(b.bit_count() for b in self.branches(state, i))

    def _optimum(self, state, remaining, balance):
        choices = self.choices(state, remaining, balance)
        if not choices:
            return state.bit_count()
        return min(self.future(state, remaining, balance, i) for i in choices)

    def future(self, state, remaining, balance, i):
        return max(self.optimum(b, remaining ^ (1 << i), balance - self.costs[i])
                   for b in self.branches(state, i))

    def choose(self, state, remaining, balance, strategy):
        choices = self.choices(state, remaining, balance)
        if not choices:
            return None
        def key(i):
            immediate = self.immediate(state, i)
            tie = (immediate, self.costs[i], self.ids[i])
            if strategy == 'fixed':
                return self.costs[i], self.ids[i]
            if strategy == 'greedy':
                return (-Fraction(state.bit_count() - immediate, self.costs[i]), *tie)
            return (self.future(state, remaining, balance, i), *tie)
        return min(choices, key=key)


def plan(contract, contract_pin, discovery, discovery_pin, proposal, proposal_pin,
         design, design_pin, transcript, transcript_pin):
    """Reconstruct and replay the exact policy; never acquire an observation."""
    rebuilt = propose(contract, contract_pin, discovery, discovery_pin, 'structured')
    if (not valid_sha(proposal_pin) or not isinstance(proposal, dict)
            or proposal != rebuilt['proposal'] or proposal_pin != rebuilt['proposal_sha256']
            or _digest(proposal) != proposal_pin):
        raise ValueError('Design requires the complete structured E-040 proposal')
    strategy, budget, costs = read_design(design, design_pin, contract_pin, proposal_pin,
                                          proposal['validation_point_ids'])
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'design_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['design_sha256'] != design_pin or not isinstance(transcript['observations'], list)
            or len(transcript['observations']) > len(costs) or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound validation design transcript')
    candidates = proposal['candidates']
    planner = _Planner(candidates, costs)
    state, remaining, balance = planner.full, planner.remaining, budget
    steps = []
    for obs in transcript['observations']:
        if (not isinstance(obs, dict) or set(obs) != {'point', 'observed'}
                or not valid_id(obs['point'])
                or type(obs['observed']) is not int or obs['observed'] not in (0, 1)):
            raise ValueError('Invalid validation design observation')
        i = planner.choose(state, remaining, balance, strategy)
        if i is None or obs['point'] != planner.ids[i]:
            raise ValueError('Observation violates committed policy or terminal state')
        before = state.bit_count()
        state = planner.branches(state, i)[obs['observed']]
        remaining ^= 1 << i
        balance -= planner.costs[i]
        steps.append({'point': obs['point'], 'observed': obs['observed'], 'cost': planner.costs[i],
                      'before': before, 'after': state.bit_count()})
    survivors = [c for i, c in enumerate(candidates) if state & (1 << i)]
    i = planner.choose(state, remaining, balance, strategy)
    pending = [p for j, p in enumerate(planner.ids) if remaining & (1 << j)]
    if not candidates:
        status = 'no_candidate_after_discovery'
    elif not survivors:
        status = 'all_candidates_refuted'
    elif i is not None:
        status = 'request_observation'
    elif not pending:
        status = 'validation_complete'
    else:
        status = 'budget_exhausted'
    recommendation = None if i is None else {
        'point': planner.ids[i], 'cost': planner.costs[i],
        'branch_survivor_counts': [b.bit_count() for b in planner.branches(state, i)]}
    consensus = {}
    for p in proposal['reserved_point_ids']:
        values = {c['predictions'][p] for c in survivors}
        consensus[p] = next(iter(values)) if len(values) == 1 else None
    optimum = planner.optimum(state, remaining, balance) if strategy == 'minimax' else None
    planner.optimum.cache_clear()
    return {'scope': 'experimental_advisory_validation_design_only', 'status': status,
            'contract_sha256': contract_pin, 'discovery_sha256': discovery_pin,
            'proposal_sha256': proposal_pin, 'design_sha256': design_pin, 'transcript_sha256': transcript_pin,
            'strategy': strategy, 'budget': budget, 'spent': budget-balance, 'balance': balance,
            'candidate_count': len(candidates), 'survivor_count': len(survivors),
            'survivor_ids': [c['id'] for c in survivors], 'steps': steps, 'pending_validation_point_ids': pending,
            'next_observation': recommendation, 'minimax_worst_terminal_survivors': optimum,
            'singleton_under_family': len(survivors) == 1,
            'validation_complete': not pending,
            'unique_supported_conditionally': len(survivors) == 1 and not pending,
            'reserved_consensus_predictions': consensus, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'validation_independence_verified': False,
            'policy_chronology_verified': False, 'family_complete_verified': False,
            'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}
