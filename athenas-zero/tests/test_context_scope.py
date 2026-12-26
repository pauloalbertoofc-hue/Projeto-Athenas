"""E-023 contextual features, soft targets, multi-role lattice and refusal."""
import json
import unittest
from dataclasses import replace
from pathlib import Path
from athenas_zero import (ContextSample, ContextNet, LatticePolicy, ContextProposer, context_features,
                          context_loss_gradient, train_context, OperatorGrammar, TemporalContract, flat_tokens)
from athenas_zero.context_scope import context_cache, lattice_roles, lattice_result
from athenas_zero.implicit_scope import ROLES, declared_roles
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text())
G=OperatorGrammar.from_object(load("examples/operators/grammar.json"))
C=TemporalContract.from_object(load("examples/temporal/contract.json"))
DECL=declared_roles(G,C)
A="liberou o acesso";B="bloqueou o acesso"

def scores(**kw):
    d={k:0. for k in ROLES};d.update(kw)
    assert abs(sum(d.values())-1)<1e-9
    return d


class ContextFeatures(unittest.TestCase):
    def test_same_span_different_context(self):
        a=flat_tokens("ambicionava a revisão");b=flat_tokens("ambicionava liberou o acesso")
        self.assertEqual(context_features(a,0,1,"local"),context_features(b,0,1,"local"))
        self.assertNotEqual(context_features(a,0,1,"context"),context_features(b,0,1,"context"))
    def test_left_context(self):
        a=flat_tokens("não relatou algo");b=flat_tokens("talvez relatou algo")
        self.assertNotEqual(context_features(a,1,2,"context"),context_features(b,1,2,"context"))
    def test_context_radius(self):
        a=flat_tokens("um dois três alvo quatro cinco seis");b=flat_tokens("sete dois três alvo quatro cinco oito")
        self.assertEqual(context_features(a,3,4,"context"),context_features(b,3,4,"context"))
    def test_edge(self):
        a=flat_tokens("alvo");self.assertIn("ctx:L:edge",context_features(a,0,1,"context"));self.assertIn("ctx:R:edge",context_features(a,0,1,"context"))
    def test_connector_context(self):
        a=flat_tokens("alvo depois teste");self.assertIn("ctx:R1:type:connector",context_features(a,0,1,"context"))
    def test_no_context_local(self):
        self.assertFalse(any(x.startswith("ctx:") for x in context_features(flat_tokens("um alvo"),1,2,"local")))
    def test_bad_span(self):
        for i,j in ((-1,1),(1,1),(0,3),(True,2)):
            with self.subTest(i=i,j=j),self.assertRaises(ValueError):context_features(("alvo","teste"),i,j,"context")
    def test_cross_connector(self):
        with self.assertRaises(ValueError):context_features(flat_tokens("alvo depois teste"),0,3,"context")
    def test_normalized(self):
        with self.assertRaises(ValueError):context_features(("ALVO",),0,1,"local")
    def test_unknown_mode(self):
        with self.assertRaises(ValueError):context_features(("alvo",),0,1,"future")


