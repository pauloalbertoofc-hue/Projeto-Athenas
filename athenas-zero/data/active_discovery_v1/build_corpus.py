"""Deterministic E-044 worlds: contracts, observations, and references separated."""
from itertools import combinations, product
from pathlib import Path
import json
import random

ROOT = Path(__file__).resolve().parent
FEATURES = ('a', 'b', 'c', 'd')
VECTORS = tuple(product((0, 1), repeat=4))
TERMS = [t for d in range(3) for t in combinations(range(4), d)]


def write(path, obj):
    path.write_text(json.dumps(obj, sort_keys=True, separators=(',', ':'))+'\n', encoding='utf-8')


def build(seed, count):
    rng = random.Random(seed)
    cases, outcomes, references = [], {}, {}
    for i in range(count):
        case_id = f'w{i:02d}'
        vectors = list(VECTORS)
        rng.shuffle(vectors)
        pts = [f'p{j:02d}' for j in range(16)]
        roles = ['discovery']*6+['validation']*6+['reserved']*4
        rng.shuffle(roles)
        points = [{'id': p, 'role': role, 'values': dict(zip(FEATURES, v))}
                  for p, role, v in zip(pts, roles, vectors)]
        bases = [{'id': f'b{j}', 'predictions': {p: rng.randrange(2) for p in pts}} for j in range(2)]
        contract = {'schema': 1, 'kind': 'finite_sparse_correction', 'features': list(FEATURES),
                    'points': points, 'bases': bases, 'max_degree': 2, 'max_terms': 2}
        dcosts = {p: rng.randint(1, 5) for p, role in zip(pts, roles) if role == 'discovery'}
        vcosts = {p: rng.randint(1, 5) for p, role in zip(pts, roles) if role == 'validation'}
        external = [{'id': 'unresolved_external', 'predictions': dict.fromkeys(vcosts, None)}]
        # All planning inputs are fixed before drawing the truth.
        cases.append({'id': case_id, 'contract': contract, 'discovery_costs': dcosts,
                      'validation_costs': vcosts, 'outside_patterns': external})
        family = set()
        for b in bases:
            for k in range(3):
                for terms in combinations(TERMS, k):
                    family.add(tuple(b['predictions'][p] ^ (sum(all(v[f] for f in t) for t in terms)%2)
                                     for p, v in zip(pts, vectors)))
        representable = i % 4 != 3
        if representable:
            truth = rng.choice(sorted(family))
        else:
            truth = tuple(rng.randrange(2) for _ in pts)
            while truth in family:
                truth = tuple(rng.randrange(2) for _ in pts)
        table = dict(zip(pts, truth))
        outcomes[case_id] = {p: table[p] for p, role in zip(pts, roles) if role != 'reserved'}
        references[case_id] = {'representable': representable, 'truth': table}
    return cases, outcomes, references


if __name__ == '__main__':
    for split, seed, count in [('calibration', 8442026, 24), ('test', 9442026, 32)]:
        for label, data in zip(('cases', 'outcomes', 'references'), build(seed, count)):
            write(ROOT/f'{label}_{split}.json', data)
