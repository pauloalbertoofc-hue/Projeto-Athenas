"""E-020 analytic/finite-difference, representation, serialization and atomic scope review tests."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from athenas_zero import (AttentiveScope, ConditionalEvents, EventPolicy, ModalityPolicy, ModalitySample,
    ScopeLinear, ScopeEvents, SequencePolicy, TemporalContract, scope_features, token_features,
    scope_loss_gradient, train_scope)
from athenas_zero.modality import MODALITIES, ModalEvents
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]


class ScopeRepresentation(unittest.TestCase):
    def test_prefix_invariant_suffix(self):
        self.assertEqual(scope_features("selou a licença","prefix"),
                         scope_features("selou a licença segundo relatos","prefix"))
    def test_global_sees_suffix(self):
        self.assertIn("w:relatos",scope_features("selou a licença segundo relatos","global"))
        self.assertNotIn("w:relatos",scope_features("selou a licença segundo relatos","prefix"))
    def test_global_bag_order_invariance(self):
        self.assertEqual(scope_features("talvez selou a licença","global"),
                         scope_features("selou a licença talvez","global"))
    def test_relative_position(self):
        a=scope_features("talvez selou a licença","relative")
        b=scope_features("selou a licença talvez","relative")
        self.assertIn("r:first:w:talvez",a);self.assertIn("r:last:w:talvez",b);self.assertNotEqual(a,b)
    def test_token_context_and_position(self):
        a=token_features("selou talvez a licença")
        self.assertEqual(len(a),4);self.assertIn("pos:first",a[0]);self.assertIn("pos:last",a[-1])
        self.assertIn("prev:selou talvez",a[1]);self.assertIn("next:talvez a",a[1])
    def test_reserved_scope(self):
        for text in ("não selou","selou depois liberou","e",""):
            with self.subTest(text=text),self.assertRaises(ValueError):token_features(text)
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):scope_features("selou","bad")


class ScopeMath(unittest.TestCase):
    def test_linear_gradient(self):
        m=ScopeLinear("global",("w:a","w:selou","w:talvez"),
             ((.1,.2,.3),(.4,.5,.6),(.7,.8,.9),(.3,.2,.1)),(.1,.2,.3,.4))
        x=ModalitySample("selou a licença","asserted");loss,g=scope_loss_gradient(m,x)
        self.assertAlmostEqual(loss,-math.log(m.scores(x.text)[0]["asserted"]))
        for i in range(4):
            for j in range(3):
                def f(d):
                    w=[list(r) for r in m.w];w[i][j]+=d
                    return scope_loss_gradient(replace(m,w=w),x)[0]
                self.assertAlmostEqual(g["w"][i][j],(f(1e-6)-f(-1e-6))/2e-6,places=7)
        self.assertTrue(all(r[2]==0. for r in g["w"]))
    def test_attention_gradient_all_parameters(self):
        m=AttentiveScope.initialized(("pos:first","pos:last","w:selou","w:talvez","w:unused"),width=2,seed=17)
        x=ModalitySample("selou talvez selou","uncertain");loss,g=scope_loss_gradient(m,x)
        self.assertAlmostEqual(loss,-math.log(m.scores(x.text)[0]["uncertain"]))
        for key in ("w","b","q","v","c"):
            value=getattr(m,key)
            if key in ("w","v"):
                for i,row in enumerate(value):
                    for j,_ in enumerate(row):
                        def f(d):
                            a=[list(r) for r in value];a[i][j]+=d
                            return scope_loss_gradient(replace(m,**{key:a}),x)[0]
                        self.assertAlmostEqual(g[key][i][j],(f(1e-6)-f(-1e-6))/2e-6,places=7,msg=(key,i,j))
            else:
                for j,_ in enumerate(value):
                    def f(d):
                        a=list(value);a[j]+=d
                        return scope_loss_gradient(replace(m,**{key:a}),x)[0]
                    self.assertAlmostEqual(g[key][j],(f(1e-6)-f(-1e-6))/2e-6,places=7,msg=(key,j))
        self.assertTrue(all(row[-1]==0. for row in g["w"]))
    def test_attention_distribution(self):
        m=AttentiveScope.initialized(("pos:first","pos:last","w:selou","w:talvez"),width=3,seed=4)
        p,k,a=m.inspect("selou talvez")
        self.assertTrue(k);self.assertAlmostEqual(sum(p.values()),1.);self.assertAlmostEqual(sum(a),1.)
        self.assertEqual(len(a),2);self.assertTrue(all(x>0. for x in a))
    def test_attention_position_only_not_lexical(self):
        m=AttentiveScope.initialized(("pos:first","pos:last","pos:middle"),width=2,seed=1)
        _,known,_=m.inspect("zzxx qzx");self.assertFalse(known)
    def test_uniform_attention_zero_query(self):
        m=AttentiveScope.initialized(("w:selou","w:talvez"),width=2,seed=3)
        p,k,a=replace(m,q=(0.,0.)).inspect("selou talvez")
        self.assertEqual(a,(.5,.5))
    def test_stable_logits(self):
        m=ScopeLinear("global",("w:selou",),((0.,),)*4,(700.,-700.,0.,0.))
        loss,g=scope_loss_gradient(m,ModalitySample("selou","intention"))
        self.assertTrue(math.isfinite(loss));self.assertGreater(loss,1000.)
    def test_parameter_counts(self):
        f=("w:a","w:selou");m=AttentiveScope.initialized(f,width=3,seed=2)
        self.assertEqual(m.parameter_count,3*(2+6)+4)
        self.assertEqual(ScopeLinear("global",f,((0.,0.),)*4,(0.,)*4).parameter_count,12)
    def test_train_all_modes_reproducible(self):
        tr=tuple(ModalitySample(t,k) for t,k in zip(("selou a licença","planejou selar","selou segundo relatos","selou talvez"),MODALITIES))*3
        for mode in ("prefix","global","relative","attention"):
            with self.subTest(mode=mode):
                a=train_scope(tr,tr,mode=mode,seed=17,epochs=10,width=3)
                b=train_scope(tr,tr,mode=mode,seed=17,epochs=10,width=3)
                self.assertEqual(a,b)
                self.assertLess(a[2][a[1]]["validation_ce"],a[2][0]["validation_ce"])
    def test_vocab_ignores_validation(self):
        tr=tuple(ModalitySample(t,k) for t,k in zip(("selou","planejou","relatou","talvez"),MODALITIES))
        for mode in ("relative","attention"):
            m,_,_=train_scope(tr,(ModalitySample("zzqzx","asserted"),),mode=mode,seed=1,epochs=1,width=2)
            self.assertNotIn("w:zzqzx",m.features)


class ScopeContracts(unittest.TestCase):
    def setUp(self):
        self.contract=TemporalContract.from_object(json.loads((ROOT/"examples/temporal/contract.json").read_text()))
        self.backbone=ConditionalEvents.from_object(json.loads((ROOT/"models/event_pt_v2/factored_events_v1.json").read_text()))
        self.old=ModalEvents.from_object(json.loads((ROOT/"models/event_pt_v3/subword_modality_v1.json").read_text()))
        self.linear=ScopeLinear("global",("w:relatos","w:selou"),((0.,8.),(0.,0.),(8.,0.),(0.,0.)),(0.,)*4)
        self.review=ScopeEvents(self.linear,ModalityPolicy(.8),EventPolicy(.5,.2),SequencePolicy(0.),_digest(self.backbone.to_object()))
    def test_linear_roundtrip(self):
        self.assertEqual(ScopeLinear.from_object(json.loads(json.dumps(self.linear.to_object()))),self.linear)
    def test_attention_roundtrip(self):
        m=AttentiveScope.initialized(("w:selou","w:talvez"),width=3,seed=1)
        self.assertEqual(AttentiveScope.from_object(json.loads(json.dumps(m.to_object()))),m)
        c=replace(self.review,modality=m)
        self.assertEqual(ScopeEvents.from_object(json.loads(json.dumps(c.to_object()))),c)
    def test_wrong_model_schema(self):
        o=self.linear.to_object();o["schema"]=True
        with self.assertRaises(ValueError):ScopeLinear.from_object(o)
        with self.assertRaises(ValueError):ScopeEvents.from_object(self.old.to_object())
    def test_invalid_features(self):
        with self.assertRaises(ValueError):replace(self.linear,features=("w:selou","w:relatos"))
        with self.assertRaises(ValueError):replace(self.linear,b=(float("nan"),0.,0.,0.))
    def test_attention_bad_shape(self):
        m=AttentiveScope.initialized(("w:selou","w:talvez"),width=3,seed=1)
        with self.assertRaises(ValueError):replace(m,q=(0.,))
    def test_alias_and_scope(self):
        o=self.review.interpret(self.backbone,self.contract,"liberou o acesso",2)
        self.assertEqual(o["terminal"]["access"],"active")
        self.assertEqual(o["trace"][0]["recognition"],{"source":"declared"})
        self.assertEqual(o["recognition_scope"],"experimental_full_segment_modality_review_only")
    def test_shared_historical_scope_unchanged(self):
        o=self.old.interpret(self.backbone,self.contract,"liberou o acesso",2)
        self.assertEqual(o["recognition_scope"],"experimental_modality_review_only")
        self.assertEqual(o["terminal"]["access"],"active")
    def test_unknown_no_partial(self):
        o=self.review.interpret(self.backbone,self.contract,"liberou o acesso depois zzqzz",2)
        self.assertIsNone(o["terminal"]);self.assertEqual(o["trace"],[])
    def test_suffix_modal_veto(self):
        o=self.review.interpret(self.backbone,self.contract,"liberou o acesso depois selou a licença segundo relatos",2)
        self.assertIsNone(o["terminal"]);self.assertEqual(o["learned_rejection"],"nonasserted_or_ambiguous")
    def test_hash_mismatch(self):
        with self.assertRaises(ValueError):self.review.interpret(replace(self.backbone,sequence_policy=SequencePolicy(.5)),self.contract,"liberou o acesso",2)
    def test_contract_mismatch(self):
        with self.assertRaises(ValueError):self.review.interpret(self.backbone,replace(self.contract,aliases=self.contract.aliases[::-1]),"liberou o acesso",2)
    def test_no_execution(self):
        o=self.review.interpret(self.backbone,self.contract,"liberou o acesso",2)
        self.assertFalse({"execution","confirmation","selected_id","candidates"}&set(o))