class ContextLearning(unittest.TestCase):
    def setUp(self):
        self.m=ContextNet("context",("ctx:R:edge","first:abriu","len:1","w:abriu"),
          tuple(tuple(.02*(i-j) for j in range(4)) for i in range(6)),tuple(.01*i for i in range(6)))
    def test_soft_gradient(self):
        s=ContextSample(("abriu",),0,1,("report","possible"));_,g=context_loss_gradient(self.m,s);h=1e-5
        for i in range(6):
            for j in range(4):
                w=[list(r) for r in self.m.w];w[i][j]+=h;plus=context_loss_gradient(replace(self.m,w=w),s)[0]
                w[i][j]-=2*h;minus=context_loss_gradient(replace(self.m,w=w),s)[0]
                self.assertAlmostEqual(g["w"][i][j],(plus-minus)/(2*h),places=6)
            b=list(self.m.b);b[i]+=h;plus=context_loss_gradient(replace(self.m,b=b),s)[0];b[i]-=2*h
            minus=context_loss_gradient(replace(self.m,b=b),s)[0]
            self.assertAlmostEqual(g["b"][i],(plus-minus)/(2*h),places=6)
    def test_gradient_zero_sum(self):
        _,g=context_loss_gradient(self.m,ContextSample(("abriu",),0,1,("report","possible")))
        self.assertAlmostEqual(sum(g["b"]),0.)
    def test_context_only_no_evidence(self):
        m=ContextNet("context",("ctx:R:edge","len:1"),tuple((0.,0.) for _ in ROLES),(0.,)*6)
        _,known=m.scores(("desconhecido",),0,1);self.assertFalse(known)
    def test_lexical_evidence(self):
        _,known=self.m.scores(("abriu",),0,1);self.assertTrue(known)
    def test_distribution(self):
        p,_=self.m.scores(("abriu",),0,1);self.assertAlmostEqual(sum(p.values()),1.)
    def test_parameter_count(self):self.assertEqual(self.m.parameter_count,30)
    def test_roundtrip(self):self.assertEqual(ContextNet.from_object(self.m.to_object()),self.m)
    def test_schema_boolean_reject(self):
        o=self.m.to_object();o["schema"]=True
        with self.assertRaises(ValueError):ContextNet.from_object(o)
    def test_local_rejects_context_features(self):
        with self.assertRaises(ValueError):replace(self.m,mode="local")
    def test_bad_roles(self):
        for roles in ((),("reject","report"),("report","report"),("possible","report"),("bad",)):
            with self.subTest(roles=roles),self.assertRaises(ValueError):ContextSample(("abriu",),0,1,roles)
    def test_event_validation(self):
        with self.assertRaises(ValueError):ContextSample(("não",),0,1,("event",))
    def test_training_deterministic(self):
        rows=[ContextSample((t,),0,1,(k,)) for t,k in zip(("abriu","não","relatou","planejou","talvez","zzqzx"),ROLES)]
        rows.append(ContextSample(("conjecturou",),0,1,("report","possible")))
        a=train_context(rows,rows,mode="context",seed=17,epochs=3)
        b=train_context(rows,rows,mode="context",seed=17,epochs=3)
        self.assertEqual(a,b);self.assertLess(a[2][-1]["train_ce"],a[2][0]["train_ce"])
    def test_validation_vocabulary_not_used(self):
        rows=[ContextSample((t,),0,1,(k,)) for t,k in zip(("abriu","não","relatou","planejou","talvez","zzqzx"),ROLES)]
        v=[ContextSample(("xyzabc",),0,1,("reject",))]
        model,*_=train_context(rows,v,mode="context",seed=17,epochs=1)
        self.assertNotIn("w:xyzabc",model.features)


