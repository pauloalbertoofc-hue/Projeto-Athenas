"""E-036: conditional advisory planning across heterogeneous error profiles."""
from __future__ import annotations

from functools import lru_cache
from fractions import Fraction
from .active_probe import read_contract as read_ideal, read_transcript
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MAX_PROFILES = 4
MAX_ERRORS = 2
MODES = ('greedy', 'optimal')


def read_contract(obj, pin):
    """Validate the entire pinned envelope, including origins and assumptions."""
    keys = {'schema', 'kind', 'budget', 'probes', 'hypotheses', 'origins', 'profiles'}
    if not valid_sha(pin) or not isinstance(obj, dict) or set(obj) != keys or obj['kind'] != 'finite_grouped_binary_probe':
        raise ValueError('Invalid grouped probe contract')
    plain = {k: obj[k] for k in ('schema', 'budget', 'probes', 'hypotheses')}
    plain['kind'] = 'finite_binary_probe'
    probes, hypotheses = read_ideal(plain, _digest(plain))
    origins = obj['origins']
    if not isinstance(origins, dict) or set(origins) != set(probes) or any(not valid_id(g) for g in origins.values()):
        raise ValueError('Invalid origin partition')
    groups = set(origins.values())
    profiles = obj['profiles']
    if not isinstance(profiles, list) or not 1 <= len(profiles) <= MAX_PROFILES:
        raise ValueError('Invalid error profiles')
    seen = set()
    for p in profiles:
        if (not isinstance(p, dict) or set(p) != {'id', 'global_max_errors', 'group_max_errors'}
                or not valid_id(p['id']) or p['id'] in seen
                or type(p['global_max_errors']) is not int or not 0 <= p['global_max_errors'] <= MAX_ERRORS
                or not isinstance(p['group_max_errors'], dict) or set(p['group_max_errors']) != groups
                or any(type(v) is not int or not 0 <= v <= MAX_ERRORS for v in p['group_max_errors'].values())):
            raise ValueError('Invalid error profile')
        seen.add(p['id'])
    if _digest(obj) != pin:
        raise ValueError('Grouped probe contract pin mismatch')
    return probes, hypotheses, origins, profiles


class EnvelopePlanner:
    """Use bitsets of complete binary response words, unioned per hypothesis.

    Conditioning filters words, never switches a profile mid-history. Union
    does not count duplicate profiles as evidence. No independence assumed.
    """
    def __init__(self, probes, hypotheses, origins, profiles):
        self.ids = tuple(sorted(hypotheses))
        self.probes = tuple(sorted(p for p in probes if probes[p]['available']))
        self.costs = tuple(probes[p]['cost'] for p in self.probes)
        n = len(self.probes)
        self.full = (1 << n) - 1
        self.all_words = (1 << (1 << n)) - 1
        self.one = tuple(sum(1 << w for w in range(1 << n) if w >> i & 1) for i in range(n))
        group_masks = {g: sum(1 << i for i, p in enumerate(self.probes) if origins[p] == g)
                       for g in set(origins.values())}
        patterns = [sum(hypotheses[h][p] << i for i, p in enumerate(self.probes)) for h in self.ids]
        self.profile_words = {}
        for profile in profiles:
            errors = [e for e in range(1 << n)
                      if e.bit_count() <= profile['global_max_errors']
                      and all((e & m).bit_count() <= profile['group_max_errors'][g] for g, m in group_masks.items())]
            self.profile_words[profile['id']] = tuple(sum(1 << (pat ^ e) for e in errors) for pat in patterns)
        self.words = tuple(self._union(xs) for xs in zip(*self.profile_words.values()))
        self.worst = lru_cache(None)(self._worst)
        self.guarantee = lru_cache(None)(self._guarantee)
        self.compatible = lru_cache(None)(self._compatible)

    @staticmethod
    def _union(xs):
        value = 0
        for x in xs:
            value |= x
        return value

    def _compatible(self, filt):
        return tuple(w & filt for w in self.words)

    def names(self, words):
        return [h for h, w in zip(self.ids, words) if w]

    def profile_names(self, filt):
        return {p: self.names([w & filt for w in ws]) for p, ws in self.profile_words.items()}

    def filter(self, filt, i, y):
        return filt & (self.one[i] if y else self.all_words ^ self.one[i])

    def branches(self, filt, i):
        return [q for y in (0, 1) if any(self.compatible(q := self.filter(filt, i, y)))]

    def useful(self, filt, t):
        return [i for i in range(len(self.probes)) if t >> i & 1 and len(self.branches(filt, i)) == 2]

    def equiv(self, filt):
        groups = {}
        for h, w in zip(self.ids, self.compatible(filt)):
            if w:
                groups.setdefault(w, []).append(h)
        return sorted(groups.values())

    def overlaps(self, filt):
        words = self.compatible(filt)
        return [{'hypotheses': [self.ids[j], self.ids[k]], 'shared_response_count': (a & b).bit_count()}
                for j, a in enumerate(words) for k, b in enumerate(words) if j < k and a & b]

    def count(self, filt):
        return sum(bool(w) for w in self.compatible(filt))

    def volume(self, filt):
        return sum(w.bit_count() for w in self.compatible(filt))

    def _worst(self, filt, t, budget):
        n = self.count(filt)
        if n <= 1 or not t or len(self.equiv(filt)) == 1:
            return n
        best = n
        for i in self.useful(filt, t):
            if self.costs[i] <= budget:
                best = min(best, self.child_worst(filt, t, budget, i))
                if best == 1:
                    break
        return best

    def child_worst(self, filt, t, budget, i):
        return max(self.worst(q, t ^ (1 << i), budget - self.costs[i]) for q in self.branches(filt, i))

    def _guarantee(self, filt, t):
        n = self.count(filt)
        if n <= 1:
            return 0 if n else None
        if self.overlaps(filt):
            return None
        options = []
        for i in self.useful(filt, t):
            costs = [self.guarantee(q, t ^ (1 << i)) for q in self.branches(filt, i)]
            if all(c is not None for c in costs):
                options.append(self.costs[i] + max(costs))
        return min(options) if options else None

    def greedy_key(self, filt, i):
        gain = self.volume(filt) - max(self.volume(q) for q in self.branches(filt, i))
        return (-Fraction(gain, self.costs[i]), self.costs[i], self.probes[i])

    def select(self, filt, t, budget, mode):
        possible = [i for i in self.useful(filt, t) if self.costs[i] <= budget]
        if not possible:
            return None
        if mode == 'greedy':
            return min(possible, key=lambda i: self.greedy_key(filt, i))
        return min(possible, key=lambda i: (self.child_worst(filt, t, budget, i), *self.greedy_key(filt, i)))


