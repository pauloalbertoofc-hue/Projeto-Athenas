import hashlib
import importlib.util
import json
from dataclasses import replace
from pathlib import Path
import sys
import tempfile
import unittest

from athenas_zero import (AthenasEngine, Answer, CertificateCode, Draft, Fact, InferenceLimits,
                          KnowledgeBase, Literal, ProofStep, QueryRequest, Rule, RunStatus,
                          TruthStatus, Variable, grounded_draft, review_draft, verify_certificate)
from athenas_zero.certificate import MAX_CERTIFICATE_STEPS
from athenas_zero.cli import read_bounded
from athenas_zero.demo import demo_fixture
from athenas_zero.protocol import (certificate_from_object, certificate_to_object, draft_from_object,
    draft_to_object, literal_from_object, parse_json, proof_from_object, request_from_object,
    request_to_object, result_to_object)


class CertificateTests(unittest.TestCase):
    def setUp(self):
        self.kb,self.request,self.candidate,self.root,self.proof=demo_fixture()
        self.closure=self.kb.infer()

    def check(self,proof,code,root=None,kb=None):
        result=verify_certificate(kb or self.kb,root or self.root,tuple(proof))
        self.assertFalse(result.valid)
        self.assertEqual(result.issues[0].code,code)

    def test_alternative_proof_and_step_order(self):
        a=verify_certificate(self.kb,self.root,self.proof)
        b=verify_certificate(self.kb,self.root,tuple(reversed(self.proof)))
        self.assertTrue(a.valid);self.assertTrue(b.valid);self.assertEqual(a.checked_steps,4)
        self.assertNotEqual(self.closure.query(self.root).support,self.proof)

    def test_both_polarities_can_have_valid_certificates(self):
        self.assertTrue(verify_certificate(self.kb,self.root.opposite(),self.candidate.answers[0].refutation).valid)
        self.assertEqual(self.closure.query(self.root).status,TruthStatus.CONFLICT)

    def test_empty_is_not_proof_of_absence(self):
        self.check((),CertificateCode.EMPTY)

    def test_missing_root(self):
        self.check(self.proof[:-1],CertificateCode.ROOT)

    def test_step_limit(self):
        r=verify_certificate(self.kb,self.root,self.proof,max_steps=3)
        self.assertEqual(r.issues[0].code,CertificateCode.LIMIT)
        for limit in (0,True,MAX_CERTIFICATE_STEPS+1):
            with self.subTest(limit=limit),self.assertRaises(ValueError):
                verify_certificate(self.kb,self.root,self.proof,max_steps=limit)

    def test_duplicate(self):
        self.check((*self.proof,self.proof[0]),CertificateCode.DUPLICATE)

    def test_malformed_rank(self):
        self.check((replace(self.proof[0],round=False),*self.proof[1:]),CertificateCode.MALFORMED)

    def test_forged_source(self):
        self.check((replace(self.proof[0],sources=("forged",)),*self.proof[1:]),CertificateCode.SOURCE)

    def test_source_cannot_be_borrowed_from_other_literal(self):
        self.check((replace(self.proof[0],sources=self.proof[1].sources),*self.proof[1:]),CertificateCode.SOURCE)

    def test_duplicate_and_empty_source(self):
        for sources in ((),self.proof[0].sources*2):
            self.check((replace(self.proof[0],sources=sources),*self.proof[1:]),CertificateCode.SOURCE)

    def test_valid_subset_of_sources_is_accepted(self):
        q=Literal("p",("a",));kb=KnowledgeBase((Fact(q,"one"),Fact(q,"two")))
        proof=(ProofStep(q,("two",),None,(),0),)
        self.assertTrue(verify_certificate(kb,q,proof).valid)

    def test_unknown_rule(self):
        self.check((*self.proof[:-1],replace(self.proof[-1],rule="forged")),CertificateCode.RULE)

    def test_rule_step_cannot_claim_base_source(self):
        self.check((*self.proof[:-1],replace(self.proof[-1],sources=("forged",))),CertificateCode.RULE)

    def test_rule_premise_count(self):
        self.check((*self.proof[:-1],replace(self.proof[-1],premises=())),CertificateCode.RULE)

    def test_rule_premise_order(self):
        self.check((*self.proof[:-1],replace(self.proof[-1],premises=tuple(reversed(self.proof[-1].premises)))),CertificateCode.MATCH)

    def test_rule_variable_join_must_be_consistent(self):
        # reach(A,C), edge(B,D) do not share the middle variable.
        wrong=Literal("edge",("B","D"))
        self.check((*self.proof[:-1],replace(self.proof[-1],premises=(self.proof[-1].premises[0],wrong))),
                   CertificateCode.MATCH)

    def test_rule_constant_and_repeated_variable(self):
        x,z=Variable("x"),Variable("z")
        rule=Rule("r",(Literal("m",(x,z,z)),Literal("flag",(x,"ok"))),Literal("p",(x,)))
        m=Literal("m",("a","1","2"));flag=Literal("flag",("a","ok"));target=Literal("p",("a",))
        kb=KnowledgeBase((Fact(m,"s"),Fact(flag,"t")),(rule,))
        proof=(ProofStep(m,("s",),None,(),0),ProofStep(flag,("t",),None,(),0),
               ProofStep(target,(),"r",(m,flag),1))
        self.check(proof,CertificateCode.MATCH,target,kb)
        matching=Literal("m",("a","1","1"));wrong_flag=Literal("flag",("a","bad"))
        kb=KnowledgeBase((Fact(matching,"s"),Fact(wrong_flag,"t")),(rule,))
        proof=(ProofStep(matching,("s",),None,(),0),ProofStep(wrong_flag,("t",),None,(),0),
               ProofStep(target,(),"r",(matching,wrong_flag),1))
        self.check(proof,CertificateCode.MATCH,target,kb)

    def test_negative_predicate_must_match_rule(self):
        p=Literal("p",("a",));q=Literal("q",("a",))
        kb=KnowledgeBase((Fact(p,"s"),),(Rule("neg",(p,),q.opposite()),))
        proof=(ProofStep(p,("s",),None,(),0),ProofStep(q,(),"neg",(p,),1))
        self.check(proof,CertificateCode.MATCH,q,kb)

    def test_missing_dependency(self):
        self.check((self.proof[1],*self.proof[2:]),CertificateCode.PREMISE)

    def test_rank_must_increase(self):
        self.check((*self.proof[:-1],replace(self.proof[-1],round=1)),CertificateCode.ORDER)

    def test_noncanonical_rank_can_be_valid(self):
        proof=(*self.proof[:2],replace(self.proof[2],round=5),replace(self.proof[3],round=9))
        self.assertTrue(verify_certificate(self.kb,self.root,proof).valid)

    def test_cycle_not_a_proof(self):
        a=Literal("a",());b=Literal("b",())
        kb=KnowledgeBase((),(Rule("ab",(a,),b),Rule("ba",(b,),a)))
        proof=(ProofStep(a,(),"ba",(b,),2),ProofStep(b,(),"ab",(a,),1))
        self.check(proof,CertificateCode.ORDER,a,kb)

    def test_unrelated_valid_fact(self):
        self.check((*self.proof,self.candidate.answers[0].refutation[0]),CertificateCode.UNRELATED)

    def test_legacy_vs_general_review(self):
        self.assertFalse(review_draft(self.request,self.candidate,self.closure).approved)
        self.assertTrue(review_draft(self.request,self.candidate,self.closure,knowledge=self.kb).approved)
        result=AthenasEngine(self.kb).solve(self.request,candidate=self.candidate,repair=False)
        self.assertEqual(result.status,RunStatus.VERIFIED);self.assertFalse(result.revised)
        self.assertEqual(result.answer,self.candidate)
        self.assertIs(AthenasEngine(self.kb,proof_mode="canonical").solve(
            self.request,candidate=self.candidate,repair=False).status,RunStatus.ABSTAINED)

    def test_general_review_cannot_hide_opposite(self):
        a=replace(self.candidate.answers[0],status=TruthStatus.SUPPORTED,refutation=())
        draft=Draft((a,*self.candidate.answers[1:]))
        result=AthenasEngine(self.kb).solve(self.request,candidate=draft,repair=False)
        self.assertEqual(result.status,RunStatus.ABSTAINED)
        self.assertIsNone(result.answer)

    def test_general_review_rejects_unsupported_fake_certificate(self):
        target=self.request.queries[2]
        fake=(ProofStep(target,("invented",),None,(),0),)
        a=replace(self.candidate.answers[2],status=TruthStatus.SUPPORTED,support=fake)
        draft=Draft((*self.candidate.answers[:2],a))
        result=AthenasEngine(self.kb).solve(self.request,candidate=draft,repair=False)
        self.assertEqual(result.status,RunStatus.ABSTAINED)

    def test_bad_proof_mode_and_wrong_input(self):
        with self.assertRaises(ValueError):AthenasEngine(self.kb,proof_mode="anything")
        with self.assertRaises(TypeError):verify_certificate(self.kb,self.root,list(self.proof))
        with self.assertRaises(TypeError):verify_certificate(self.kb,Literal("x",(Variable("x"),)),self.proof)


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.kb,self.req,self.draft,self.root,self.proof=demo_fixture()

    def test_request_roundtrip(self):
        self.assertEqual(request_from_object(parse_json(json.dumps(request_to_object(self.req)))),self.req)

    def test_candidate_roundtrip(self):
        self.assertEqual(draft_from_object(parse_json(json.dumps(draft_to_object(self.draft)))),self.draft)

    def test_certificate_roundtrip(self):
        self.assertEqual(certificate_from_object(certificate_to_object(self.root,self.proof)),(self.root,self.proof))

    def test_duplicate_key_nested(self):
        with self.assertRaises(ValueError):parse_json('{"a":{"b":1,"b":2}}')

    def test_nonfinite_constant_exponent(self):
        for value in ('NaN','Infinity','-Infinity','1e999'):
            with self.subTest(value=value),self.assertRaises(ValueError):parse_json(value)

    def test_surrogate_rejected(self):
        with self.assertRaises(UnicodeError):parse_json('"\\ud800"')

    def test_bad_literals_rejected(self):
        for row in ({"predicate":"p","terms":[{"variable":"x"}],"negative":False},
                    {"predicate":"p","terms":["a"],"negative":0},
                    {"predicate":"p","terms":["a"],"negative":False,"extra":1}):
            with self.subTest(row=row),self.assertRaises((ValueError,TypeError)):literal_from_object(row)

    def test_bad_request_schema(self):
        for schema in (True,2,"1"):
            with self.subTest(schema=schema),self.assertRaises(ValueError):
                request_from_object({**request_to_object(self.req),"schema":schema})

    def test_malformed_certificate_step(self):
        obj=certificate_to_object(self.root,self.proof)["proof"];obj[0]["round"]=False
        with self.assertRaises(ValueError):proof_from_object(obj)

    def test_result_contains_only_verified_answer(self):
        r=AthenasEngine(self.kb).solve(self.req,candidate=self.draft)
        obj=result_to_object(r)
        self.assertEqual(obj["status"],"verified")
        self.assertEqual(draft_from_object(obj["verified_answer"]),self.draft)
        self.assertNotIn("draft",obj)
        self.assertTrue(obj["final_review"]["approved"])

    def test_abstention_serializes_no_answer_or_phrases(self):
        r=AthenasEngine(self.kb,limits=InferenceLimits(max_facts=1)).solve(self.req,candidate=self.draft)
        obj=result_to_object(r);self.assertIsNone(obj["verified_answer"])
        self.assertEqual(obj["status"],"abstained");self.assertEqual(obj["phrases"],[])

    def test_bounded_file_read(self):
        from athenas_zero.protocol import MAX_INPUT_BYTES
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"too_big";p.write_bytes(b"x"*(MAX_INPUT_BYTES+1))
            with self.assertRaises(ValueError):read_bounded(p)

    def test_example_files_match_demo(self):
        p=Path(__file__).resolve().parents[1]/"examples"/"diamond"
        self.assertEqual(KnowledgeBase.load(p/"base.json"),self.kb)
        self.assertEqual(request_from_object(parse_json((p/"request.json").read_text())),self.req)
        self.assertEqual(draft_from_object(parse_json((p/"candidate.json").read_text())),self.draft)
        self.assertEqual(certificate_from_object(parse_json((p/"certificate.json").read_text())),(self.root,self.proof))


class PrototypeReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(__file__).resolve().parents[1]
        spec=importlib.util.spec_from_file_location("prototype_acceptance_v1",cls.root/"experiments"/"evaluate_prototype.py")
        cls.module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=cls.module
        spec.loader.exec_module(cls.module)
        cls.report=json.loads((cls.root/"experiments"/"results"/"prototype_v1.json").read_text())

    def test_all_cases_reproduced_against_report(self):
        got=self.module.evaluate()
        for field in ("counts","domains","cases"):self.assertEqual(got[field],self.report[field])
        c=got["counts"]
        self.assertEqual(c["correct_statuses"],c["queries"])
        self.assertEqual(c["general_alternative_accepted"],c["alternative_candidates"])

    def test_cli_subprocess_acceptance_reproduced(self):
        cases=self.module.cli_acceptance()
        self.assertEqual(cases,self.report["cli_cases"])
        self.assertTrue(all(c["passed"] for c in cases))

    def test_checkpoint_unchanged(self):
        self.assertEqual(hashlib.sha256((self.root/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json").read_bytes()).hexdigest(),
                         self.report["checkpoint_sha256"])


if __name__=="__main__":unittest.main()
