"""E-025 exact-set guard: calculus, group closure, and fail-closed API."""
import json,unittest
from dataclasses import replace
from pathlib import Path
from athenas_zero.completeness import (GuardSample,CompletenessNet,GuardPolicy,CompletenessGuard,
    guard_features,gradient,train_guard,sigmoid,bce,upstream,guarded_result)
from athenas_zero.structured_scope import subset_options,SetPolicy,StructuredProposer,reviewed_result
from athenas_zero.portuguese import _digest
from athenas_zero import ContextProposer
from test_structured_scope import fixture,G,C,DECL,ROOT

class MathTests(unittest.TestCase):
    def test_sigmoid_extremes(self):
        self.assertEqual(sigmoid(-1000),0);self.assertEqual(sigmoid(1000),1)
    def test_bce_extremes(self):
        self.assertEqual(bce(-1000,1),1000);self.assertEqual(bce(1000,0),1000)
    def test_weighted_gradient(self):
        m=CompletenessNet("competitive",("a","b"),(.7,-.1),-.4)
        s=GuardSample(("a","b","unknown"),1,.25);loss,g,d=gradient(m,s)
        eps=1e-5
        for i in range(2):
            w=list(m.w);w[i]+=eps;plus=gradient(replace(m,w=w),s)[0]
            w[i]-=2*eps;minus=gradient(replace(m,w=w),s)[0]
            self.assertAlmostEqual(g[i],(plus-minus)/(2*eps),places=7)
        self.assertAlmostEqual(d,(gradient(replace(m,bias=m.bias+eps),s)[0]-gradient(replace(m,bias=m.bias-eps),s)[0])/(2*eps),places=7)
    def test_train_deterministic(self):
        rows=[GuardSample(("a",),1),GuardSample(("b",),0)]
        m,e,h=train_guard(rows,rows,mode="natural",seed=3,epochs=20)
        self.assertEqual((m,e,h),train_guard(rows,rows,mode="natural",seed=3,epochs=20))
        self.assertGreater(m.score(("a",)),m.score(("b",)));self.assertLess(h[e]["validation_bce"],h[0]["validation_bce"])
    def test_roundtrip(self):
        model=CompletenessNet("natural",("a",),(1.,),0.)
        self.assertEqual(model,CompletenessNet.from_object(model.to_object()))
    def test_bad_weights(self):
        with self.assertRaises(ValueError):CompletenessNet("competitive",("a",),(float("nan"),),0.)
    def test_bad_label(self):
        with self.assertRaises(ValueError):GuardSample(("a",),True)
    def test_bad_weight(self):
        with self.assertRaises(ValueError):GuardSample(("a",),1,0.)
    def test_bad_policy(self):
        for x in (-1,1.1,float("nan"),True):
            with self.assertRaises(ValueError):GuardPolicy(x)
    def test_disabled(self):
        self.assertFalse(GuardPolicy(0.,True).accepts(1.))
    def test_threshold_inclusive(self):
        self.assertTrue(GuardPolicy(.5).accepts(.5));self.assertFalse(GuardPolicy(.5).accepts(.49))

class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.t,self.e=fixture();self.o=subset_options(self.t,self.e,"additive");self.p=(.1,.2,.3,.4);self.policy=SetPolicy(.1,0.)
    def test_features_deterministic(self):
        f=guard_features(self.t,self.e,self.e,self.o,self.p,3,self.policy)
        self.assertEqual(f,tuple(sorted(set(f))))
        self.assertIn("selected:2",f);self.assertIn("missing:0",f)
    def test_omitted_features(self):
        f=guard_features(self.t,self.e,self.e,self.o,self.p,1,self.policy)
        self.assertIn("selected:1",f);self.assertTrue(any(k.startswith("omitted:lex:") for k in f))
    def test_reference_missing(self):
        g=self.e["groups"][:1];e={**self.e,"groups":g,"trees":g[0][1]}
        f=guard_features(self.t,self.e,e,subset_options(self.t,e,"additive"),(.2,.8),1,self.policy)
        self.assertIn("missing:1",f);self.assertTrue(any(k.startswith("absent:lex:") for k in f))
    def test_never_score_reject(self):
        with self.assertRaises(ValueError):guard_features(self.t,self.e,self.e,self.o,self.p,0,self.policy)
    def test_partial_group_fails(self):
        group=next(g for g in self.e["groups"] if len(g[1])==2)
        o=(((),{}),((group[1][0].signature,),{}))
        with self.assertRaisesRegex(ValueError,"group-closed"):guard_features(self.t,self.e,self.e,o,(.2,.8),1,self.policy)
    def test_no_annotation_in_features(self):
        f=guard_features(self.t,self.e,self.e,self.o,self.p,3,self.policy)
        self.assertFalse(any(k.startswith(("gold","label","scenario","topology")) for k in f))

class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(p):return json.loads((ROOT/p).read_text())
        cls.gen=ContextProposer.from_object(read("models/context_scope_pt_v1/context_multi_v1.json"))
        cls.rev=StructuredProposer.from_object(read("models/structured_scope_pt_v1/additive_review_v1.json"))
        cls.model=CompletenessNet("competitive",("bias",),(0.,),0.)
        cls.guard=CompletenessGuard(cls.model,GuardPolicy(.9),_digest(cls.gen.to_object()),_digest(cls.rev.to_object()),_digest(G.to_object()))
    def test_roundtrip(self):self.assertEqual(self.guard,CompletenessGuard.from_object(self.guard.to_object()))
    def test_hash_mismatch(self):
        with self.assertRaisesRegex(ValueError,"mismatch"):replace(self.guard,reviewer_sha256="0"*64).propose(G,C,self.gen,self.rev,"liberou o acesso")
    def test_declared_route_not_gated(self):
        o=self.guard.propose(G,C,self.gen,self.rev,"liberou o acesso")
        self.assertEqual(o["source"],"declared");self.assertEqual(o["status"],"proposed");self.assertIsNone(o["guard_score"])
    def test_no_state(self):
        o=self.guard.propose(G,C,self.gen,self.rev,"liberou o acesso")
        self.assertFalse({"state","initial","terminal","trace"}&set(o))
    def test_abstain_never_add(self):
        o=self.guard.propose(G,C,self.gen,self.rev,"inventário acerca do zzqzx")
        self.assertEqual(o["status"],"abstained");self.assertEqual(o["candidates"],[])
    def test_reject_is_atomic(self):
        t,e=fixture();opt=subset_options(t,e,"additive");p=(.1,.1,.1,.7);i=3
        r=reviewed_result(t,e,opt,p,SetPolicy(.2,0.))
        o=guarded_result(t,r,e,opt,p,i,self.rev,self.model,GuardPolicy(.9))
        self.assertEqual(o["reason"],"completeness_rejected");self.assertEqual(o["candidates"],[]);self.assertEqual(o["signatures"],[])
        self.assertEqual(o["upstream_status"],"ambiguous")
    def test_accept_is_identity(self):
        t,e=fixture();opt=subset_options(t,e,"additive");p=(.1,.1,.1,.7);i=3
        r=reviewed_result(t,e,opt,p,SetPolicy(.2,0.))
        o=guarded_result(t,r,e,opt,p,i,self.rev,self.model,GuardPolicy(.3))
        self.assertEqual({k:o[k] for k in r},r)
    def test_no_public_injection(self):
        with self.assertRaises(TypeError):self.guard.propose(G,C,self.gen,self.rev,"liberou o acesso",gold=[])
