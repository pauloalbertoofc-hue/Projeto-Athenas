import hashlib
import importlib.util
import json
from pathlib import Path
import unicodedata
import unittest

from athenas_zero import (AthenasEngine, BatchReason, ControlledPortuguese, Entity, Fact,
    InferenceLimits, InterpretationReason, InterpretationStatus, KnowledgeBase, Literal,
    PortugueseComposition, PortugueseLexicon, ReferenceContext, Relation, RunStatus, TruthStatus,
    batch_to_object)

ROOT=Path(__file__).resolve().parents[1]


class CompositionTests(unittest.TestCase):
    def setUp(self):
        self.lex=PortugueseLexicon(
            (Entity("a",("person",),("Ana Lúcia","pessoa","central")),
             Entity("b",("person",),("Bia","pessoa")),
             Entity("x",("room",),("sala azul","central","sala")),
             Entity("y",("room",),("sala verde","sala"))),
            (Relation("p",2,("usa","acessa"),"person","room"),
             Relation("q",2,("reserva","acessa"),"person","room"),
             Relation("r",1,("está pronta",),"person")))
        self.context=ReferenceContext((("s","a"),("o","x"),("outro","b"),("destino","y")))
        self.parser=PortugueseComposition(self.lex,self.context)
        self.p=Literal("p",("a","x"));self.py=Literal("p",("a","y"))
        self.q=Literal("q",("a","x"));self.r=Literal("r",("b",))

    def parse(self,text):return self.parser.interpret(text)
    def plan(self,text):
        x=self.parse(text)
        self.assertIs(x.status,InterpretationStatus.UNIQUE)
        return x.candidates[0]

    def reject(self,text,reason):
        x=self.parse(text)
        self.assertIs(x.status,InterpretationStatus.UNSUPPORTED)
        self.assertIs(x.reason,reason)
        self.assertEqual(x.candidates,())
        return x

    def test_single_batch_is_accepted(self):
        self.assertEqual(self.plan("Ana Lúcia usa sala azul?").clause_queries,(self.p,))

    def test_explicit_references(self):
        self.assertEqual(self.plan("@s usa @o?; @outro está pronta?").clause_queries,(self.p,self.r))

    def test_direct_binding_not_alias_expansion(self):
        self.assertEqual(self.plan("@s usa @o?").clause_queries,(self.p,))
        self.assertEqual(len(self.parse("pessoa usa sala?").candidates),4)

    def test_reference_both_subject_and_object_types(self):
        self.assertEqual(self.plan("central usa central?; @s usa @o?").clause_queries,(self.p,self.p))
        self.reject("@o usa @s?",BatchReason.CLAUSE)

    def test_context_does_not_infer(self):
        self.reject("Ana Lúcia usa sala azul?; ela está pronta?",BatchReason.CLAUSE)

    def test_context_does_not_carry_to_next_call(self):
        root=PortugueseComposition(self.lex)
        self.assertIs(root.interpret("Ana Lúcia usa sala azul?").status,InterpretationStatus.UNIQUE)
        self.assertIs(root.interpret("@s usa sala azul?").clauses[0].reason,InterpretationReason.UNBOUND_REFERENCE)

    def test_unknown_reference(self):
        result=self.reject("@s usa @o?; @missing está pronta?",BatchReason.CLAUSE)
        self.assertIs(result.clauses[1].reason,InterpretationReason.UNBOUND_REFERENCE)

    def test_reference_only_entity_position(self):
        for text in ("@s @o @destino?","@s usa @o sala azul?","Ana @s usa @o?"):
            with self.subTest(text=text):self.reject(text,BatchReason.CLAUSE)

    def test_reference_reject_invalid_token(self):
        for text in ("@_s usa @o?","@s! usa @o?","@s-foo usa @o?","@s@o usa @o?"):
            with self.subTest(text=text):
                x=self.reject(text,BatchReason.CLAUSE)
                self.assertIs(x.clauses[0].reason,InterpretationReason.SYNTAX)

    def test_repeated_literal_deduplicated_first_occurrence(self):
        x=self.plan("@outro está pronta?; @s usa @o?; @outro está pronta?; @s usa @o?")
        self.assertEqual(x.clause_queries,(self.r,self.p,self.r,self.p))
        self.assertEqual(x.queries,(self.r,self.p))
        self.assertEqual(x.clause_to_query,(0,1,0,1))

    def test_negative_distinct(self):
        x=self.plan("@s usa @o?; @s não usa @o?; @s não usa @o?")
        self.assertEqual(x.queries,(self.p,self.p.opposite()))
        self.assertEqual(x.clause_to_query,(0,1,1))

    def test_cross_product(self):
        x=self.parse("@s usa sala?; @s acessa @o?")
        self.assertIs(x.status,InterpretationStatus.AMBIGUOUS)
        self.assertEqual({c.clause_queries for c in x.candidates},{(i,j) for i in (self.p,self.py) for j in (self.p,self.q)})

    def test_equal_request_distinct_clause_meanings(self):
        x=self.parse("@s usa @o?; @s usa @destino?; @s usa sala?")
        self.assertEqual(len(x.candidates),2)
        self.assertEqual({c.queries for c in x.candidates},{(self.p,self.py)})
        self.assertEqual({c.clause_to_query for c in x.candidates},{(0,1,0),(0,1,1)})
        self.assertEqual(len({c.id for c in x.candidates}),2)

    def test_exact_batch_limit(self):
        x=self.parse("pessoa usa sala?; pessoa usa sala?")
        self.assertEqual(len(x.candidates),16)

    def test_batch_limit_no_prefix(self):
        self.reject("pessoa usa sala?; pessoa usa sala?; @s usa sala?",BatchReason.LIMIT)

    def test_clause_limit_rejects_whole(self):
        x=self.reject("@s usa @o?; "+"a"*513+"?",BatchReason.CLAUSE)
        self.assertIs(x.clauses[1].reason,InterpretationReason.LIMIT)

    def test_at_most_eight_clauses(self):
        x=self.plan(";".join(["@s usa @o?"]*8));self.assertEqual(len(x.clause_queries),8)
        self.reject(";".join(["@s usa @o?"]*9),BatchReason.LIMIT)

    def test_text_limit(self):
        self.reject("a"*2049,BatchReason.LIMIT)

    def test_empty_segments(self):
        for text in ("",";","@s usa @o?;",";@s usa @o?","@s usa @o?; ; @s usa @o?"):
            with self.subTest(text=text):self.reject(text,BatchReason.SYNTAX)

    def test_all_diagnostics_but_no_partial_plan(self):
        x=self.reject("@s usa @o?; Quem usa @o?; @outro está pronta?",BatchReason.CLAUSE)
        self.assertEqual([c.status for c in x.clauses],
                         [InterpretationStatus.UNIQUE,InterpretationStatus.UNSUPPORTED,InterpretationStatus.UNIQUE])
        self.assertEqual([c.index for c in x.clauses],[0,1,2])

    def test_no_implicit_conjunction(self):
        self.reject("@s usa @o e @destino?",BatchReason.CLAUSE)
        self.reject("@s usa @o? e @s usa @destino?",BatchReason.CLAUSE)

    def test_id_normalization(self):
        x=self.plan("Ana Lúcia usa @o?; @outro está pronta?")
        y=self.plan(unicodedata.normalize("NFD"," ANA LÚCIA   USA @O ? ; @OUTRO ESTÁ PRONTA ? "))
        self.assertEqual(x,y)

    def test_confirm_exact_plan(self):
        result=self.parse("@s usa sala?; @s não usa @o?")
        for candidate in result.candidates:
            self.assertEqual(result.confirm(candidate.id).queries,candidate.queries)

    def test_confirm_changed_clause_order(self):
        result=self.parse("@s usa @o?; @outro está pronta?")
        other=self.parse("@outro está pronta?; @s usa @o?")
        with self.assertRaises(ValueError):other.confirm(result.candidates[0].id)

    def test_confirm_changed_context_unused(self):
        result=self.parse("@s usa @o?")
        other=PortugueseComposition(self.lex,ReferenceContext((("s","a"),("o","x")))).interpret("@s usa @o?")
        self.assertEqual(result.candidates[0].queries,other.candidates[0].queries)
        with self.assertRaises(ValueError):other.confirm(result.candidates[0].id)

    def test_confirm_changed_used_context(self):
        result=self.parse("@s usa @o?")
        other=PortugueseComposition(self.lex,ReferenceContext((("s","b"),("o","y")))).interpret("@s usa @o?")
        with self.assertRaises(ValueError):other.confirm(result.candidates[0].id)

    def test_confirm_changed_lexicon(self):
        obj=self.lex.to_object();obj["entities"][0]["aliases"].append("alias novo")
        other=PortugueseComposition(PortugueseLexicon.from_object(obj),self.context).interpret("@s usa @o?")
        with self.assertRaises(ValueError):other.confirm(self.plan("@s usa @o?").id)

    def test_legacy_separate_ids_and_no_refs(self):
        old=ControlledPortuguese(self.lex).interpret("Ana Lúcia usa sala azul?")
        batch=self.parse("Ana Lúcia usa sala azul?")
        with self.assertRaises(ValueError):batch.confirm(old.candidates[0].id)
        with self.assertRaises(ValueError):old.confirm(batch.candidates[0].id)
        self.assertIs(ControlledPortuguese(self.lex).interpret("@s usa @o?").status,InterpretationStatus.UNSUPPORTED)

    def test_confirm_invalid(self):
        x=self.parse("@s usa @o?")
        with self.assertRaises(TypeError):x.confirm(7)
        with self.assertRaises(ValueError):x.confirm(x.candidates[0].id[:6])
        with self.assertRaises(ValueError):self.parse("@unknown usa @o?").confirm(x.candidates[0].id)

    def test_context_order_canonical(self):
        other=ReferenceContext(tuple(reversed(self.context.bindings)))
        self.assertEqual(other.fingerprint,self.context.fingerprint)
        self.assertEqual(PortugueseComposition(self.lex,other).interpret("@s usa @o?"),self.parse("@s usa @o?"))

    def test_context_strict_schema(self):
        for obj in (None,{"schema":True,"bindings":[]},{"schema":2,"bindings":[]},
                    {"schema":1,"bindings":{}},{"schema":1,"bindings":[],"other":0},
                    {"schema":1,"bindings":[{"name":"s","constant":"a","extra":True}]}):
            with self.subTest(obj=obj),self.assertRaises(ValueError):ReferenceContext.from_object(obj)

    def test_context_invalid_binding(self):
        for names in ((("s","a"),("s","b")),(("S","a"),),(("@s","a"),),(("s",""),),
                      (("a"*33,"a"),),(("s",42),),(("s","x"*513),)):
            with self.subTest(names=names),self.assertRaises(ValueError):ReferenceContext(names)

    def test_context_capacity_and_exact_ids(self):
        with self.assertRaises(ValueError):ReferenceContext(tuple((f"r{i}","a") for i in range(33)))
        allowed=ReferenceContext(tuple((f"r{i}","a") for i in range(32)))
        self.assertEqual(len(allowed.resolve(self.lex)),32)
        with self.assertRaises(ValueError):PortugueseComposition(self.lex,ReferenceContext((("s","A"),)))

    def test_context_json_and_fingerprint(self):
        self.assertEqual(ReferenceContext.from_object(self.context.to_object()),self.context)
        self.assertNotEqual(ReferenceContext().fingerprint,self.context.fingerprint)

    def test_output_plan_and_mapping(self):
        payload=batch_to_object(self.parse("@s usa @o?; @s usa @o?; @s não usa @o?"))
        self.assertEqual(payload["semantics"],"ordered_independent_queries")
        self.assertEqual(payload["context"],self.context.to_object())
        plan=payload["candidates"][0]
        self.assertEqual(plan["clause_to_query"],[0,0,1])
        self.assertEqual(len(plan["query_request"]),2)
        self.assertTrue(plan["clause_queries"][2]["negative"])

    def test_engine_order_and_unknown(self):
        x=self.parse("@outro está pronta?; @s usa @o?; @outro está pronta?")
        kb=KnowledgeBase((Fact(self.p,"fonte"),))
        run=AthenasEngine(kb).solve(x.confirm(x.candidates[0].id))
        self.assertIs(run.status,RunStatus.VERIFIED)
        self.assertEqual([(a.query,a.status) for a in run.answer.answers],
                         [(self.r,TruthStatus.UNKNOWN),(self.p,TruthStatus.SUPPORTED)])

    def test_global_abstention_no_partial_answers(self):
        x=self.parse("@outro está pronta?; @s usa @o?")
        kb=KnowledgeBase((Fact(self.p,"fonte"),Fact(self.py,"outra")))
        run=AthenasEngine(kb,limits=InferenceLimits(max_facts=1)).solve(x.confirm(x.candidates[0].id))
        self.assertIs(run.status,RunStatus.ABSTAINED);self.assertIsNone(run.answer)


class AcceptanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("evaluate_composition",ROOT/"experiments"/"evaluate_composition.py")
        cls.suite=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.suite)
        cls.results=cls.suite.evaluate();cls.report=json.loads(cls.suite.OUT.read_text(encoding="utf-8"))

    def test_acceptance_counts(self):
        c=self.results["counts"]
        self.assertEqual((c["cases"],c["exact_plan_sets"],c["status_reason_correct"]),(90,90,90))
        self.assertEqual((c["expected_unique"],c["expected_ambiguous"],c["expected_unsupported"]),(36,18,36))
        self.assertEqual((c["confirmed_plans"],c["confirmed_plans_correct"],c["unsafe_plan_on_rejected"]),(120,120,0))
        self.assertEqual((c["clause_positions"],c["clause_positions_correct"],c["distinct_queries"],c["limit_rejections"]),
                         (270,270,216,9))

    def test_report_reproducible(self):
        for field in ("counts","domains","cases"):self.assertEqual(self.results[field],self.report[field])
        self.assertEqual(self.report["example_context_sha256"],hashlib.sha256((ROOT/"examples"/"diamond"/"context.json").read_bytes()).hexdigest())

    def test_real_cli(self):
        cases=self.suite.cli_acceptance()
        self.assertEqual(len(cases),17);self.assertTrue(all(x["passed"] for x in cases),cases)
        self.assertEqual(cases,self.report["cli_cases"])


if __name__=="__main__":unittest.main()
