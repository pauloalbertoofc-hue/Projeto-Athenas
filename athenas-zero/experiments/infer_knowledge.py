"""Controlled evidence/contradiction benchmark on a synthetic graph."""
from collections import Counter, deque
from pathlib import Path
import platform
from random import Random
import tempfile

from athenas_zero import Fact, KnowledgeBase, Literal, Rule, TruthStatus, Variable

NODES = ("a", "b", "c", "d", "e", "f")
EDGES = (("a","b"), ("b","c"), ("c","d"), ("d","b"), ("e","f"))
NEGATIVE = {("a","d"), ("e","a")}


def lit(p, *terms, negative=False):
    return Literal(p, terms, negative)


def independent_reachability(start, edges=EDGES):
    """Independent graph search: paths of at least one edge."""
    todo = deque(v for u,v in edges if u == start)
    visited = set()
    while todo:
        node = todo.popleft()
        if node not in visited:
            visited.add(node)
            todo.extend(v for u,v in edges if u == node)
    return visited


def expected(a,b, edges=EDGES, negatives=NEGATIVE):
    positive = b in independent_reachability(a, edges)
    negative = (a,b) in negatives
    return (TruthStatus.CONFLICT if positive and negative else
            TruthStatus.SUPPORTED if positive else TruthStatus.REFUTED if negative else TruthStatus.UNKNOWN)


def check_random_graphs(rules):
    rng = Random(2026)
    pairs = [(a,b) for a in NODES for b in NODES]
    baseline_correct = inferred_correct = 0
    statuses = Counter()
    for k in range(20):
        edges = tuple(pair for pair in pairs if rng.random() < .25)
        negatives = {pair for pair in pairs if rng.random() < .10}
        facts = [Fact(lit("edge", a,b), f"generated-graph:{k}") for a,b in edges]
        facts.extend(Fact(lit("reach", a,b, negative=True), f"generated-objection:{k}")
                     for a,b in sorted(negatives))
        baseline = KnowledgeBase(facts).infer()
        inferred = KnowledgeBase(facts,rules).infer()
        for a,b in pairs:
            q = lit("reach",a,b)
            target = expected(a,b,edges,negatives)
            baseline_correct += baseline.query(q).status is target
            inferred_correct += inferred.query(q).status is target
            statuses[target.value] += 1
    print(f"generated graphs seed=2026 cases=20: baseline={baseline_correct}/720 closure={inferred_correct}/720")
    print(f"generated expected counts: {dict(sorted(statuses.items()))}")
    return inferred_correct == 720 and baseline_correct < inferred_correct


def main():
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}")
    facts = [Fact(lit("edge", a,b), f"synthetic-map:{a}-{b}") for a,b in EDGES]
    facts.append(Fact(lit("edge", "a","b"), "synthetic-second-source:a-b"))
    facts.extend(Fact(lit("reach", a,b, negative=True), f"synthetic-objection:{a}-{b}")
                 for a,b in sorted(NEGATIVE))
    x,y,z = Variable("x"),Variable("y"),Variable("z")
    rules = (Rule("direct", (lit("edge", x,y),), lit("reach", x,y)),
             Rule("extend", (lit("reach", x,y),lit("edge", y,z)), lit("reach", x,z)))
    kb = KnowledgeBase(facts,rules)
    baseline = KnowledgeBase(facts).infer()
    inferred = kb.infer()
    print(f"assertions={len(kb.facts)} distinct_initial={len(baseline.steps)} rules={len(rules)}"
          f" closure={len(inferred.steps)} rounds={inferred.rounds} match_attempts={inferred.match_attempts}")
    counts = Counter()
    baseline_correct = correct = 0
    for a in NODES:
        for b in NODES:
            q = lit("reach",a,b)
            target = expected(a,b)
            counts[target.value] += 1
            baseline_correct += baseline.query(q).status is target
            correct += inferred.query(q).status is target
    print(f"expected status counts: {dict(sorted(counts.items()))}")
    print(f"baseline={baseline_correct}/36 closure={correct}/36")
    answer = inferred.query(lit("reach","a","d"))
    print(f"conflict: {answer.status.value}; support_steps={len(answer.support)} refutation_steps={len(answer.refutation)}")
    for step in (*answer.support,*answer.refutation):
        evidence = ", ".join(step.sources) if step.sources else step.rule
        print(f"  round={step.round} {step.literal} via {evidence}")
    unknown = inferred.query(lit("unrelated","a")).status is TruthStatus.UNKNOWN
    print(f"unrelated query abstains={unknown}")
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)/"snapshot.json"
        kb.save(path)
        restored = KnowledgeBase.load(path)
        identical = restored == kb and restored.infer().steps == inferred.steps
        print(f"local JSON round-trip preserves facts/rules and derivations={identical}")
    generated = check_random_graphs(rules)
    return 0 if generated and correct == 36 and baseline_correct < correct and answer.status is TruthStatus.CONFLICT and unknown and identical else 1


if __name__ == "__main__":
    raise SystemExit(main())
