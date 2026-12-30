"""E-037: advisory binary probes with uncertain, overlapping source constraints."""
from __future__ import annotations

from functools import lru_cache
from itertools import combinations
from .active_probe import read_contract as read_ideal, read_transcript
from .grouped_probe import EnvelopePlanner
from .portuguese import _digest
from .provenance import valid_id, valid_sha

MAX_CONFIGURATIONS = 4
MAX_GROUPS = 12
MAX_ERRORS = 2
MODES = ('greedy', 'optimal')


def read_contract(obj, pin):
    keys = {'schema', 'kind', 'budget', 'probes', 'hypotheses', 'configurations'}
    if (not valid_sha(pin) or not isinstance(obj, dict) or set(obj) != keys
            or obj['kind'] != 'finite_topology_binary_probe'):
        raise ValueError('Invalid topology probe contract')
    plain = {k: obj[k] for k in ('schema', 'budget', 'probes', 'hypotheses')}
    plain['kind'] = 'finite_binary_probe'
    probes, hypotheses = read_ideal(plain, _digest(plain))
    configs = obj['configurations']
    if not isinstance(configs, list) or not 1 <= len(configs) <= MAX_CONFIGURATIONS:
        raise ValueError('Invalid configurations')
    seen = set()
    for c in configs:
        if (not isinstance(c, dict) or set(c) != {'id', 'global_max_errors', 'groups'}
                or not valid_id(c['id']) or c['id'] in seen
                or type(c['global_max_errors']) is not int or not 0 <= c['global_max_errors'] <= MAX_ERRORS
                or not isinstance(c['groups'], list) or not 1 <= len(c['groups']) <= MAX_GROUPS):
            raise ValueError('Invalid topology configuration')
        seen.add(c['id'])
        covered, group_ids, subsets = set(), set(), set()
        for g in c['groups']:
            if (not isinstance(g, dict) or set(g) != {'id', 'probes', 'max_errors'}
                    or not valid_id(g['id']) or g['id'] in group_ids
                    or not isinstance(g['probes'], list) or not 1 <= len(g['probes']) <= len(probes)
                    or any(not valid_id(p) or p not in probes for p in g['probes'])
                    or len(set(g['probes'])) != len(g['probes'])
                    or type(g['max_errors']) is not int or not 0 <= g['max_errors'] <= MAX_ERRORS):
                raise ValueError('Invalid topology group')
            subset = frozenset(g['probes'])
            if subset in subsets:
                raise ValueError('Repeated topology group membership')
            subsets.add(subset)
            covered.update(subset)
            group_ids.add(g['id'])
        if covered != set(probes):
            raise ValueError('Topology groups must cover all probes')
    if _digest(obj) != pin:
        raise ValueError('Topology contract pin mismatch')
    return probes, hypotheses, configs


class TopologyPlanner(EnvelopePlanner):
    """Compile different overlapping-constraint configurations into E-036's
    response-set representation. Reuse its frozen exact planning recurrence."""
    def __init__(self, probes, hypotheses, configs):
        self.ids = tuple(sorted(hypotheses))
        self.probes = tuple(sorted(p for p in probes if probes[p]['available']))
        self.costs = tuple(probes[p]['cost'] for p in self.probes)
        n = len(self.probes)
        self.full = (1 << n) - 1
        self.all_words = (1 << (1 << n)) - 1
        self.one = tuple(sum(1 << w for w in range(1 << n) if w >> i & 1) for i in range(n))
        patterns = [sum(hypotheses[h][p] << i for i, p in enumerate(self.probes)) for h in self.ids]
        self.profile_words = {}
        for c in sorted(configs, key=lambda x: x['id']):
            groups = [(sum(1 << i for i, p in enumerate(self.probes) if p in g['probes']), g['max_errors'])
                      for g in c['groups']]
            masks = [e for e in range(1 << n) if e.bit_count() <= c['global_max_errors']
                     and all((e & group_mask).bit_count() <= limit for group_mask, limit in groups)]
            self.profile_words[c['id']] = tuple(sum(1 << (pat ^ e) for e in masks) for pat in patterns)
        self.words = tuple(self._union(ws) for ws in zip(*self.profile_words.values()))
        self.worst = lru_cache(None)(self._worst)
        self.guarantee = lru_cache(None)(self._guarantee)
        self.compatible = lru_cache(None)(self._compatible)

    def configuration_equivalence(self, filt):
        """Equivalent conditional response sets for every hypothesis, not
        equivalent provenance in the world."""
        eq = {}
        for c, ws in self.profile_words.items():
            key = tuple(w & filt for w in ws)
            if any(key):
                eq.setdefault(key, []).append(c)
        return sorted(eq.values())


