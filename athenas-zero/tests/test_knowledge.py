import json
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from athenas_zero import (
    Fact, InferenceLimitError, InferenceLimits, KnowledgeBase, Literal, Rule,
    TruthStatus, Variable,
)

X, Y, Z = Variable("x"), Variable("y"), Variable("z")


def lit(p, *terms, negative=False):
    return Literal(p, terms, negative)


def fact(p, *terms, source="synthetic", negative=False):
    return Fact(lit(p, *terms, negative=negative), source)


def reach_rules():
    return (
        Rule("direct", (lit("edge", X, Y),), lit("reach", X, Y)),
        Rule("extend", (lit("reach", X, Y), lit("edge", Y, Z)), lit("reach", X, Z)),
    )


class KnowledgeTests(unittest.TestCase):
    def test_literal_ground_and_opposite(self):
        p = lit("p", "a")
        self.assertTrue(p.ground)
        self.assertFalse(lit("p", X).ground)
        self.assertEqual(p.opposite().opposite(), p)
        self.assertNotEqual(p, p.opposite())

    def test_explicit_variable_not_string(self):
        self.assertTrue(lit("p", "?x").ground)
        self.assertFalse(lit("p", X).ground)
        self.assertEqual(lit("p", X, X).variables, frozenset({X}))

    def test_nullary_proposition(self):
        result = KnowledgeBase([fact("alive")]).infer()
        self.assertEqual(result.query(lit("alive")).status, TruthStatus.SUPPORTED)

    def test_invalid_literal(self):
        with self.assertRaises(ValueError):
            lit("not a predicate")
        with self.assertRaises(ValueError):
            lit("p", "")
        with self.assertRaises(TypeError):
            Literal("p", ["a"])
        with self.assertRaises(TypeError):
            Literal("p", (), 1)

    def test_invalid_variable(self):
        with self.assertRaises(ValueError):
            Variable("x y")
        with self.assertRaises(ValueError):
            Variable("")

    def test_fact_requires_ground_and_source(self):
        with self.assertRaises(ValueError):
            Fact(lit("p", X), "source")
        with self.assertRaises(ValueError):
            Fact(lit("p", "a"), "")

    def test_rule_unsafe_variable(self):
        with self.assertRaises(ValueError):
            Rule("unsafe", (lit("p", X),), lit("q", Y))
        with self.assertRaises(ValueError):
            Rule("empty", (), lit("q"))

    def test_rule_names_unique(self):
        r = Rule("r", (lit("p"),), lit("q"))
        with self.assertRaises(ValueError):
            KnowledgeBase([], [r, r])

    def test_inconsistent_arity(self):
        with self.assertRaises(ValueError):
            KnowledgeBase([fact("p", "a"), fact("p", "a", "b")])
        with self.assertRaises(ValueError):
            KnowledgeBase([fact("p", "a")], [Rule("r", (lit("p", X, Y),), lit("q", X))])

    def test_wrong_collection_types(self):
        with self.assertRaises(TypeError):
            KnowledgeBase([lit("p")])
        with self.assertRaises(TypeError):
            KnowledgeBase([], [lit("p")])

    def test_memory_immutable_and_copies(self):
        facts = [fact("p", "a")]
        kb = KnowledgeBase(facts)
        facts.clear()
        self.assertEqual(len(kb.facts), 1)
        with self.assertRaises(FrozenInstanceError):
            kb.facts = ()

    def test_multiple_sources_deduplication(self):
        f = fact("p", "a", source="one")
        kb = KnowledgeBase([f, f, fact("p", "a", source="two")])
        self.assertEqual(len(kb.facts), 2)
        result = kb.infer()
        self.assertEqual(len(result.steps), 1)
        self.assertEqual(result.query(f.literal).support[0].sources, ("one", "two"))

    def test_recall_only_asserted(self):
        kb = KnowledgeBase([fact("edge", "a", "b")], reach_rules())
        self.assertEqual(len(kb.recall(lit("edge", X, Y))), 1)
        self.assertEqual(kb.recall(lit("reach", X, Y)), ())
        self.assertEqual(kb.infer().match(lit("reach", X, Y)), (lit("reach", "a", "b"),))

    def test_unknown_empty_base(self):
        result = KnowledgeBase().infer()
        answer = result.query(lit("p", "a"))
        self.assertEqual(answer.status, TruthStatus.UNKNOWN)
        self.assertEqual(answer.support, ())
        self.assertEqual(answer.refutation, ())
        self.assertEqual(result.rounds, 0)

    def test_supported_and_refuted(self):
        result = KnowledgeBase([fact("p", "a"), fact("p", "b", negative=True)]).infer()
        self.assertEqual(result.query(lit("p", "a")).status, TruthStatus.SUPPORTED)
        answer = result.query(lit("p", "b"))
        self.assertEqual(answer.status, TruthStatus.REFUTED)
        self.assertEqual(answer.refutation[0].literal, lit("p", "b", negative=True))
        self.assertEqual(result.query(lit("p", "b", negative=True)).status, TruthStatus.SUPPORTED)

    def test_conflicts_do_not_explode(self):
        result = KnowledgeBase([fact("p", "a"), fact("p", "a", negative=True)]).infer()
        self.assertEqual(result.query(lit("p", "a")).status, TruthStatus.CONFLICT)
        self.assertEqual(result.query(lit("unrelated", "a")).status, TruthStatus.UNKNOWN)

    def test_no_negation_by_failure(self):
        rule = Rule("r", (lit("p", X, negative=True),), lit("q", X))
        kb = KnowledgeBase([fact("other", "a")], [rule])
        self.assertEqual(kb.infer().query(lit("q", "a")).status, TruthStatus.UNKNOWN)
        kb = KnowledgeBase([fact("p", "a", negative=True)], [rule])
        self.assertEqual(kb.infer().query(lit("q", "a")).status, TruthStatus.SUPPORTED)

    def test_negative_conclusion(self):
        rule = Rule("r", (lit("blocked", X),), lit("allowed", X, negative=True))
        a = KnowledgeBase([fact("blocked", "n")], [rule]).infer().query(lit("allowed", "n"))
        self.assertEqual(a.status, TruthStatus.REFUTED)
        self.assertEqual(a.refutation[-1].rule, "r")

    def test_explicit_conflict_rule(self):
        rule = Rule("review", (lit("p", X), lit("p", X, negative=True)), lit("review", X))
        kb = KnowledgeBase([fact("p", "a"), fact("p", "a", negative=True)], [rule])
        self.assertEqual(kb.infer().query(lit("review", "a")).status, TruthStatus.SUPPORTED)

    def test_shared_variable_join(self):
        kb = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "b", "c"),
                            fact("edge", "d", "e")], reach_rules())
        result = kb.infer()
        self.assertEqual(result.query(lit("reach", "a", "c")).status, TruthStatus.SUPPORTED)
        self.assertEqual(result.query(lit("reach", "a", "e")).status, TruthStatus.UNKNOWN)

    def test_repeated_variable(self):
        rule = Rule("same", (lit("edge", X, X),), lit("loop", X))
        result = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "c", "c")], [rule]).infer()
        self.assertEqual(result.match(lit("loop", X)), (lit("loop", "c"),))
        self.assertEqual(result.match(lit("edge", X, X)), (lit("edge", "c", "c"),))

    def test_rule_constants(self):
        rule = Rule("terminal", (lit("edge", X, "end"),), lit("terminal", X))
        result = KnowledgeBase([fact("edge", "a", "end"), fact("edge", "b", "c")], [rule]).infer()
        self.assertEqual(result.match(lit("terminal", X)), (lit("terminal", "a"),))

    def test_cycle_terminates(self):
        kb = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "b", "a")], reach_rules())
        result = kb.infer()
        self.assertEqual(len(result.match(lit("reach", X, Y))), 4)
        self.assertEqual(result.rounds, 2)
        self.assertEqual(result.query(lit("reach", "a", "a")).status, TruthStatus.SUPPORTED)

    def test_rule_cycle_without_assertions(self):
        rules = (Rule("r1", (lit("p", X),), lit("q", X)),
                 Rule("r2", (lit("q", X),), lit("p", X)))
        result = KnowledgeBase([], rules).infer()
        self.assertEqual(result.rounds, 0)
        self.assertEqual(result.query(lit("q", "a")).status, TruthStatus.UNKNOWN)

    def test_proof_acyclic_and_sources(self):
        kb = KnowledgeBase([fact("edge", "a", "b", source="map1"),
                            fact("edge", "b", "c", source="map2"),
                            fact("edge", "c", "d", source="map3"),
                            fact("reach", "a", "d", source="objection", negative=True)], reach_rules())
        result = kb.infer()
        a = result.query(lit("reach", "a", "d"))
        self.assertEqual(a.status, TruthStatus.CONFLICT)
        self.assertEqual(a.support[-1].literal, a.query)
        self.assertEqual(a.support[-1].rule, "extend")
        self.assertEqual(len(a.support), 6)
        self.assertEqual(a.refutation[0].sources, ("objection",))
        for step in a.support:
            self.assertTrue(all(result.steps[p].round < step.round for p in step.premises))

    def test_first_proof_prioritizes_assertion(self):
        kb = KnowledgeBase([fact("edge", "a", "b"),
                            fact("reach", "a", "b", source="manual")], reach_rules())
        a = kb.infer().query(lit("reach", "a", "b"))
        self.assertEqual(a.support[0].sources, ("manual",))
        self.assertIsNone(a.support[0].rule)

    def test_query_patterns_require_match(self):
        result = KnowledgeBase([fact("p", "a")]).infer()
        with self.assertRaises(ValueError):
            result.query(lit("p", X))
        self.assertEqual(result.match(lit("p", X)), (lit("p", "a"),))

    def test_result_snapshot_immutable(self):
        result = KnowledgeBase([fact("p")]).infer()
        with self.assertRaises(TypeError):
            result.steps[lit("other")] = result.steps[lit("p")]

    def test_round_budget(self):
        kb = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "b", "c")], reach_rules())
        with self.assertRaises(InferenceLimitError):
            kb.infer(InferenceLimits(max_rounds=1))
        self.assertEqual(kb.infer(InferenceLimits(max_rounds=2)).rounds, 2)

    def test_fact_budget(self):
        kb = KnowledgeBase([fact("p", "a"), fact("p", "b")])
        with self.assertRaises(InferenceLimitError):
            kb.infer(InferenceLimits(max_facts=1))
        kb = KnowledgeBase([fact("edge", "a", "b")], reach_rules())
        with self.assertRaises(InferenceLimitError):
            kb.infer(InferenceLimits(max_facts=1))

    def test_match_budget(self):
        kb = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "b", "c")], reach_rules())
        with self.assertRaises(InferenceLimitError):
            kb.infer(InferenceLimits(max_matches=1))

    def test_invalid_limits(self):
        with self.assertRaises(ValueError):
            InferenceLimits(max_rounds=0)
        with self.assertRaises(ValueError):
            InferenceLimits(max_facts=True)
        with self.assertRaises(TypeError):
            KnowledgeBase().infer(None)

    def test_json_snapshot_roundtrip(self):
        kb = KnowledgeBase([fact("edge", "a", "b", source="mapa α"),
                            fact("reach", "a", "b", negative=True)], reach_rules())
        restored = KnowledgeBase.from_json(kb.to_json())
        self.assertEqual(restored, kb)
        self.assertEqual(restored.infer().steps, kb.infer().steps)

    def test_atomic_save_load(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"kb.json"
            kb = KnowledgeBase([fact("p", "a")])
            kb.save(path)
            self.assertEqual(KnowledgeBase.load(path), kb)
            replacement = KnowledgeBase([fact("p", "b")])
            replacement.save(path)
            self.assertEqual(KnowledgeBase.load(path), replacement)
            self.assertEqual(list(Path(directory).iterdir()), [path])

    def test_json_schema_rejections(self):
        for text in ('{"schema":2,"facts":[],"rules":[]}',
                     '{"schema":true,"facts":[],"rules":[]}',
                     '{"schema":1,"schema":1,"facts":[],"rules":[]}',
                     '{"schema":1,"facts":{},"rules":[]}',
                     '{"schema":1,"facts":[],"rules":[],"extra":0}'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                KnowledgeBase.from_json(text)

    def test_json_invalid_literal(self):
        kb = json.loads(KnowledgeBase([fact("p", "a")]).to_json())
        kb["facts"][0]["literal"]["terms"] = [{"variable":"x"}]
        with self.assertRaises(ValueError):
            KnowledgeBase.from_json(json.dumps(kb))

    def test_deterministic_proof(self):
        kb = KnowledgeBase([fact("edge", "a", "b"), fact("edge", "b", "c"),
                            fact("edge", "a", "d"), fact("edge", "d", "c")], reach_rules())
        q = lit("reach", "a", "c")
        self.assertEqual(kb.infer().query(q), kb.infer().query(q))


if __name__ == "__main__":
    unittest.main()
