import copy
from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest

from athenas_zero import (RecurrentCritic, RejectBand, SelectiveSemanticModel, SemanticLabel,
    SemanticMLP, SemanticReview, SemanticSample, feature_keys, proposer_fingerprint, review_labels, train_critic)
from athenas_zero.semantic_critic import critic_loss_gradient, critic_vocabulary

ROOT=Path(__file__).resolve().parents[1]


class CriticTests(unittest.TestCase):
    def setUp(self):
        self.labels=(SemanticLabel("p",2),SemanticLabel("q",2),SemanticLabel("r",1))
        self.samples=(SemanticSample("abriu fechou",2,()),SemanticSample("fechou abriu",2,("p","q")))
        self.vocab=critic_vocabulary(self.samples)
        self.model=RecurrentCritic.initialized(self.vocab,self.labels,order="sequence",width=2,seed=17)

    def test_parameter_count(self):
        self.assertEqual(self.model.parameter_count,2*len(self.vocab)+4+2+3*5)

    def test_matched_order_control(self):
        sorted_model=replace(self.model,order="sorted")
        self.assertEqual(sorted_model.encode(self.samples[0].phrase),sorted_model.encode(self.samples[1].phrase))
        self.assertEqual(sorted_model.scores(self.samples[0].phrase,2),sorted_model.scores(self.samples[1].phrase,2))
        self.assertNotEqual(self.model.encode(self.samples[0].phrase),self.model.encode(self.samples[1].phrase))
        self.assertNotEqual(self.model.scores(self.samples[0].phrase,2),self.model.scores(self.samples[1].phrase,2))
        self.assertEqual(self.model.parameter_count,sorted_model.parameter_count)

    def test_gradients_all_weights(self):
        sample=self.samples[1];loss,grad=critic_loss_gradient(self.model,sample)
        self.assertGreater(loss,0)
        eps=1e-5
        for name in ("w","u","b","v","c"):
            original=getattr(self.model,name)
            matrix=name in ("w","u","v")
            for i,row in enumerate(original):
                for j in range(len(row) if matrix else 1):
                    def shifted(sign):
                        value=[list(r) for r in original] if matrix else list(original)
                        if matrix:value[i][j]+=sign*eps
                        else:value[i]+=sign*eps
                        return critic_loss_gradient(replace(self.model,**{name:value}),sample)[0]
                    numeric=(shifted(1)-shifted(-1))/(2*eps)
                    exact=grad[name][i][j] if matrix else grad[name][i]
                    self.assertAlmostEqual(numeric,exact,places=7,msg=(name,i,j))

    def test_wrong_arity_excluded(self):
        _,g=critic_loss_gradient(self.model,self.samples[1])
        self.assertEqual(g["v"][2],(0.,)*4)
        self.assertEqual(g["c"][2],0.)
        self.assertEqual([p for p,_ in self.model.scores("abriu",1)[0]],["r"])
        with self.assertRaises(ValueError):self.model.scores("abriu",True)
        with self.assertRaises(ValueError):critic_loss_gradient(self.model,SemanticSample("abriu",2,("r",)))

    def test_unknown_lexical(self):
        self.assertFalse(self.model.scores("zzqzx",2)[1])
        self.assertTrue(self.model.scores("abriu",2)[1])

    def test_normalization(self):
        self.assertEqual(self.model.encode("ABRIU  FECHOU"),self.model.encode("abriu fechou"))

    def test_strict_roundtrip(self):
        obj=self.model.to_object()
        self.assertEqual(RecurrentCritic.from_object(json.loads(json.dumps(obj))),self.model)
        for modified in ({**obj,"schema":True},{**obj,"kind":"other"},{**obj,"extra":3},{**obj,"order":"unknown"},
                         {**obj,"features":list(reversed(obj["features"]))},{**obj,"u":[[1.]]},{**obj,"c":[0.,float("nan"),0.]}):
            with self.subTest(modified=modified),self.assertRaises(ValueError):RecurrentCritic.from_object(modified)

    def test_train_seed_and_train_only_features(self):
        val=(SemanticSample("zanzibar",2,()),)
        args=dict(order="sequence",width=2,seed=19,epochs=4,rate=.1)
        a=train_critic(self.samples,val,self.labels,**args)
        b=train_critic(self.samples,val,self.labels,**args)
        self.assertEqual(a,b)
        m,epoch,history=a
        self.assertNotIn("w:zanzibar",m.features)
        self.assertEqual(m.features,self.vocab)
        self.assertEqual(history[epoch]["validation_bce"],min(h["validation_bce"] for h in history))
        self.assertEqual(len(history),5)

    def test_invalid_train_budget(self):
        for kw in ({"epochs":0},{"rate":0.},{"clip":float("inf")},{"width":0}):
            args=dict(order="sequence",width=2,seed=17,epochs=1)
            args.update(kw)
            with self.subTest(kw=kw),self.assertRaises(ValueError):train_critic(self.samples,self.samples,self.labels,**args)