class LatticeTests(unittest.TestCase):
    def test_two_roles(self):
        p=LatticePolicy(.25,.15)
        self.assertEqual(p.decide(scores(report=.45,possible=.4,reject=.15),True),("report","possible"))
    def test_single_top(self):
        p=LatticePolicy(.25,.15,multiple=False)
        self.assertEqual(p.decide(scores(report=.45,possible=.4,reject=.15),True),("report",))
    def test_tie_multi_single(self):
        q=scores(report=.45,possible=.45,reject=.1)
        self.assertEqual(LatticePolicy(.3,0.).decide(q,True),("report","possible"))
        self.assertEqual(LatticePolicy(.3,0.,multiple=False).decide(q,True),())
    def test_reject_top(self):
        self.assertEqual(LatticePolicy(.1,.9).decide(scores(event=.4,reject=.6),True),())
    def test_reject_margin(self):
        self.assertEqual(LatticePolicy(.1,.9,.2).decide(scores(event=.55,reject=.45),True),())
    def test_relative_gap(self):
        self.assertEqual(LatticePolicy(.2,.04).decide(scores(report=.45,possible=.4,reject=.15),True),("report",))
    def test_no_evidence(self):
        self.assertEqual(LatticePolicy(0.,1.).decide(scores(event=1.),False),())
    def test_declared_only(self):
        self.assertEqual(LatticePolicy(0.,1.,declared_only=True).decide(scores(event=1.),True),())
    def test_bad_policy(self):
        for v in (True,-1,2,float("nan")):
            with self.subTest(v=v),self.assertRaises(ValueError):LatticePolicy(v,0.)
    def test_bad_scores(self):
        with self.assertRaises(ValueError):LatticePolicy(.1,.1).decide({"event":1.},True)
    def test_roundtrip(self):
        p=LatticePolicy(.2,.3,.1);self.assertEqual(p,LatticePolicy.from_object(p.to_object()))
    def test_declared_priority(self):
        t=flat_tokens(A);m=ContextNet("local",("len:1",),tuple((0.,) for _ in ROLES),(0.,)*6)
        role=lattice_roles(t,context_cache(t,DECL,m),LatticePolicy(1.,0.,declared_only=True))
        self.assertEqual(role,{(0,3):("event",)})
    def test_multi_role_chart(self):
        t=flat_tokens("conjecturou que "+A);r=lattice_result(t,{(0,2):("report","possible"),(2,5):("event",)})
        self.assertEqual(r["status"],"ambiguous");self.assertEqual(len(r["candidates"]),2);self.assertEqual(r["multi_role_spans"],[{"span":[0,2],"roles":["report","possible"]}])
    def test_lexical_segmentation(self):
        t=flat_tokens("relatou que "+A)
        r=lattice_result(t,{(0,2):("report",),(2,5):("event",),(0,5):("event",)})
        self.assertEqual(len(r["signatures"]),2)
    def test_no_truncated_forest(self):
        t=flat_tokens(" depois ".join([A]*6));r=lattice_result(t,lattice_roles(t,context_cache(t,DECL),LatticePolicy(1.,0.,declared_only=True)))
        self.assertEqual(r["reason"],"chart_alternative_limit");self.assertEqual(r["candidates"],[])
    def test_invalid_role_filtered(self):
        t=("não",);p=LatticePolicy(.2,.3)
        self.assertEqual(lattice_roles(t,{(0,1):((),scores(event=.5,negate=.4,reject=.1),True)},p),{(0,1):("negate",)})
    def test_contract_hash(self):
        m=ContextNet("local",("len:1",),tuple((0.,) for _ in ROLES),(0.,)*6)
        q=ContextProposer(m,LatticePolicy(0.,1.,declared_only=True),"0"*64)
        with self.assertRaises(ValueError):q.propose(G,C,A)
    def test_proposer_contract_mismatch(self):
        m=ContextNet("local",("len:1",),tuple((0.,) for _ in ROLES),(0.,)*6)
        p=ContextProposer(m,LatticePolicy(0.,1.,declared_only=True),_digest(G.to_object()))
        o=C.to_object();o["aliases"][0]["effect"]="inactive"
        other=TemporalContract.from_object(o)
        with self.assertRaises(ValueError):p.propose(G,other,A)
    def test_proposer_no_state(self):
        m=ContextNet("local",("len:1",),tuple((0.,) for _ in ROLES),(0.,)*6)
        p=ContextProposer(m,LatticePolicy(1.,0.,declared_only=True),_digest(G.to_object()))
        self.assertEqual(p,ContextProposer.from_object(p.to_object()))
        for text,status in ((A,"proposed"),("relatou que "+A+" depois "+B,"ambiguous"),("??","abstained")):
            r=p.propose(G,C,text);self.assertEqual(r["status"],status);self.assertFalse({"state","initial","terminal","trace"}&set(r))

if __name__=="__main__":unittest.main()