def co_memberships(probes, configs, active):
    """Assess only co-membership in declared constraints among viable configs."""
    result = []
    for a, b in combinations(sorted(probes), 2):
        shared, not_shared = [], []
        for c in sorted(configs, key=lambda x:x['id']):
            if c['id'] not in active:
                continue
            target = shared if any(a in g['probes'] and b in g['probes'] for g in c['groups']) else not_shared
            target.append(c['id'])
        if not active:
            status = 'no_compatible_configuration'
        elif shared and not_shared:
            status = 'configuration_sensitive'
        elif shared:
            status = 'co_member_in_every_compatible_configuration'
        else:
            status = 'not_co_member_in_any_compatible_configuration'
        result.append({'probes':[a,b], 'status':status, 'co_member_in':shared, 'not_co_member_in':not_shared})
    return result


def plan(contract, contract_pin, transcript, transcript_pin, mode='optimal'):
    if mode not in MODES:
        raise ValueError('Invalid topology planning mode')
    probes, hypotheses, configs = read_contract(contract, contract_pin)
    observations, spent = read_transcript(transcript, transcript_pin, contract_pin, probes, contract['budget'])
    engine = TopologyPlanner(probes, hypotheses, configs)
    filt, t = engine.all_words, engine.full
    budget = contract['budget'] - spent
    for p, y in observations.items():
        i = engine.probes.index(p)
        filt = engine.filter(filt, i, y)
        t ^= 1 << i
    survivors = engine.names(engine.compatible(filt))
    by_config = engine.profile_names(filt)
    active = [c for c, hs in by_config.items() if hs]
    by_hypothesis = {h:[c for c, hs in by_config.items() if h in hs] for h in engine.ids}
    common = sorted(set.intersection(*(set(hs) for hs in by_config.values())))
    g = engine.guarantee(filt, t)
    eq = engine.equiv(filt)
    recommendation = None
    if not survivors:
        status = 'inconsistent_under_all_configurations'
    elif len(survivors) == 1:
        status = 'identified_under_topology_envelope'
    elif len(eq) == 1:
        status = 'indistinguishable_under_topology_envelope'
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
                config_hs = engine.profile_names(q)
                branches[str(y)] = {'survivors':names, 'survivors_by_configuration':config_hs,
                                    'compatible_configurations':[k for k,v in config_hs.items() if v],
                                    'possible_under_envelope':bool(names)}
            recommendation = {'probe':engine.probes[i], 'cost':engine.costs[i], 'branches':branches,
                              'optimal_residual_after_request':engine.child_worst(filt,t,budget,i)}
    discrepancies = {}
    for h in engine.ids:
        flips = {p for p,y in observations.items() if hypotheses[h][p] != y}
        discrepancies[h] = {'total':len(flips), 'by_configuration':{}}
        for c in sorted(configs,key=lambda x:x['id']):
            counts = {v['id']:len(flips.intersection(v['probes'])) for v in c['groups']}
            discrepancies[h]['by_configuration'][c['id']] = {
                'by_group':counts, 'violated_groups':sorted(v['id'] for v in c['groups'] if counts[v['id']] > v['max_errors']),
                'global_exceeded':len(flips) > c['global_max_errors']}
    return {'scope':'experimental_advisory_topology_envelope_only', 'mode':mode, 'status':status,
            'contract_sha256':contract_pin, 'transcript_sha256':transcript_pin, 'configurations':configs,
            'survivors':survivors, 'survivors_by_configuration':by_config,
            'configurations_by_hypothesis':by_hypothesis, 'compatible_configurations':active,
            'inconsistent_configurations':sorted(set(by_config)-set(active)),
            'survivors_under_every_configuration':common,
            'configuration_sensitive_hypotheses':sorted(set(survivors)-set(common)),
            'conditional_configuration_equivalence_classes':engine.configuration_equivalence(filt),
            'constraint_co_membership_pairs':co_memberships(probes,configs,active),
            'discrepancies_by_hypothesis':discrepancies, 'observation_count':len(observations), 'spent':spent,
            'remaining_budget':budget, 'minimum_guaranteed_identification_cost':g,
            'guaranteed_identification_within_budget':g is not None and g<=budget,
            'optimal_worst_residual':engine.worst(filt,t,budget), 'accessible_response_equivalence_classes':eq,
            'overlapping_response_pairs':engine.overlaps(filt),
            'remaining_accessible_probes':[p for i,p in enumerate(engine.probes) if t>>i&1],
            'recommendation':recommendation, 'error_bounds_verified':False, 'source_topology_verified':False,
            'source_independence_verified':False, 'observations_acquired':False, 'hypothesis_truth_verified':False}
