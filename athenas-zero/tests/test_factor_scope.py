"""E-027 local invariance, learned frame support and fail-closed proposal."""
import unittest
from dataclasses import replace
from athenas_zero.factor_scope import (local_features,frame_key,frame_features,build_support,FrameGate,
    factor_cache,factor_roles,factor_envelope,factor_options,factor_guard_features,factor_result,FactorScopeProposer)
from athenas_zero.recovery import LABELS,RoleNet,role_features
from athenas_zero.completeness import CompletenessNet,GuardPolicy
from athenas_zero.structured_scope import SetNet,SetPolicy
from athenas_zero.implicit_scope import flat_tokens
from athenas_zero.portuguese import _digest
from test_structured_scope import G,C,DECL

W=tuple("autorizara a passagem no jardim".split())
FOIL=tuple("autorizara a remessa no jardim".split())
UNKNOWN=tuple("autorizara a visita no jardim".split())
def gate():
    return FrameGate(CompletenessNet("competitive",("bias",),(0.,),3.),build_support((W,tuple("confirmara a remessa no jardim".split()))),.5)
def model():
    return RoleNet(("stem:auto",),tuple((0.,) for _ in LABELS),(4.,-4.,-4.,-4.,-4.))

class InvarianceTests(unittest.TestCase):
    def test_relocation_invariant(self):
        self.assertEqual(local_features(W,0,len(W)),local_features(("se",)+W+("então","algo"),1,len(W)+1))
    def test_context_ablation_differs(self):
        self.assertNotEqual(role_features(W,0,len(W)),role_features(("se",)+W+("então","algo"),1,len(W)+1))
    def test_local_ignores_outer_words(self):
        f=local_features(("prefixo",)+W+("resto",),1,6)
        self.assertFalse(any(k.startswith(("edge:","left:","right:","leftfirst:","lastright:")) for k in f))
    def test_connector_rejected(self):
        with self.assertRaises(ValueError):local_features(("se",)+W,0,6)
    def test_frame_key_ignores_location_and_inflection(self):
        self.assertEqual(frame_key(W),frame_key(tuple("autorizariam a passagem no palácio".split())))
    def test_frame_key_pair(self):
        self.assertNotEqual(frame_key(W),frame_key(FOIL))
    def test_outer_prefix_kept(self):
        self.assertEqual(frame_key(tuple("registrara bem que autorizara a passagem no jardim".split())),("regi","auto","a","passagem","no"))
    def test_malformed_frame(self):
        self.assertIsNone(frame_key(("autorizara","passagem","jardim")))
    def test_feature_pair(self):
        self.assertIn("pair:auto|passagem",frame_features(W))
    def test_build_support_sorted_unique(self):
        self.assertEqual(build_support((W,W,FOIL)),tuple(sorted((frame_key(W),frame_key(FOIL)))))
    def test_no_hardcoded_objects(self):
        k=frame_key(tuple("inventara uma palavra no jardim".split()))
        self.assertIsNotNone(k);self.assertNotIn(k,gate().support)

class GateTests(unittest.TestCase):
    def test_known_pair(self):
        self.assertTrue(gate().evidence(W)[2])
    def test_wrong_known_object(self):
        _,p,s=gate().evidence(FOIL);self.assertGreater(p,.5);self.assertFalse(s)
    def test_unknown_object(self):
        self.assertFalse(gate().evidence(UNKNOWN)[2])
    def test_roundtrip(self):
        self.assertEqual(FrameGate.from_object(gate().to_object()),gate())
    def test_invalid_support(self):
        with self.assertRaises(ValueError):replace(gate(),support=())
    def test_factor_rejects_wrong_pair_score_only_accepts(self):
        c=factor_cache(FOIL,{},model(),gate())
        self.assertEqual(factor_roles(FOIL,c,.5,.5,"score")[(0,5)],("event",))
        self.assertNotIn((0,5),factor_roles(FOIL,c,.5,.5,"factor"))
    def test_gate_threshold(self):
        c=factor_cache(W,{},model(),gate())
        self.assertNotIn((0,5),factor_roles(W,c,.5,.99,"factor"))
    def test_known_pair_licensed(self):
        self.assertIn("event",factor_roles(W,factor_cache(W,{},model(),gate()),.5,.5,"factor")[(0,5)])
    def test_declared_bypass(self):
        t=flat_tokens("liberou o acesso");c=factor_cache(t,DECL,model(),gate())
        self.assertEqual(factor_roles(t,c,.9,.99,"factor")[(0,3)],("event",))
    def test_marker_not_gated(self):
        t=flat_tokens("autorizara");m=replace(model(),b=(-4.,-4.,4.,-4.,-4.))
        c=factor_cache(t,{},m,gate())
        self.assertEqual(factor_roles(t,c,.5,.99,"factor")[(0,1)],("report",))
    def test_wrong_pair_no_complete_tree(self):
        e=factor_envelope(FOIL,factor_cache(FOIL,{},model(),gate()),.5,.5,"factor")
        self.assertEqual(e["trees"],())
    def test_frame_support_not_proof(self):
        e=factor_envelope(W,factor_cache(W,{},model(),gate()),.5,.5,"factor")
        opt=factor_options(W,e);self.assertEqual(len(opt),2)
        r=factor_result(W,e,opt,(.05,.95),SetPolicy(.5,0.),CompletenessNet("competitive",("bias",),(0.,),0.),GuardPolicy(.9))
        self.assertEqual(r["status"],"abstained");self.assertEqual(r["signatures"],[]);self.assertEqual(r["candidates"],[])
    def test_blind_features(self):
        e=factor_envelope(W,factor_cache(W,{},model(),gate()),.5,.5,"factor")
        o=factor_options(W,e);k=factor_guard_features(W,e,o,(.05,.95),1,SetPolicy(.5,0.))
        self.assertIn("missing:0",k);self.assertFalse(any(x.startswith("absent:") for x in k))
        self.assertIn("factor:chosen:frame:known_pair:True",k)

class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.ck=FactorScopeProposer(model(),.5,gate(),SetNet("structured",("select:bias",),(0.,)),SetPolicy(.5,0.),
            CompletenessNet("competitive",("bias",),(0.,),0.),GuardPolicy(.9),_digest(G.to_object()))
    def test_roundtrip(self):
        self.assertEqual(FactorScopeProposer.from_object(self.ck.to_object()),self.ck)
    def test_hash(self):
        with self.assertRaisesRegex(ValueError,"mismatch"):replace(self.ck,grammar_sha256="0"*64).propose(G,C,"liberou o acesso")
    def test_declared_priority(self):
        r=self.ck.propose(G,C,"liberou o acesso")
        self.assertEqual(r["status"],"proposed");self.assertEqual(r["source"],"declared");self.assertIsNone(r["guard_score"])
    def test_no_state_or_injection(self):
        r=self.ck.propose(G,C,"liberou o acesso")
        self.assertFalse({"state","initial","terminal","trace"}&set(r))
        with self.assertRaises(TypeError):self.ck.propose(G,C,"liberou o acesso",gold=[])
    def test_fail_closed(self):
        r=self.ck.propose(G,C,"");self.assertEqual(r["status"],"abstained");self.assertEqual(r["signatures"],[])
