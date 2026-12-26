"""E-021 explicit scope, atomic binding, marker calculus and proposal constraints."""
import json
import math
import unittest
from dataclasses import replace
from pathlib import Path

from athenas_zero import (OperatorGrammar, ScopeNode, ScopeError, parse_scope, evaluate_tree, interpret_operator_state,
    MarkerSample, MarkerNet, MarkerPolicy, TreePolicy, OperatorProposer, marker_features, marker_loss_gradient,
    train_marker, TemporalContract)
from athenas_zero.operator_scope import LABELS, tokenize_scope, MAX_DEPTH
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]
A="[ liberou o acesso ]";B="[ bloqueou o acesso ]";R="[ confirmou a reserva ]"


def fixture():
    g=OperatorGrammar.from_object(json.loads((ROOT/"examples/operators/grammar.json").read_text()))
    c=TemporalContract.from_object(json.loads((ROOT/"examples/temporal/contract.json").read_text()))
    return g,c


def toy(grammar):
    f=("w:relataram",);w=tuple((8.,) if k=="report" else (0.,) for k in LABELS)
    return OperatorProposer(MarkerNet("word",f,w,(0.,)*5),MarkerPolicy(.8,.1),TreePolicy(.5),_digest(grammar.to_object()))


class ExplicitGrammar(unittest.TestCase):
    def setUp(self):self.g,self.c=fixture()
    def test_token_normalization(self):
        self.assertEqual(tokenize_scope("NÃO([LIBEROU o acesso])"),("não","(","[","liberou","o","acesso","]",")"))
    def test_atom_span(self):
        t=parse_scope(self.g,A);self.assertEqual(t.kind,"event");self.assertEqual(t.span,(0,5));self.assertEqual(t.phrase,"liberou o acesso")
    def test_nested_operator_order(self):
        x=parse_scope(self.g,f"não (relatou que ({A}))")
        y=parse_scope(self.g,f"relatou que (não ({A}))")
        self.assertEqual((x.kind,x.children[0].kind),("negate","report"))
        self.assertEqual((y.kind,y.children[0].kind),("report","negate"))
        self.assertNotEqual(x,y)
    def test_attachment_same_words(self):
        x=parse_scope(self.g,f"relatou que (({A}) depois ({B}))")
        y=parse_scope(self.g,f"(relatou que ({A})) depois ({B})")
        self.assertEqual(x.kind,"report");self.assertEqual(y.kind,"then")
        self.assertNotEqual(x,y)
    def test_condition_tree(self):
        t=parse_scope(self.g,f"se ({A}) então ({B})")
        self.assertEqual(t.kind,"condition");self.assertEqual(len(t.children),2)
    def test_tree_roundtrip(self):
        t=parse_scope(self.g,f"se (não ({A})) então (relatou que ({B}))")
        self.assertEqual(ScopeNode.from_object(json.loads(json.dumps(t.to_object()))),t)
    def test_bad_span(self):
        t=parse_scope(self.g,f"não ({A})").to_object();t["children"][0]["span"]=[0,2]
        with self.assertRaises(ValueError):ScopeNode.from_object(t)
    def test_unbalanced_and_trailing(self):
        for t in ("[ liberou o acesso",f"não ({A}",f"{A} {B}",f"({A}) depois",f"se ({A}) depois ({B})"):
            with self.subTest(t=t),self.assertRaises(ScopeError):parse_scope(self.g,t)
    def test_requires_explicit_scope(self):
        for t in ("liberou o acesso","não liberou o acesso",f"relatou que {A}",f"{A} depois {B}"):
            with self.assertRaises(ScopeError):parse_scope(self.g,t)
    def test_reject_unknown_marker(self):
        with self.assertRaisesRegex(ScopeError,"unknown_operator"):parse_scope(self.g,f"relataram que ({A})")
    def test_declared_marker_priority(self):
        self.assertEqual(parse_scope(self.g,f"não ({A})",resolver=lambda _: "report").kind,"negate")
    def test_unknown_marker_resolver(self):
        self.assertEqual(parse_scope(self.g,f"relataram que ({A})",resolver=lambda _:"report").kind,"report")
    def test_resolver_invalid(self):
        with self.assertRaises(ScopeError):parse_scope(self.g,f"relataram que ({A})",resolver=lambda _:"invented")
    def test_bad_punctuation(self):
        for t in ("[liberou, o acesso]","[liberou o acesso!]","{liberou o acesso}"):
            with self.assertRaises(ScopeError):parse_scope(self.g,t)
    def test_depth_limit(self):
        t=A
        for _ in range(MAX_DEPTH):t="não ("+t+")"
        with self.assertRaisesRegex(ScopeError,"tree_limit"):parse_scope(self.g,t)
    def test_length_limit(self):
        with self.assertRaises(ScopeError):parse_scope(self.g,"x"*513)
    def test_duplicate_grammar(self):
        with self.assertRaises(ValueError):replace(self.g,aliases=self.g.aliases+(self.g.aliases[0],))
    def test_grammar_schema(self):
        o=self.g.to_object();o["schema"]=True
        with self.assertRaises(ValueError):OperatorGrammar.from_object(o)
    def test_scope_leaf_contains_marker_lexeme(self):
        # Explicit atom boundaries distinguish phrase-internal words from marker.
        t=parse_scope(self.g,"[ confirmou o relato da reserva ]")
        self.assertEqual(t.kind,"event")


