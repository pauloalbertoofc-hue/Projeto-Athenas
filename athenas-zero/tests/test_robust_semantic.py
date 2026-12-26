import copy
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

from athenas_zero import (Entity, PortugueseLexicon, RejectBand, Relation, SelectiveSemanticModel,
    SemanticLabel, SemanticMLP, SemanticSample, feature_keys, sample_loss_and_gradient, train_semantic)

ROOT=Path(__file__).resolve().parents[1]


class RejectBandTests(unittest.TestCase):
    def test_high_inclusive_low_inclusive_uncertain(self):
        p=RejectBand(.3,.7)
        self.assertEqual(p.decide((("a",.7),("b",.29)),True),(frozenset({"a"}),None))
        self.assertEqual(p.decide((("a",.7),("b",.3)),True),(frozenset(),"uncertain_score_band"))

    def test_uncertainty_does_not_return_partial_labels(self):
        p=RejectBand(.25,.8)
        self.assertEqual(p.decide((("a",.99),("b",.6)),True),(frozenset(),"uncertain_score_band"))

    def test_multilabel_retained(self):
        p=RejectBand(.3,.7)
        self.assertEqual(p.decide((("a",.80),("b",.71)),True)[0],frozenset({"a","b"}))

    def test_all_below_threshold(self):
        self.assertEqual(RejectBand(.2,.8).decide((("a",.1),("b",.12)),True),
                         (frozenset(),"below_policy_threshold"))

    def test_single_threshold_equivalence(self):
        p=RejectBand(.5,.5)
        self.assertEqual(p.decide((("a",.5),("b",.49)),True)[0],frozenset({"a"}))

    def test_abstain_fallback_even_at_one(self):
        p=RejectBand(0,1,True)
        self.assertEqual(p.decide((("a",1.),),True),(frozenset(),"policy_always_abstain"))

    def test_no_lexical_support(self):
        self.assertEqual(RejectBand(.1,.9).decide((("a",.99),),False),(frozenset(),"no_known_lexical_feature"))

    def test_invalid_thresholds(self):
        for args in ((-.1,.5),(.8,.2),(.1,1.1),(True,.5),(.1,float("nan")),(.3,.5,1)):
            with self.subTest(args=args),self.assertRaises(ValueError):RejectBand(*args)

    def test_invalid_scores(self):
        p=RejectBand(.3,.7)
        for scores in ((("a",.5),("a",.7)),(("a",float("nan")),),(("a",1.1),),(("not good",.6),)):
            with self.subTest(scores=scores),self.assertRaises(ValueError):p.decide(scores,True)

    def test_schema_roundtrip_strict(self):
        p=RejectBand(.25,.9)
        self.assertEqual(RejectBand.from_object(p.to_object()),p)
        with self.assertRaises(ValueError):RejectBand.from_object({"low":.1,"high":.8})
        with self.assertRaises(ValueError):RejectBand.from_object({**p.to_object(),"extra":1})


