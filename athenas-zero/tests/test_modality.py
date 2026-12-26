"""E-019 numerical, serialization, contract and fail-closed regressions."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from athenas_zero import (ConditionalEvents, EventClass, EventNet, EventPolicy,
    ModalEvents, ModalityNet, ModalityPolicy, ModalitySample, SequencePolicy, State,
    TemporalContract, event_classes, temporal_fingerprint, modality_features,
    modality_loss_gradient, train_modality)
from athenas_zero.modality import MODALITIES
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]


def model(mode="word"):
    return ModalityNet(mode,("w0:planejou","w0:selou"),
        ((0.,8.),(8.,0.),(0.,0.),(0.,0.)),(0.,)*4)


def contract_and_backbone():
    c=TemporalContract.from_object(json.loads((ROOT/"examples/temporal/contract.json").read_text()))
    classes=event_classes(c)
    m=EventNet(("first:selou",),classes,((0.,),),(0.,),tuple((0.,) for _ in classes),
               tuple(12. if x==EventClass(2,"access",State.ACTIVE) else 0. for x in classes))
    return c,ConditionalEvents(m,EventPolicy(.6,.1),SequencePolicy(0.),temporal_fingerprint(c))


def reviewer():
    c,b=contract_and_backbone()
    r=ModalEvents(model(),ModalityPolicy(.8),EventPolicy(.6,.1),SequencePolicy(0.),_digest(b.to_object()))
    return c,b,r


class ModalityMath(unittest.TestCase):
    def test_prefix_position(self):
        f=modality_features("planejou selar a licença","word")
        self.assertIn("w0:planejou",f);self.assertIn("w1:selar",f)
        self.assertNotIn("w3:licença",f);self.assertIn("b0:planejou selar",f)
    def test_subword_bounded(self):
        f=modality_features("planejou selar a licença","subword")
        self.assertIn("c0:pla",f);self.assertIn("c0:^pl",f)
        self.assertTrue(modality_features("planejou selar a licença","word")<f)
    def test_no_scope_markers(self):
        for text in ("não selou a licença","selou depois liberou","", "e"):
            with self.subTest(text=text),self.assertRaises(ValueError):modality_features(text,"word")
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):modality_features("selou a licença","bogus")
    def test_softmax_distribution(self):
        p,k=model().scores("selou a licença");self.assertTrue(k)
        self.assertAlmostEqual(sum(p.values()),1.);self.assertGreater(p["asserted"],.99)
    def test_unknown_feature_flag(self):
        p,k=model().scores("zxxab");self.assertFalse(k)
        self.assertEqual(tuple(p.values()),(.25,)*4)
    def test_finite_difference_all_parameters(self):
        m=ModalityNet("word",("w0:planejou","w0:selou"),((.1,.2),(.3,.4),(.5,.6),(.7,.8)),(.1,-.2,.3,-.4))
        sample=ModalitySample("selou a licença","asserted")
        loss,g=modality_loss_gradient(m,sample)
        self.assertAlmostEqual(loss,-math.log(m.scores(sample.text)[0]["asserted"]))
        eps=1e-6
        for i in range(4):
            for j in range(2):
                def shift(d):
                    w=[list(row) for row in m.w];w[i][j]+=d
                    return modality_loss_gradient(replace(m,w=w),sample)[0]
                self.assertAlmostEqual(g["w"][i][j],(shift(eps)-shift(-eps))/(2*eps),places=7)
            def shiftb(d):
                b=list(m.b);b[i]+=d
                return modality_loss_gradient(replace(m,b=b),sample)[0]
            self.assertAlmostEqual(g["b"][i],(shiftb(eps)-shiftb(-eps))/(2*eps),places=7)
        self.assertAlmostEqual(sum(g["b"]),0.)
    def test_inactive_gradient(self):
        _,g=modality_loss_gradient(model(),ModalitySample("selou a licença","asserted"))
        self.assertTrue(all(row[0]==0. for row in g["w"]))
    def test_stable_extreme(self):
        m=replace(model(),b=(700.,-700.,0.,0.))
        loss,g=modality_loss_gradient(m,ModalitySample("selou","intention"))
        self.assertTrue(math.isfinite(loss));self.assertGreater(loss,1000.)
        self.assertTrue(all(math.isfinite(x) for x in g["b"]))
    def test_training_reproduces_and_reduces_loss(self):
        tr=[ModalitySample(t,k) for t,k in zip(("selou a licença","planejou selar","relatou que selou","talvez selou"),MODALITIES)]*4
        a=train_modality(tr,tr,mode="subword",seed=17,epochs=20,rate=.3)
        b=train_modality(tr,tr,mode="subword",seed=17,epochs=20,rate=.3)
        self.assertEqual(a,b);self.assertLess(a[2][a[1]]["validation_ce"],a[2][0]["validation_ce"])
        self.assertEqual(set(a[0].features),set().union(*(modality_features(x.text,"subword") for x in tr)))
    def test_validation_not_in_vocab(self):
        tr=[ModalitySample(t,k) for t,k in zip(("selou","planejou","relatou","talvez"),MODALITIES)]
        m,_,_=train_modality(tr,[ModalitySample("zzx","asserted")],mode="word",seed=1,epochs=1)
        self.assertNotIn("w0:zzx",m.features)
    def test_invalid_label_training(self):
        with self.assertRaises(ValueError):ModalitySample("selou","real")
        with self.assertRaises(ValueError):train_modality([ModalitySample("selou","asserted")],[ModalitySample("selou","asserted")],mode="word",seed=1)


class ModalityContracts(unittest.TestCase):
    def test_roundtrip(self):
        m=model();self.assertEqual(m,ModalityNet.from_object(json.loads(json.dumps(m.to_object()))))
        c,b,r=reviewer();self.assertEqual(r,ModalEvents.from_object(json.loads(json.dumps(r.to_object()))))
    def test_schema_fields(self):
        for value in (True,2,"1"):
            o=model().to_object();o["schema"]=value
            with self.assertRaises(ValueError):ModalityNet.from_object(o)
        o=model().to_object();o["extra"]=True
        with self.assertRaises(ValueError):ModalityNet.from_object(o)
    def test_bad_weights(self):
        for v in (float("nan"),float("inf"),True):
            with self.subTest(v=v),self.assertRaises(ValueError):replace(model(),b=(v,0.,0.,0.))
    def test_bad_features(self):
        for f in (("w0:selou","w0:planejou"),("w0:selou","w0:selou"),()):
            with self.assertRaises(ValueError):replace(model(),features=f)
    def test_policy_ties_and_no_features(self):
        p=ModalityPolicy(.1);scores={k:.25 for k in MODALITIES}
        self.assertEqual(p.decide(scores,True),(False,"nonasserted_or_ambiguous"))
        self.assertEqual(p.decide(scores,False),(False,"no_known_modality_feature"))
    def test_policy_threshold(self):
        p=ModalityPolicy(.8);scores=dict(zip(MODALITIES,(.7,.1,.1,.1)))
        self.assertEqual(p.decide(scores,True),(False,"assertion_score_below_threshold"))
        self.assertTrue(ModalityPolicy(.7).decide(scores,True)[0])
    def test_bad_policy(self):
        for threshold in (-.1,1.1,True,float("nan")):
            with self.assertRaises(ValueError):ModalityPolicy(threshold)
        with self.assertRaises(ValueError):ModalityPolicy(0.).decide({k:.5 for k in MODALITIES},True)
    def test_alias_priority(self):
        c,b,r=reviewer();o=r.interpret(b,c,"liberou o acesso",2)
        self.assertEqual(o["terminal"]["access"],"active");self.assertEqual(o["trace"][0]["recognition"],{"source":"declared"})
    def test_accepted_novel(self):
        c,b,r=reviewer();o=r.interpret(b,c,"selou a licença",2)
        self.assertEqual(o["terminal"]["access"],"active")
        self.assertEqual(o["trace"][0]["recognition"]["source"],"learned")
        self.assertGreater(o["trace"][0]["recognition"]["modality_scores"]["asserted"],.99)
    def test_gate_modal_atomic(self):
        c,b,r=reviewer();o=r.interpret(b,c,"liberou o acesso depois planejou selar a licença",2)
        self.assertEqual(o["status"],"abstained");self.assertIsNone(o["terminal"]);self.assertEqual(o["trace"],[])
        self.assertEqual(o["learned_rejection"],"nonasserted_or_ambiguous")
    def test_unknown_reject(self):
        c,b,r=reviewer();o=r.interpret(b,c,"zzqzz",2)
        self.assertIsNone(o["terminal"]);self.assertEqual(o["learned_rejection"],"no_known_modality_feature")
    def test_downstream_ood_reject(self):
        c,b,r=reviewer();changed=replace(b,model=replace(b.model,c=(0.,)*len(b.model.c)))
        o=replace(r,backbone_sha256=_digest(changed.to_object())).interpret(changed,c,"selou a licença",2)
        self.assertIsNone(o["terminal"]);self.assertEqual(o["learned_rejection"],"insufficient_confidence_or_margin")
    def test_sequence_gate_and_alias_exception(self):
        c,b,r=reviewer();r=replace(r,sequence_policy=SequencePolicy(1.,True))
        o=r.interpret(b,c,"selou a licença",2);self.assertIsNone(o["terminal"]);self.assertEqual(o["trace"],[])
        self.assertEqual(r.interpret(b,c,"liberou o acesso",2)["terminal"]["access"],"active")
    def test_negation_identity(self):
        c,b,r=reviewer();o=r.interpret(b,c,"não selou a licença",2,{"access":"inactive"})
        self.assertEqual(o["terminal"]["access"],"inactive")
    def test_invalid_backbone_hash(self):
        c,b,r=reviewer()
        with self.assertRaises(ValueError):r.interpret(replace(b,event_policy=EventPolicy(.7,.1)),c,"liberou o acesso",2)
    def test_invalid_contract(self):
        c,b,r=reviewer();a=replace(c.aliases[0],effect=State.INACTIVE)
        with self.assertRaises(ValueError):r.interpret(b,replace(c,aliases=(a,*c.aliases[1:])),"liberou o acesso",2)
    def test_no_execution_fields(self):
        c,b,r=reviewer();o=r.interpret(b,c,"selou a licença",2)
        self.assertFalse({"execution","confirmation","selected_id","candidates"}&set(o))