class HypotheticalEvaluation(unittest.TestCase):
    def setUp(self):self.g,self.c=fixture()
    def test_asserted_event(self):
        o=interpret_operator_state(self.g,self.c,A,2)
        self.assertEqual(o["terminal"]["access"],"active");self.assertTrue(o["trace"][0]["applied"])
    def test_negation_identity(self):
        o=interpret_operator_state(self.g,self.c,f"não ({A})",2,{"access":"inactive"})
        self.assertEqual(o["terminal"]["access"],"inactive");self.assertFalse(o["trace"][0]["applied"])
    def test_double_negation_conservative(self):
        o=interpret_operator_state(self.g,self.c,f"não (não ({A}))",2)
        self.assertEqual(o["terminal"]["access"],"unknown");self.assertEqual(len(o["trace"][0]["blocked_by"]),2)
    def test_report_order(self):
        x=interpret_operator_state(self.g,self.c,f"não (relatou que ({A}))",2)
        y=interpret_operator_state(self.g,self.c,f"relatou que (não ({A}))",2)
        self.assertEqual(x["terminal"],y["terminal"])
        self.assertEqual([b["operator"] for b in x["trace"][0]["blocked_by"]],["negate","report"])
        self.assertEqual([b["operator"] for b in y["trace"][0]["blocked_by"]],["report","negate"])
    def test_scope_attachment_changes_terminal(self):
        x=interpret_operator_state(self.g,self.c,f"relatou que (({A}) depois ({B}))",2)
        y=interpret_operator_state(self.g,self.c,f"(relatou que ({A})) depois ({B})",2)
        self.assertEqual(x["terminal"]["access"],"unknown");self.assertEqual(y["terminal"]["access"],"inactive")
        self.assertEqual([r["applied"] for r in y["trace"]],[False,True])
    def test_condition_both_withheld(self):
        o=interpret_operator_state(self.g,self.c,f"se ({A}) então ({B})",2,{"access":"inactive"})
        self.assertEqual(o["terminal"]["access"],"inactive")
        self.assertEqual([x["blocked_by"][0]["branch"] for x in o["trace"]],["antecedent","consequent"])
    def test_condition_independent_sibling(self):
        o=interpret_operator_state(self.g,self.c,f"(se ({A}) então ({B})) depois ({R})",2)
        self.assertEqual(o["terminal"],{"access":"unknown","reserve":"active"})
    def test_unknown_withheld_leaf_recuses_atomically(self):
        o=interpret_operator_state(self.g,self.c,f"({A}) depois (não ([zzqzx]))",2)
        self.assertEqual(o["status"],"abstained");self.assertIsNone(o["terminal"]);self.assertIsNone(o["tree"]);self.assertEqual(o["trace"],[])
    def test_arity_conflict(self):
        o=interpret_operator_state(self.g,self.c,A,1);self.assertIsNone(o["terminal"])
    def test_divergent_contract(self):
        with self.assertRaises(ValueError):interpret_operator_state(self.g,replace(self.c,aliases=self.c.aliases[::-1]),A,2)
    def test_operator_grammar_hash(self):
        with self.assertRaises(ValueError):interpret_operator_state(replace(self.g,contract_sha256="0"*64),self.c,A,2)
    def test_initial_immutable(self):
        initial={"access":"inactive"};o=interpret_operator_state(self.g,self.c,A,2,initial)
        self.assertEqual(initial,{"access":"inactive"});self.assertEqual(o["terminal"]["access"],"active")
    def test_oracle_invalid_alias(self):
        from athenas_zero import EventAlias,State
        t=parse_scope(self.g,"[ selou a licença ]")
        with self.assertRaises(ValueError):evaluate_tree(self.g,self.c,t,2,resolver=lambda w,a:EventAlias("ready",1,w,State.ACTIVE))
    def test_nested_external_tree_limit(self):
        # Construct a valid local shape beyond depth from outside the parser.
        t=ScopeNode("event",(20,25),phrase="liberou o acesso")
        for j in range(9):t=ScopeNode("negate",(19-j,26+j),marker="não",children=(t,))
        with self.assertRaisesRegex(ScopeError,"tree_limit"):evaluate_tree(self.g,self.c,t,2)


