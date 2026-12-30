"""E-042: bounded-discrepancy validation with a declared external envelope."""
from __future__ import annotations

from functools import lru_cache
from .induction import propose
from .portuguese import _digest
from .provenance import valid_id, valid_sha

STRATEGIES = ('fixed', 'minimax')


def read_design(obj, pin, contract_pin, proposal_pin, points):
    if (not valid_sha(pin) or not isinstance(obj, dict)
            or set(obj) != {'schema', 'kind', 'contract_sha256', 'proposal_sha256', 'strategy',
                            'budget', 'costs', 'max_errors', 'outside_patterns'}
            or type(obj['schema']) is not int or obj['schema'] != 1
            or obj['kind'] != 'robust_validation_design'
            or obj['contract_sha256'] != contract_pin or obj['proposal_sha256'] != proposal_pin
            or obj['strategy'] not in STRATEGIES
            or type(obj['budget']) is not int or not 0 <= obj['budget'] <= 40
            or type(obj['max_errors']) is not int or not 0 <= obj['max_errors'] <= 2
            or not 1 <= len(points) <= 8 or not isinstance(obj['costs'], dict)
            or set(obj['costs']) != set(points)
            or any(type(c) is not int or not 1 <= c <= 5 for c in obj['costs'].values())
            or not isinstance(obj['outside_patterns'], list) or len(obj['outside_patterns']) > 8):
        raise ValueError('Invalid robust validation design')
    external = {}
    for row in obj['outside_patterns']:
        if (not isinstance(row, dict) or set(row) != {'id', 'predictions'}
                or not valid_id(row['id']) or row['id'] in external
                or not isinstance(row['predictions'], dict) or set(row['predictions']) != set(points)
                or any(v is not None and (type(v) is not int or v not in (0, 1))
                       for v in row['predictions'].values())):
            raise ValueError('Invalid external validation pattern')
        external[row['id']] = row['predictions']
    if _digest(obj) != pin:
        raise ValueError('Robust validation design pin mismatch')
    return external


def coverage(known, outside):
    if known and outside:
        return 'ambiguous'
    if known:
        return 'known_only'
    if outside:
        return 'outside_only'
    return 'inconsistent'


class _RobustPlanner:
    """Disjoint bit masks by discrepancy level, including external patterns."""
    def __init__(self, candidates, external, costs, max_errors):
        self.ids = tuple(sorted(costs))
        self.costs = tuple(costs[p] for p in self.ids)
        self.known_mask = (1 << len(candidates)) - 1
        self.external_ids = tuple(sorted(external))
        tables = [c['predictions'] for c in candidates] + [external[k] for k in self.external_ids]
        self.external_mask = ((1 << len(tables)) - 1) ^ self.known_mask
        self.full = (self.known_mask | self.external_mask,) + (0,) * max_errors
        self.remaining = (1 << len(self.ids)) - 1
        self.matches = tuple(tuple(sum(1 << j for j, t in enumerate(tables) if t[p] is None or t[p] == y)
                                   for y in (0, 1)) for p in self.ids)
        self.optimum = lru_cache(None)(self._optimum)

    @staticmethod
    def alive(state):
        # Each table is in at most one discrepancy layer.
        return sum(state)

    def transition(self, state, i, y):
        match = self.matches[i][y]
        return tuple((layer & match) | (state[k-1] & ~match if k else 0)
                     for k, layer in enumerate(state))

    def counts(self, state):
        mask = self.alive(state)
        return (mask & self.known_mask).bit_count(), (mask & self.external_mask).bit_count()

    def score(self, state):
        known, outside = self.counts(state)
        return int(bool(known and outside)), known

    def choices(self, state, remaining, balance):
        if not self.alive(state):
            return []
        return [i for i, cost in enumerate(self.costs) if remaining & (1 << i) and cost <= balance]

    def future(self, state, remaining, balance, i):
        return max(self.optimum(self.transition(state, i, y), remaining ^ (1 << i), balance-self.costs[i])
                   for y in (0, 1))

    def _optimum(self, state, remaining, balance):
        options = self.choices(state, remaining, balance)
        return min(self.future(state, remaining, balance, i) for i in options) if options else self.score(state)

    def choose(self, state, remaining, balance, strategy):
        options = self.choices(state, remaining, balance)
        if not options:
            return None
        if strategy == 'fixed':
            return min(options, key=lambda i: (self.costs[i], self.ids[i]))
        return min(options, key=lambda i: (self.future(state, remaining, balance, i),
                                          max(self.score(self.transition(state, i, y)) for y in (0, 1)),
                                          self.costs[i], self.ids[i]))


def plan(contract, contract_pin, discovery, discovery_pin, proposal, proposal_pin,
         design, design_pin, transcript, transcript_pin):
    rebuilt = propose(contract, contract_pin, discovery, discovery_pin, 'structured')
    if (not valid_sha(proposal_pin) or not isinstance(proposal, dict)
            or proposal != rebuilt['proposal'] or proposal_pin != rebuilt['proposal_sha256']
            or _digest(proposal) != proposal_pin):
        raise ValueError('Robust validation requires complete structured E-040 proposal')
    external = read_design(design, design_pin, contract_pin, proposal_pin, proposal['validation_point_ids'])
    if (not valid_sha(transcript_pin) or not isinstance(transcript, dict)
            or set(transcript) != {'schema', 'design_sha256', 'observations'}
            or type(transcript['schema']) is not int or transcript['schema'] != 1
            or transcript['design_sha256'] != design_pin or not isinstance(transcript['observations'], list)
            or len(transcript['observations']) > len(design['costs']) or _digest(transcript) != transcript_pin):
        raise ValueError('Invalid or unbound robust validation transcript')
    candidates = proposal['candidates']
    engine = _RobustPlanner(candidates, external, design['costs'], design['max_errors'])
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
    return {'scope': 'experimental_advisory_robust_validation_only', 'status': status, 'coverage': coverage(k, e),
            'contract_sha256': contract_pin, 'discovery_sha256': discovery_pin, 'proposal_sha256': proposal_pin,
            'design_sha256': design_pin, 'transcript_sha256': transcript_pin, 'strategy': strategy,
            'budget': design['budget'], 'spent': design['budget']-balance, 'balance': balance,
            'max_errors': design['max_errors'], 'known_candidate_count': len(candidates),
            'outside_pattern_count': len(external), 'known_survivor_ids': [c['id'] for c in known],
            'outside_survivor_ids': outside, 'known_survivor_count': k, 'outside_survivor_count': e,
            'known_discrepancies': {c['id']: discrepancies(c['predictions']) for c in candidates},
            'outside_discrepancies': {name: discrepancies(table) for name, table in sorted(external.items())},
            'pending_validation_point_ids': pending, 'steps': steps, 'next_observation': rec,
            'minimax_worst_terminal_score': optimum, 'validation_complete': not pending,
            'singleton_under_envelope': singleton, 'external_guard_declared': bool(external),
            'guarded_singleton_under_envelope': singleton and bool(external),
            'unique_supported_conditionally': singleton and bool(external) and not pending,
            'reserved_consensus_predictions': consensus, 'reserved_outcomes_used': False,
            'observations_acquired': False, 'policy_chronology_verified': False,
            'validation_independence_verified': False, 'error_bound_verified': False,
            'outside_coverage_verified': False, 'hypothesis_truth_verified': False, 'new_hypothesis_promoted': False}
