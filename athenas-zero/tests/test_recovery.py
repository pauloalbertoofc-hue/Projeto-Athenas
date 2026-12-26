"""E-026 independent role heads, monotonic bounded union, provenance and blind guard."""
import json,unittest
from dataclasses import replace
from pathlib import Path
from athenas_zero.recovery import (LABELS,RoleExample,RoleNet,RecoveryProposer,role_features,role_gradient,
    train_roles,independent_cache,independent_roles,combine_roles,envelope,provenance,
    recovery_options,recovery_guard_features,recovery_result)
from athenas_zero.structured_scope import SetNet,SetPolicy,review_envelope,target_index,group_trees
from athenas_zero.completeness import CompletenessNet,GuardPolicy
from athenas_zero.implicit_scope import flat_tokens,chart
from athenas_zero.portuguese import _digest
from athenas_zero import ContextProposer
from test_structured_scope import G,C,DECL,ROOT,fixture

def role_model():
    return RoleNet(("first:liberou","stem:lib"),tuple((0.,0.) for _ in LABELS),(0.,)*len(LABELS))

class MathTests(unittest.TestCase):
    def test_multilabel_heads_not_softmax(self):
        m=RoleNet(("stem:lib",),tuple((0.,) for _ in LABELS),(2.,)*len(LABELS))
        p,known=m.scores(flat_tokens("liberou o acesso"),0,3)
        self.assertTrue(known);self.assertGreater(sum(p.values()),4)
    def test_gradient(self):
        m=RoleNet(("a","b"),tuple((.2,-.3) for _ in LABELS),(.1,)*len(LABELS))
        s=RoleExample(("a","b","unknown"),("report","possible"));weights=(1.,2.,3.,4.,5.)
        l,d,b=role_gradient(m,s,weights);h=1e-5
        for k in range(len(LABELS)):
            for j in range(2):
                w=[list(row) for row in m.w];w[k][j]+=h;plus=role_gradient(replace(m,w=w),s,weights)[0]
                w[k][j]-=2*h;minus=role_gradient(replace(m,w=w),s,weights)[0]
                self.assertAlmostEqual(d[k][j],(plus-minus)/(2*h),places=7)
            v=list(m.b);v[k]+=h;plus=role_gradient(replace(m,b=v),s,weights)[0];v[k]-=2*h;minus=role_gradient(replace(m,b=v),s,weights)[0]
            self.assertAlmostEqual(b[k],(plus-minus)/(2*h),places=7)
    def test_model_roundtrip(self):
        m=role_model();self.assertEqual(RoleNet.from_object(m.to_object()),m)
    def test_bad_label(self):
        with self.assertRaises(ValueError):RoleExample(("a",),("reject",))
    def test_bad_weight(self):
        with self.assertRaises(ValueError):role_gradient(role_model(),RoleExample(("a",),()),(1.,)*4+(0.,))
    def test_nonfinite(self):
        with self.assertRaises(ValueError):replace(role_model(),b=(float("inf"),)*len(LABELS))
    def test_train_determinism(self):
        rows=[RoleExample((k,),(k,)) for k in LABELS]+[RoleExample(("none",),())]
        m,e,h,w=train_roles(rows,rows,seed=5,epochs=20)
        self.assertEqual((m,e,h,w),train_roles(rows,rows,seed=5,epochs=20))
        self.assertLess(h[e]["validation_bce"],h[0]["validation_bce"])
    def test_features_no_connectors(self):
        t=flat_tokens("liberou depois bloqueou")
        with self.assertRaises(ValueError):role_features(t,0,3)
    def test_lexical_support_required(self):
        m=RoleNet(("len:3",),tuple((0.,) for _ in LABELS),(5.,)*len(LABELS))
        t=flat_tokens("zzoum zzdos zztres");p,known=m.scores(t,0,3)
        self.assertFalse(known);self.assertEqual(independent_roles(t,{(0,3):((),p,known)},.5),{})
    def test_declared_priority(self):
        t=flat_tokens("liberou o acesso");c=independent_cache(t,DECL,role_model())
        self.assertEqual(independent_roles(t,c,.0)[0,3],("event",))
    def test_threshold_validation(self):
        with self.assertRaises(ValueError):independent_roles(flat_tokens("liberou"),{},1.1)