class OrderedFeatureTests(unittest.TestCase):
    def setUp(self):
        self.pos="bloqueou depois liberou o acesso"
        self.neg="liberou depois bloqueou o acesso"
        self.labels=(SemanticLabel("p",2),SemanticLabel("q",2))
        self.samples=(SemanticSample(self.pos,2,("p",)),SemanticSample(self.neg,2,()))
        self.features=tuple(sorted(feature_keys(self.pos,2,mode="ordered")|feature_keys(self.neg,2,mode="ordered")))
        self.model=SemanticMLP.initialized(self.features,self.labels,hidden=3,seed=17,feature_mode="ordered")

    def test_bag_collision_ordered_difference(self):
        self.assertEqual(feature_keys(self.pos,2),feature_keys(self.neg,2))
        self.assertNotEqual(feature_keys(self.pos,2,mode="ordered"),feature_keys(self.neg,2,mode="ordered"))
        self.assertIn("bigram:bloqueou depois",feature_keys(self.pos,2,mode="ordered"))
        self.assertIn("first:bloqueou",feature_keys(self.pos,2,mode="ordered"))

    def test_order_normalization(self):
        self.assertEqual(feature_keys(self.pos,2,mode="ordered"),feature_keys("  BLOQUEOU  DEPOIS LIBEROU O ACESSO ",2,mode="ordered"))

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):feature_keys("usa",2,mode="invented")
        with self.assertRaises(ValueError):replace(self.model,feature_mode="invented")

    def test_schema_two_roundtrip(self):
        obj=self.model.to_object()
        self.assertEqual(obj["schema"],2);self.assertEqual(obj["feature_mode"],"ordered")
        self.assertEqual(SemanticMLP.from_object(obj),self.model)

    def test_schema_two_reject_wrong_mode(self):
        obj=self.model.to_object();obj["feature_mode"]="unordered"
        with self.assertRaises(ValueError):SemanticMLP.from_object(obj)
        obj=self.model.to_object();obj["schema"]=1
        with self.assertRaises(ValueError):SemanticMLP.from_object(obj)

    def test_legacy_schema_v1_unchanged(self):
        path=ROOT/"models"/"semantic_pt_v1"/"relation_mlp_v1.json"
        raw=path.read_bytes()
        model=SemanticMLP.from_object(json.loads(raw))
        self.assertEqual(model.feature_mode,"unordered")
        regenerated=(json.dumps(model.to_object(),ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n").encode()
        self.assertEqual(raw,regenerated)

    def test_ordered_gradient_numeric(self):
        sample=self.samples[0];m=self.model;_,g=sample_loss_and_gradient(m,sample)
        j=m.features.index("first:bloqueou");eps=1e-5
        def loss(delta):
            w=[list(r) for r in m.w1];w[0][j]+=delta
            return sample_loss_and_gradient(replace(m,w1=w),sample)[0]
        self.assertAlmostEqual((loss(eps)-loss(-eps))/(2*eps),g["w1"][0][j],places=7)

    def test_training_ordered_train_only_vocab(self):
        val=(SemanticSample("palavra estranha",2,()),)
        m,_,h=train_semantic(self.samples,val,self.labels,seed=1,epochs=5,feature_mode="ordered")
        self.assertEqual(m.feature_mode,"ordered")
        self.assertNotIn("bigram:palavra estranha",m.features)
        self.assertLess(h[-1]["train_bce"],h[0]["train_bce"])


class SelectiveProposalTests(unittest.TestCase):
    def setUp(self):
        self.lex=PortugueseLexicon((Entity("a",("person",),("ana",)),
                                   Entity("b",("room",),("sala",))),
                                  (Relation("p",2,("usa",),"person","room"),Relation("q",2,("reserva",),"person","room")))
        self.model=SemanticMLP.initialized(tuple(sorted(feature_keys("usa",2,mode="ordered"))),
                    (SemanticLabel("p",2),SemanticLabel("q",2)),hidden=2,seed=1,feature_mode="ordered")
        self.model=replace(self.model,w2=((0.,0.),)*2,b2=(5.,0.))
        self.policy=RejectBand(.25,.8)

    def test_uncertain_second_label_rejects_whole(self):
        r=SelectiveSemanticModel(self.model,self.policy).propose(self.lex,"ana","usa","sala")
        self.assertEqual((r["status"],r["reason"],r["candidates"]),("abstained","uncertain_score_band",[]))

    def test_exact_positive_and_negative(self):
        model=replace(self.model,b2=(5.,-5.))
        r=SelectiveSemanticModel(model,self.policy).propose(self.lex,"ana","usa","sala",negative=True)
        self.assertEqual(r["candidates"],[{"predicate":"p","terms":["a","b"],"negative":True}])
        self.assertEqual(r["scope"],"unverified_neural_suggestions_only");self.assertNotIn("execution",r)

    def test_multilabel_proposal_preserved(self):
        m=replace(self.model,b2=(5.,5.))
        self.assertEqual(len(SelectiveSemanticModel(m,self.policy).propose(self.lex,"ana","usa","sala")["candidates"]),2)

    def test_alias_and_type_restrictions(self):
        m=replace(self.model,b2=(5.,-5.))
        p=SelectiveSemanticModel(m,self.policy)
        self.assertEqual(p.propose(self.lex,"other","usa","sala")["reason"],"unknown_entity_alias")
        self.assertEqual(p.propose(self.lex,"sala","usa","ana")["reason"],"no_compatible_proposal")

    def test_checkpoint_roundtrip_and_no_extra_fields(self):
        p=SelectiveSemanticModel(self.model,self.policy)
        self.assertEqual(SelectiveSemanticModel.from_object(json.loads(json.dumps(p.to_object()))),p)
        with self.assertRaises(ValueError):SelectiveSemanticModel.from_object({**p.to_object(),"extra":True})

    def test_fallback(self):
        p=SelectiveSemanticModel(self.model,RejectBand(0,1,True))
        self.assertEqual(p.propose(self.lex,"ana","usa","sala")["reason"],"policy_always_abstain")


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("train_robust_semantic",ROOT/"experiments"/"train_robust_semantic.py")
        cls.exp=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.exp)
        cls.labels,cls.splits,cls.old=cls.exp.load_data()
        cls.report=json.loads(cls.exp.REPORT.read_text(encoding="utf-8"))
        cls.selected=SelectiveSemanticModel.from_object(json.loads(cls.exp.CHECKPOINT.read_text(encoding="utf-8")))

    def test_split_sizes_and_groups(self):
        self.assertEqual(len(self.old),98)
        self.assertEqual({k:len(v) for k,v in self.splits.items()},{"train":70,"validation":46,"test":64})
        groups={k:{r["group"] for r,_ in v} for k,v in self.splits.items()}
        self.assertFalse(groups["train"]&groups["test"]);self.assertFalse(groups["validation"]&groups["test"])

    def test_vocab_train_only(self):
        mode=self.selected.model.feature_mode
        features=set().union(*(feature_keys(x.phrase,x.arity,mode=mode) for x in (*self.old,*(x for _,x in self.splits["train"]))))
        self.assertEqual(features,set(self.selected.model.features))

    def test_report_digests(self):
        for key,path in (("corpus_sha256",self.exp.CORPUS),("old_corpus_sha256",self.exp.OLD),
                         ("frozen_checkpoint_sha256",self.exp.FROZEN),("checkpoint_sha256",self.exp.CHECKPOINT)):
            self.assertEqual(self.report[key],hashlib.sha256(path.read_bytes()).hexdigest())

    def test_selected_metrics_reproduce(self):
        actual,rows=self.exp.measure(self.exp.cache_scores(self.selected.model,self.splits["test"]),self.selected.policy,details=True)
        self.assertEqual(actual,self.report["selected_test"])
        m=self.report["trained"][self.report["selected_index"]]
        self.assertEqual(rows,m[m["selected_policy"]]["test_rows"])
        self.assertEqual((actual["exact"],actual["ood_false_accept"],actual["supported_exact"],actual["accepted_wrong"],actual["accepted"]),
                         (37,13,18,16,34))

    def test_validation_selection_and_failed_transfer(self):
        entries=self.report["trained"]
        expected=max(range(len(entries)),key=lambda i:(self.exp.utility(entries[i]["selected_validation"]),
                    -entries[i]["parameters"],-entries[i]["history"][entries[i]["best_epoch"]]["validation_bce"],-entries[i]["seed"]))
        self.assertEqual(expected,self.report["selected_index"])
        self.assertTrue(self.exp.feasible(entries[expected]["selected_validation"]))
        self.assertFalse(self.exp.feasible(self.report["selected_test"]))
        self.assertFalse(self.report["transfer_limits_passed"])

    def test_frozen_reproduction(self):
        model=SemanticMLP.from_object(json.loads(self.exp.FROZEN.read_text(encoding="utf-8")))
        metrics,_=self.exp.measure(self.exp.cache_scores(model,self.splits["test"]),RejectBand(model.threshold,model.threshold))
        self.assertEqual(metrics,self.report["frozen"]["raw_test"])
        self.assertEqual(metrics["ood_false_accept"],21)

    def test_selective_risk_zero_denominator(self):
        cache=self.exp.cache_scores(self.selected.model,self.splits["validation"])
        m,_=self.exp.measure(cache,RejectBand(0,1,True))
        self.assertIsNone(m["risk"]);self.assertEqual(m["coverage"],0.);self.assertTrue(self.exp.feasible(m))

    def test_grid_selection_reproduces(self):
        entry,policy=self.exp.evaluate_model(self.selected.model,self.splits["validation"])
        self.assertEqual(policy,self.selected.policy)
        record=self.report["trained"][self.report["selected_index"]]
        self.assertEqual(entry["selected_validation"],record["selected_validation"])

    def test_cli(self):
        checks=self.exp.cli_checks(self.selected)
        self.assertTrue(all(x["passed"] for x in checks),checks);self.assertEqual(checks,self.report["cli_cases"])


if __name__=="__main__":unittest.main()