class MarkerLearning(unittest.TestCase):
    def setUp(self):self.g,self.c=fixture()
    def test_feature_subwords(self):
        self.assertIn("c:rel",marker_features("relataram que","subword"))
        self.assertNotIn("c:rel",marker_features("relataram que","word"))
    def test_negation_marker_not_event(self):
        self.assertIn("w:não",marker_features("não","word"))
    def test_invalid_marker(self):
        for t in ("","se","depois","não (","x y z a b c d"):
            with self.assertRaises(ValueError):marker_features(t,"word")
    def test_gradient_all_weights_biases(self):
        f=("w:não","w:relataram");m=MarkerNet("word",f,tuple((.1*i,.2*i) for i in range(5)),tuple(.1*i for i in range(5)))
        x=MarkerSample("relataram","report");loss,g=marker_loss_gradient(m,x)
        self.assertAlmostEqual(loss,-math.log(m.scores(x.text)[0]["report"]))
        for i in range(5):
            for j in range(2):
                def fun(d):
                    w=[list(r) for r in m.w];w[i][j]+=d
                    return marker_loss_gradient(replace(m,w=w),x)[0]
                self.assertAlmostEqual(g["w"][i][j],(fun(1e-6)-fun(-1e-6))/2e-6,places=7)
            def bfun(d):
                b=list(m.b);b[i]+=d;return marker_loss_gradient(replace(m,b=b),x)[0]
            self.assertAlmostEqual(g["b"][i],(bfun(1e-6)-bfun(-1e-6))/2e-6,places=7)
        self.assertTrue(all(w[0]==0. for w in g["w"]))
    def test_training_determinism_vocab(self):
        tr=tuple(MarkerSample(w,k) for w,k in zip(("não","relataram","planejou","talvez","registro"),LABELS))*3
        val=tr+(MarkerSample("zzqx","unsupported"),)
        a=train_marker(tr,val,mode="subword",seed=17,epochs=15);b=train_marker(tr,val,mode="subword",seed=17,epochs=15)
        self.assertEqual(a,b);self.assertNotIn("w:zzqx",a[0].features)
        self.assertLess(a[2][a[1]]["validation_ce"],a[2][0]["validation_ce"])
    def test_marker_policy_tie_unknown_unsupported(self):
        p=MarkerPolicy(.1,0.)
        self.assertIsNone(p.decide({k:.2 for k in LABELS},True)[0])
        s={k:1. if k=="unsupported" else 0. for k in LABELS}
        self.assertIsNone(p.decide(s,True)[0])
        self.assertIsNone(p.decide({k:1. if k=="report" else 0. for k in LABELS},False)[0])
    def test_tree_policy_product(self):
        self.assertEqual(TreePolicy(.6).decide((.5,.9)),(False,.45))
        self.assertEqual(TreePolicy(.99,True).decide(()),(True,1))
    def test_proposal_roundtrip(self):
        p=toy(self.g);self.assertEqual(p,OperatorProposer.from_object(json.loads(json.dumps(p.to_object()))))
    def test_proposal_learned_no_state(self):
        p=toy(self.g);r=p.propose(self.g,f"relataram que ({A})")
        self.assertEqual(r["tree"]["kind"],"report");self.assertEqual(r["learned_markers"][0]["label"],"report")
        self.assertFalse({"terminal","initial","trace","execution","confirmation"}&set(r))
    def test_proposal_recuse_whole_tree(self):
        p=toy(self.g);r=p.propose(self.g,f"(relataram que ({A})) depois (zzqzx ({B}))")
        self.assertIsNone(r["tree"]);self.assertEqual(r["status"],"abstained")
    def test_fallback_keeps_declared_alias(self):
        p=replace(toy(self.g),tree_policy=TreePolicy(1.,True))
        self.assertIsNone(p.propose(self.g,f"relataram que ({A})")["tree"])
        self.assertEqual(p.propose(self.g,f"relatou que ({A})")["status"],"proposed")
    def test_proposal_grammar_mismatch(self):
        with self.assertRaises(ValueError):toy(self.g).propose(replace(self.g,contract_sha256="1"*64),A)