def plan(contract, contract_pin, transcript, transcript_pin, mode='optimal'):
    if mode not in MODES:
        raise ValueError('Invalid grouped planning mode')
    probes, hypotheses, origins, profiles = read_contract(contract, contract_pin)
    observations, spent = read_transcript(transcript, transcript_pin, contract_pin, probes, contract['budget'])
    engine = EnvelopePlanner(probes, hypotheses, origins, profiles)
    filt, t = engine.all_words, engine.full
    budget = contract['budget'] - spent
    for p, y in observations.items():
        i = engine.probes.index(p)
        filt = engine.filter(filt, i, y)
        t ^= 1 << i
    survivors = engine.names(engine.compatible(filt))
    profile_names = engine.profile_names(filt)
    intersection = sorted(set.intersection(*(set(v) for v in profile_names.values())))
    groups = engine.equiv(filt)
    g = engine.guarantee(filt, t)
    recommendation = None
    if not survivors:
        status = 'inconsistent_under_all_profiles'
    elif len(survivors) == 1:
        status = 'identified_under_profile_envelope'
    elif len(groups) == 1:
        status = 'indistinguishable_under_profile_envelope'
    else:
        i = engine.select(filt, t, budget, mode)
        if i is None:
            status = 'budget_limited'
        else:
            status = 'request_observation'
            branches = {}
            for y in (0, 1):
                q = engine.filter(filt, i, y)
                names = engine.names(engine.compatible(q))
                branches[str(y)] = {'survivors': names, 'survivors_by_profile': engine.profile_names(q),
                                    'possible_under_envelope': bool(names)}
            recommendation = {'probe': engine.probes[i], 'origin': origins[engine.probes[i]],
                              'cost': engine.costs[i], 'branches': branches,
                              'optimal_residual_after_request': engine.child_worst(filt, t, budget, i)}
    discrepancies = {}
    for h in engine.ids:
        per_group = {g: 0 for g in sorted(set(origins.values()))}
        for p, y in observations.items():
            per_group[origins[p]] += int(hypotheses[h][p] != y)
        discrepancies[h] = {'total': sum(per_group.values()), 'by_origin': per_group}
    return {'scope': 'experimental_advisory_grouped_error_envelope_only', 'mode': mode, 'status': status,
            'contract_sha256': contract_pin, 'transcript_sha256': transcript_pin,
            'profiles': profiles, 'origins': origins, 'survivors': survivors, 'survivors_by_profile': profile_names,
            'survivors_under_every_profile': intersection,
            'profile_sensitive_hypotheses': sorted(set(survivors) - set(intersection)),
            'inconsistent_profiles': [p['id'] for p in profiles if not profile_names[p['id']]],
            'discrepancies_by_hypothesis': discrepancies, 'observation_count': len(observations),
            'spent': spent, 'remaining_budget': budget, 'minimum_guaranteed_identification_cost': g,
            'guaranteed_identification_within_budget': g is not None and g <= budget,
            'optimal_worst_residual': engine.worst(filt, t, budget),
            'accessible_response_equivalence_classes': groups, 'overlapping_response_pairs': engine.overlaps(filt),
            'remaining_accessible_probes': [p for i, p in enumerate(engine.probes) if t >> i & 1],
            'recommendation': recommendation, 'error_bounds_verified': False,
            'origin_assignments_verified': False, 'observations_acquired': False, 'hypothesis_truth_verified': False}
