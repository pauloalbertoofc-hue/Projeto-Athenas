"""Contracts and adversarial structured-response tests."""
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import unittest

from athenas_zero import (AthenasEngine, Answer, CausalTransformer, Draft, Fact, InferenceLimits,
                          IssueKind, KnowledgeBase, Literal, NeuralLanguageModel, NeuralPhraseRanker,
                          PhraseChoice, PhraseScore, ProofStep, QueryRequest, Rule, RunStatus,
                          Tokenizer, TruthStatus, Variable, choose_phrasing, formulations,
                          grounded_draft, review_draft)


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.a=Literal("edge",("a","b"))
        self.b=Literal("reach",("a","b"))
        self.c=Literal("reach",("a","c"))
        self.unknown=Literal("reach",("z","q"))
        self.no=Literal("reach",("b","a"))
        x,y,z=map(Variable,("x","y","z"))
        self.kb=KnowledgeBase((Fact(self.a,"source-a"),Fact(Literal("edge",("b","c")),"source-b"),
                              Fact(self.c.opposite(),"negative-c"),Fact(self.no.opposite(),"negative-only")),
            (Rule("direct",(Literal("edge",(x,y)),),Literal("reach",(x,y))),
             Rule("chain",(Literal("reach",(x,z)),Literal("edge",(z,y))),Literal("reach",(x,y)))))
        self.request=QueryRequest((self.b,self.c,self.no,self.unknown))
        self.closure=self.kb.infer()
        self.clean=grounded_draft(self.request,self.closure)

    def kinds(self,draft):
        return {i.kind for i in review_draft(self.request,draft,self.closure).issues}

    def mutate(self,index,**changes):
        answers=list(self.clean.answers);answers[index]=replace(answers[index],**changes)
        return Draft(tuple(answers))

    def test_request_contract(self):
        for q in ((),(self.b,self.b),[self.b],(Literal("reach",(Variable("x"),"y")),),
                  tuple(Literal("x",(str(n),)) for n in range(33))):
            with self.subTest(q=q),self.assertRaises(ValueError):QueryRequest(q)

    def test_draft_contract(self):
        for items in ([self.clean.answers[0]],tuple(self.clean.answers[0] for _ in range(129)),
                      (Answer(self.b,"supported",(),()),),(Answer(self.b,TruthStatus.SUPPORTED,[],()),)):
            with self.subTest(items_type=type(items)),self.assertRaises(ValueError):Draft(items)

    def test_malformed_proof_round_rejected(self):
        a=self.clean.answers[0];proof=list(a.support)
        proof[0]=replace(proof[0],round=False)
        with self.assertRaises(ValueError):self.mutate(0,support=tuple(proof))

    def test_empty_draft_review(self):
        result=review_draft(self.request,Draft(()),self.closure)
        self.assertFalse(result.approved)
        self.assertEqual(len(result.issues),4)
        self.assertEqual({i.kind for i in result.issues},{IssueKind.MISSING})

    def test_clean_all_four_statuses(self):
        self.assertEqual(tuple(a.status for a in self.clean.answers),
                         (TruthStatus.SUPPORTED,TruthStatus.CONFLICT,TruthStatus.REFUTED,TruthStatus.UNKNOWN))
        self.assertTrue(review_draft(self.request,self.clean,self.closure).approved)

    def test_negative_query_semantics(self):
        req=QueryRequest((self.no.opposite(),self.b.opposite()))
        r=AthenasEngine(self.kb).solve(req)
        self.assertEqual(tuple(a.status for a in r.answer.answers),(TruthStatus.SUPPORTED,TruthStatus.REFUTED))

    def test_missing_query(self):
        self.assertEqual(self.kinds(Draft(self.clean.answers[1:])),{IssueKind.MISSING})

    def test_extra_query(self):
        a=Answer(Literal("reach",("x","y")),TruthStatus.UNKNOWN,(),())
        self.assertEqual(self.kinds(Draft((*self.clean.answers,a))),{IssueKind.EXTRA})

    def test_duplicate_query(self):
        self.assertEqual(self.kinds(Draft((*self.clean.answers,self.clean.answers[0]))),{IssueKind.DUPLICATE})

    def test_wrong_status(self):
        self.assertEqual(self.kinds(self.mutate(0,status=TruthStatus.REFUTED)),{IssueKind.STATUS})

    def test_missing_support(self):
        self.assertEqual(self.kinds(self.mutate(0,support=())),{IssueKind.SUPPORT})

    def test_missing_refutation(self):
        self.assertEqual(self.kinds(self.mutate(1,refutation=())),{IssueKind.REFUTATION})

    def test_forged_source(self):
        p=list(self.clean.answers[0].support)
        p[0]=replace(p[0],sources=("fabricated",))
        self.assertEqual(self.kinds(self.mutate(0,support=tuple(p))),{IssueKind.SUPPORT})

    def test_forged_rule(self):
        p=list(self.clean.answers[0].support)
        p[-1]=replace(p[-1],rule="not-a-rule")
        self.assertEqual(self.kinds(self.mutate(0,support=tuple(p))),{IssueKind.SUPPORT})

    def test_forged_premise(self):
        p=list(self.clean.answers[0].support)
        p[-1]=replace(p[-1],premises=(self.unknown,))
        self.assertEqual(self.kinds(self.mutate(0,support=tuple(p))),{IssueKind.SUPPORT})

    def test_unrelated_proof_step(self):
        p=self.clean.answers[0].support+(self.clean.answers[2].refutation[0],)
        self.assertEqual(self.kinds(self.mutate(0,support=p)),{IssueKind.SUPPORT})

    def test_duplicate_proof_step(self):
        p=self.clean.answers[0].support
        self.assertEqual(self.kinds(self.mutate(0,support=(*p,p[0]))),{IssueKind.SUPPORT})

    def test_permuted_canonical_proof_accepted(self):
        p=tuple(reversed(self.clean.answers[0].support))
        self.assertTrue(review_draft(self.request,self.mutate(0,support=p),self.closure).approved)

    def test_conflict_not_erased(self):
        self.assertEqual(self.kinds(self.mutate(1,status=TruthStatus.SUPPORTED,refutation=())),
                         {IssueKind.STATUS,IssueKind.REFUTATION})

    def test_unknown_not_refutation(self):
        self.assertEqual(self.kinds(self.mutate(3,status=TruthStatus.REFUTED)),{IssueKind.STATUS})

    def test_default_retrieval_repaired_by_inference(self):
        r=AthenasEngine(self.kb).solve(self.request)
        self.assertEqual(r.status,RunStatus.VERIFIED)
        self.assertTrue(r.revised)
        self.assertEqual(r.answer,self.clean)
        self.assertTrue(r.final_review.approved)
        self.assertFalse(r.initial_review.approved)
        self.assertIn("source-a",r.render())

    def test_candidate_repaired_no_mutation(self):
        draft=self.mutate(0,support=())
        r=AthenasEngine(self.kb).solve(self.request,candidate=draft)
        self.assertEqual(r.draft,draft)
        self.assertEqual(r.answer,self.clean)
        self.assertEqual(draft.answers[0].support,())
        self.assertIn(IssueKind.SUPPORT,{i.kind for i in r.initial_review.issues})

    def test_review_disabled_repair_abstains_not_leaks(self):
        r=AthenasEngine(self.kb).solve(self.request,candidate=Draft(()),repair=False)
        self.assertEqual(r.status,RunStatus.ABSTAINED)
        self.assertIsNone(r.answer)
        self.assertEqual(r.phrases,())
        self.assertNotIn("source-a",r.render())

    def test_clean_reordered_draft_canonical_task_order(self):
        r=AthenasEngine(self.kb).solve(self.request,candidate=Draft(tuple(reversed(self.clean.answers))),repair=False)
        self.assertFalse(r.revised)
        self.assertEqual(r.answer,self.clean)

    def test_budget_abstention_even_with_clean_candidate(self):
        for limit in (InferenceLimits(max_facts=1),InferenceLimits(max_matches=1),InferenceLimits(max_rounds=1)):
            with self.subTest(limit=limit):
                r=AthenasEngine(self.kb,limits=limit).solve(self.request,candidate=self.clean)
                self.assertEqual(r.status,RunStatus.ABSTAINED)
                self.assertIsNone(r.answer)
                self.assertIsNone(r.draft)
                self.assertIn("incompleto",r.render())

    def test_no_knowledge_returns_verified_unknown(self):
        r=AthenasEngine(KnowledgeBase()).solve(self.request)
        self.assertEqual(r.status,RunStatus.VERIFIED)
        self.assertFalse(r.revised)
        self.assertTrue(all(a.status is TruthStatus.UNKNOWN for a in r.answer.answers))

    def test_ranker_status_cannot_change_answer(self):
        model=NeuralLanguageModel(Tokenizer(),window=2,embedding=2,hidden=2,seed=9)
        ranker=NeuralPhraseRanker(model)
        r=AthenasEngine(self.kb,ranker=ranker).solve(self.request)
        self.assertEqual(r.answer,self.clean)
        for a,p in zip(r.answer.answers,r.phrases):
            self.assertTrue(p.neural)
            self.assertIn(p.phrase,formulations(a.status))
            self.assertEqual(p.phrase,min(p.scores,key=lambda s:s.bits_per_byte).phrase)
        self.assertEqual(r.revised,True)

    def test_transformer_ranker_supported(self):
        m=CausalTransformer(Tokenizer(),window=2,width=2,ff_width=2)
        result=NeuralPhraseRanker(m).choose(TruthStatus.UNKNOWN)
        self.assertTrue(result.neural)
        self.assertIn(result.phrase,formulations(TruthStatus.UNKNOWN))

    def test_ranker_fallback_for_bad_choice(self):
        class BadRanker(NeuralPhraseRanker):
            def choose(self,status):return PhraseChoice(status,"injected text",(),True)
        class BrokenRanker(NeuralPhraseRanker):
            def choose(self,status):raise OverflowError("nan")
        for cls in (BadRanker,BrokenRanker):
            r=AthenasEngine(self.kb,ranker=cls(NeuralLanguageModel(Tokenizer()))).solve(self.request)
            self.assertEqual(r.answer,self.clean)
            self.assertNotIn("injected text",r.render())
            self.assertTrue(all(not p.neural for p in r.phrases))

    def test_ranker_rejects_unknown_model_and_invalid_status(self):
        with self.assertRaises(TypeError):NeuralPhraseRanker(object())
        with self.assertRaises(TypeError):choose_phrasing("unknown")

    def test_render_rejects_injected_phrase(self):
        r=AthenasEngine(self.kb).solve(self.request)
        forged=replace(r,phrases=(PhraseChoice(TruthStatus.SUPPORTED,"injected",(),False),*r.phrases[1:]))
        with self.assertRaises(ValueError):forged.render()

    def test_source_strings_escaped_in_rendering(self):
        q=Literal("p",("a",))
        r=AthenasEngine(KnowledgeBase([Fact(q,"source\nline")])).solve(QueryRequest((q,)))
        self.assertIn('source\\nline',r.render())
        self.assertNotIn("source\nline",r.render())


class IntegrationReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root=Path(__file__).resolve().parents[1]
        path=root/"experiments"/"evaluate_integration.py"
        spec=importlib.util.spec_from_file_location("evaluation_integration_v1",path)
        cls.module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=cls.module
        spec.loader.exec_module(cls.module)
        cls.report=json.loads((root/"experiments"/"results"/"integration_v1.json").read_text())
        cls.checkpoint=(root/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json").read_bytes()

    def test_checkpoint_hash_and_neural_rankings(self):
        self.assertEqual(hashlib.sha256(self.checkpoint).hexdigest(),self.report["checkpoint_sha256"])
        ranker=NeuralPhraseRanker(NeuralLanguageModel.from_json(self.checkpoint.decode("utf-8")))
        for c in self.report["neural_phrase_choices"]:
            choice=ranker.choose(TruthStatus(c["status"]))
            self.assertEqual(choice.phrase,c["phrase"])
            for observed,expected in zip(choice.scores,c["scores"]):
                self.assertAlmostEqual(observed.bits_per_byte,expected["bits_per_byte"],delta=1e-10)

    def test_reference_fixture_has_all_statuses_and_distinct_splits(self):
        m=self.module
        cases=[m.scenario(m.DEV_SEED,i,"dev") for i in range(m.DEV_CASES)]
        cases +=[m.scenario(m.TEST_SEED,i,"test") for i in range(m.TEST_CASES)]
        self.assertEqual(len({c.name for c in cases}),60)
        for c in cases:
            self.assertEqual(set(c.expected),set(TruthStatus))
            self.assertEqual(len(c.request.queries),5)

    def test_report_reproduce_all_case_status_and_faults(self):
        # Re-run both splits with deterministic template fallback to ensure
        # factual results are independent of the neural phrasing module.
        m=self.module
        for split,key,seed,count in (("dev","development",m.DEV_SEED,m.DEV_CASES),
                                     ("test","test",m.TEST_SEED,m.TEST_CASES)):
            got=m.evaluate(split,seed,count,None);expected=self.report[key]
            self.assertEqual(got["cases"],expected["cases"])
            self.assertEqual(got["faults"],expected["faults"])
            self.assertEqual(got["statuses"],expected["statuses"])
            actual=got["counts"].copy();target=expected["counts"].copy()
            self.assertEqual(actual.pop("neural_phrases"),0)
            self.assertEqual(target.pop("neural_phrases"),count*5)
            self.assertEqual(actual,target)

    def test_alternative_valid_proof_documents_false_alert(self):
        got=self.module.alternative_proof_stress()
        self.assertEqual(got,self.report["alternative_proof_stress"])
        self.assertTrue(got["independent_valid_before"])
        self.assertTrue(got["alert"])
        self.assertEqual(got["issues"],[IssueKind.SUPPORT.value])
        self.assertTrue(got["independent_valid_after"])

    def test_reference_oracle_rejects_forged_proof(self):
        m=self.module;sc=m.scenario(m.TEST_SEED,0,"test")
        clean=grounded_draft(sc.request,sc.knowledge.infer())
        for name,draft,kind in m.variants(sc,clean):
            self.assertEqual(m.quality(sc,draft),name=="clean")


if __name__=="__main__":unittest.main()