class UnionTests(unittest.TestCase):
    def setUp(self):
        self.t,self.old=fixture()
        # Old supports report + event fusion; alternative supplies possible on the same marker.
        self.ac={(0,2):((),dict(zip(LABELS,(.01,.01,.02,.01,.99))),True),
            (2,5):(("event",),None,False),(6,9):(("event",),None,False)}
        self.e=envelope(self.t,self.old,self.ac,.5,"union")
    def test_union_set(self):
        a={(0,1):("report",)};b={(0,1):("possible",),(1,2):("event",)}
        self.assertEqual(combine_roles(a,b),{(0,1):("report","possible"),(1,2):("event",)})
    def test_union_monotonic_without_bounds(self):
        self.assertTrue({z.signature for z in self.old["trees"]}<={z.signature for z in self.e["trees"]})
        independent=envelope(self.t,self.old,self.ac,.5,"independent")
        self.assertTrue({z.signature for z in independent["trees"]}<={z.signature for z in self.e["trees"]})
    def test_independent_does_not_include_old_only(self):
        e=envelope(self.t,self.old,self.ac,.5,"independent")
        self.assertTrue(all("report:" not in z.signature for z in e["trees"]))
    def test_limit_fail_closed(self):
        e=envelope(self.t,{**self.old,"reason":"chart_alternative_limit"},self.ac,.5,"union")
        self.assertEqual(e["groups"],());self.assertEqual(e["reason"],"chart_alternative_limit")
    def test_provenance_distinguishes(self):
        self.assertIn("independent",{provenance(g,self.e) for g in self.e["groups"]})
        self.assertIn("old",{provenance(g,self.e) for g in self.e["groups"]})
    def test_cross_lexical_support(self):
        g=(((0,2,"report"),(2,5,"event"),(6,9,"event")),())
        e={**self.e,"old_roles":{(0,2):("report",),(2,5):("event",)},"independent_roles":{(6,9):("event",)}}
        self.assertEqual(provenance(g,e),"cross")
    def test_options_complete_groups(self):
        opt=recovery_options(self.t,self.e)
        self.assertEqual(len(opt),2**len(self.e["groups"]))
        for sig,v in opt:
            for group in self.e["groups"]:
                g={z.signature for z in group[1]}
                self.assertTrue(not g&set(sig) or g<=set(sig))
    def test_provenance_features(self):
        o=recovery_options(self.t,self.e)
        self.assertTrue(any(k.startswith("recovery:select:source:") for k in o[-1][1]))
    def test_blind_guard_no_intact_reference(self):
        group=self.e["groups"][:1];e={**self.e,"groups":group,"trees":group[0][1]}
        o=recovery_options(self.t,e);keys=recovery_guard_features(self.t,e,o,(.1,.9),1,SetPolicy(.4,0.))
        self.assertIn("missing:0",keys);self.assertFalse(any(k.startswith("absent:") for k in keys))
        self.assertNotIn("missing:1",keys)
    def test_guard_reject_atomic(self):
        opt=recovery_options(self.t,self.e);p=(.01,)*(len(opt)-1)+ (1-.01*(len(opt)-1),)
        model=CompletenessNet("competitive",("bias",),(0.,),0.)
        r=recovery_result(self.t,self.e,opt,p,SetPolicy(.4,0.),model,GuardPolicy(.9))
        self.assertEqual(r["signatures"],[]);self.assertEqual(r["candidates"],[]);self.assertEqual(r["reason"],"recovery_guard_rejected")
    def test_guard_never_creates_candidate(self):
        opt=recovery_options(self.t,self.e);p=(1.,)+(0.,)*(len(opt)-1)
        model=CompletenessNet("competitive",("bias",),(0.,),0.)
        r=recovery_result(self.t,self.e,opt,p,SetPolicy(.2,0.),model,GuardPolicy(0.))
        self.assertEqual(r["signatures"],[]);self.assertIsNone(r["guard_score"])

class BoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gen=ContextProposer.from_object(json.loads((ROOT/"models/context_scope_pt_v1/context_multi_v1.json").read_text()))
        cls.ck=RecoveryProposer(role_model(),.8,SetNet("structured",("select:bias",),(0.,)),SetPolicy(.5,0.),
            CompletenessNet("competitive",("bias",),(0.,),0.),GuardPolicy(.9),_digest(cls.gen.to_object()),_digest(G.to_object()))
    def test_roundtrip(self):self.assertEqual(self.ck,RecoveryProposer.from_object(self.ck.to_object()))
    def test_hash_mismatch(self):
        with self.assertRaisesRegex(ValueError,"mismatch"):replace(self.ck,generator_sha256="0"*64).propose(G,C,self.gen,"liberou o acesso")
    def test_declared_priority(self):
        r=self.ck.propose(G,C,self.gen,"liberou o acesso")
        self.assertEqual(r["source"],"declared");self.assertIsNone(r["guard_score"]);self.assertEqual(r["status"],"proposed")
    def test_no_state(self):
        r=self.ck.propose(G,C,self.gen,"liberou o acesso")
        self.assertFalse({"state","initial","terminal","trace"}&set(r))
    def test_invalid_text_atomic(self):
        r=self.ck.propose(G,C,self.gen,"")
        self.assertEqual(r["status"],"abstained");self.assertEqual(r["signatures"],[])
    def test_no_injection(self):
        with self.assertRaises(TypeError):self.ck.propose(G,C,self.gen,"liberou o acesso",gold=[])