class GateTests(unittest.TestCase):
    def test_complete_agreement(self):
        self.assertEqual(review_labels(("a","b"),(("a",.9),("b",.8)),True,RejectBand(.2,.8)),(frozenset({"a","b"}),None))
    def test_extra_label_blocks(self):
        self.assertEqual(review_labels(("a",),(("a",.9),("b",.9)),True,RejectBand(.2,.8))[0],frozenset())
    def test_partial_label_blocks(self):
        self.assertEqual(review_labels(("a","b"),(("a",.9),("b",.1)),True,RejectBand(.2,.8))[0],frozenset())
    def test_uncertainty_blocks_all(self):
        self.assertEqual(review_labels(("a",),(("a",.9),("b",.5)),True,RejectBand(.2,.8)),(frozenset(),"critic_uncertain_score_band"))
    def test_no_rescue(self):
        self.assertEqual(review_labels((),(("a",.99),),True,RejectBand(.2,.8)),(frozenset(),"proposer_abstained"))
    def test_no_lexical(self):
        self.assertEqual(review_labels(("a",),(("a",.99),),False,RejectBand(.2,.8))[0],frozenset())
    def test_fallback(self):
        self.assertEqual(review_labels(("a",),(("a",1.),),True,RejectBand(0.,1.,True))[0],frozenset())


class ArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("experiment_015",ROOT/"experiments/train_semantic_critic.py")
        cls.e=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.e)
        cls.report=json.loads(cls.e.REPORT.read_text())
        cls.review=SemanticReview.from_object(json.loads(cls.e.CHECKPOINT.read_text()))
        cls.proposer=SelectiveSemanticModel.from_object(json.loads(cls.e.PROPOSER.read_text()))

    def test_review_roundtrip_and_bound_proposer(self):
        self.assertEqual(SemanticReview.from_object(self.review.to_object()),self.review)
        self.assertEqual(self.review.proposer_sha256,proposer_fingerprint(self.proposer))
        altered=replace(self.proposer,policy=RejectBand(.9,.9))
        with self.assertRaises(ValueError):self.review.review(altered,None,"x","usa","y")
        with self.assertRaises(ValueError):replace(self.review,proposer_sha256="bad")
        with self.assertRaises(ValueError):SemanticReview.from_object({**self.review.to_object(),"schema":False})

    def test_artifact_hashes(self):
        self.assertEqual(hashlib.sha256(self.e.CHECKPOINT.read_bytes()).hexdigest(),self.report["checkpoint_sha256"])
        self.assertEqual(hashlib.sha256(self.e.CORPUS.read_bytes()).hexdigest(),self.report["corpus_sha256"])
        self.assertEqual(hashlib.sha256(self.e.PROPOSER.read_bytes()).hexdigest(),self.report["proposer_file_sha256"])

    def test_data_partition(self):
        labels,splits,old=self.e.load_data()
        self.assertEqual(len(old),168)
        self.assertEqual({k:len(v) for k,v in splits.items()},{"train":64,"validation":40,"calibration":56,"test":76})
        self.assertEqual(set(labels),set(self.review.critic.labels))

    def test_selection_validation_only(self):
        entries=self.report["entries"]
        i=self.report["selected_index"]
        self.assertEqual(i,min(range(len(entries)),key=lambda i:(entries[i]["validation_bce"],entries[i]["seed"],entries[i]["order"])))
        self.assertEqual(len({e["parameters"] for e in entries}),1)
        self.assertTrue(all(e["validation_bce"]==min(h["validation_bce"] for h in e["history"]) for e in entries))

    def test_calibration_and_test_reproduce(self):
        _,splits,_=self.e.load_data()
        (policy,cal),_=self.e.calibrate(self.e.cache(self.proposer,self.review.critic,splits["calibration"]))
        self.assertEqual(policy,self.review.policy)
        self.assertTrue(self.e.feasible(cal))
        test=self.e.cache(self.proposer,self.review.critic,splits["test"])
        baseline,_=self.e.metrics(test)
        reviewed,rows=self.e.metrics(test,self.review.policy,details=True)
        self.assertEqual(baseline,self.report["baseline_test"])
        self.assertEqual(reviewed,self.report["selected_test"])
        self.assertEqual(self.e.grouped_bootstrap(rows),self.report["bootstrap"]["review"])
        self.assertEqual(reviewed["new_labels_introduced"],0)
        self.assertFalse(self.report["transfer_limits_passed"])

    def test_real_cli(self):
        cases=self.e.cli_checks(self.review,self.proposer)
        self.assertEqual(cases,self.report["cli_cases"])
        self.assertTrue(all(x["passed"] for x in cases))


if __name__=="__main__":unittest.main()
