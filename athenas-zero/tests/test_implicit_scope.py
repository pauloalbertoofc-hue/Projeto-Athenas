"""E-022: flat scope, exhaustive chart, neural span learning and refusal."""
import json
from pathlib import Path
import unittest
from dataclasses import replace
from athenas_zero import (OperatorGrammar, TemporalContract, ScopeError, SpanSample,
    SpanNet, SpanPolicy, ImplicitProposer, flat_tokens, chart, span_loss_gradient, train_spans)
from athenas_zero.implicit_scope import (ROLES, declared_roles, span_cache, select_roles, chart_result,
    valid_role, span_features, MAX_ALTERNATIVES)
from athenas_zero.portuguese import _digest

ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text())
GRAMMAR=OperatorGrammar.from_object(load("examples/operators/grammar.json"))
CONTRACT=TemporalContract.from_object(load("examples/temporal/contract.json"))
DECL=declared_roles(GRAMMAR,CONTRACT)
A="liberou o acesso";B="bloqueou o acesso";C="revogou a entrada"
def parse(text,overrides=None,**kwargs):
    t=flat_tokens(text);roles=select_roles(t,span_cache(t,DECL),SpanPolicy(1.,1.,True))
    if overrides:roles.update(overrides)
    return chart(t,roles,**kwargs)[0]

class FlatChartTests(unittest.TestCase):
    def test_bare(self):
        x,=parse(A);self.assertEqual(x.signature,"event:0:3")
    def test_unary(self):
        x,=parse("não "+A);self.assertEqual(x.signature,"negate:0:4(event:1:4)")
    def test_nested_order(self):
        a,=parse("não relatou que "+A);b,=parse("relatou que não "+A)
        self.assertEqual(a.kind,"negate");self.assertEqual(a.children[0].kind,"report")
        self.assertEqual(b.kind,"report");self.assertEqual(b.children[0].kind,"negate")
    def test_wide_narrow_two(self):
        xs=parse("relatou que "+A+" depois "+B)
        self.assertEqual(len(xs),2);self.assertEqual({x.kind for x in xs},{"report","then"})
    def test_ambiguous_not_order_dependent(self):
        t=flat_tokens("relatou que "+A+" depois "+B)
        roles=select_roles(t,span_cache(t,DECL),SpanPolicy(1.,1.,True))
        self.assertEqual(chart(t,roles),chart(t,dict(reversed(tuple(roles.items())))))
    def test_three_event_catalan(self):
        self.assertEqual(len(parse(A+" depois "+B+" depois "+C)),2)
    def test_four_event_catalan(self):
        self.assertEqual(len(parse(" depois ".join([A,B,C,A]))),5)
    def test_five_event_catalan(self):
        self.assertEqual(len(parse(" depois ".join([A,B,C,A,B]))),14)
    def test_six_event_overflow(self):
        with self.assertRaisesRegex(ScopeError,"alternative_limit"):parse(" depois ".join([A,B,C,A,B,C]))
    def test_condition(self):
        x,=parse("se "+A+" então "+B);self.assertEqual(x.kind,"condition")
    def test_condition_scope_ambiguity(self):
        xs=parse("se "+A+" então "+B+" depois "+C)
        self.assertEqual({x.kind for x in xs},{"condition","then"})
    def test_condition_antecedent_sequence(self):
        x,=parse("se "+A+" depois "+B+" então "+C)
        self.assertEqual(x.children[0].kind,"then")
    def test_two_markers(self):
        xs=parse("não "+A+" depois talvez "+B);self.assertEqual(len(xs),2)
    def test_unclosed_condition(self):self.assertEqual(parse("se "+A),())
    def test_missing_separator(self):self.assertEqual(parse(A+" "+B),())
    def test_missing_leaf(self):self.assertEqual(parse("não"),())
    def test_unknown_leaf(self):self.assertEqual(parse("não zzqzx "+A),())
    def test_trailing_connector(self):self.assertEqual(parse(A+" depois"),())
    def test_wrong_connector_order(self):self.assertEqual(parse("então "+A+" se "+B),())
    def test_operation_limit(self):
        with self.assertRaisesRegex(ScopeError,"operation_limit"):parse(A+" depois "+B,operation_limit=1)
    def test_overflow_never_emits_partial(self):
        t=flat_tokens(" depois ".join([A,B,C,A,B,C]));r=chart_result(t,select_roles(t,span_cache(t,DECL),SpanPolicy(1.,1.,True)))
        self.assertEqual(r["status"],"abstained");self.assertEqual(r["candidates"],[]);self.assertEqual(r["signatures"],[])
    def test_multiple_lexical_labels(self):
        t=flat_tokens("talvez "+A)
        xs=chart(t,{(0,1):("possible","report"),(1,4):("event",)})[0]
        self.assertEqual({x.kind for x in xs},{"possible","report"})
    def test_role_validation(self):
        t=flat_tokens(A+" depois "+B)
        with self.assertRaises(ValueError):chart(t,{(0,5):("event",)})
    def test_spans_and_marker(self):
        t=flat_tokens("relatou que não "+A);x,=parse("relatou que não "+A)
        o=x.to_object(t);self.assertEqual(o["marker"],"relatou que")
        self.assertEqual(o["children"][0]["marker"],"não")
        self.assertEqual(o["children"][0]["children"][0]["phrase"],A)
        self.assertEqual(o["span"],[0,len(t)])
    def test_normalization(self):self.assertEqual(flat_tokens("  NÃO   "+A.upper()),flat_tokens("não "+A))
    def test_punctuation(self):
        for s in ("[ "+A+" ]",A+".","",A+", depois "+B):
            with self.subTest(s=s),self.assertRaises(ScopeError):flat_tokens(s)
    def test_limits(self):
        for s in ("x "*41,"x"*513):
            with self.assertRaises(ScopeError):flat_tokens(s)
    def test_no_state_fields(self):
        t=flat_tokens("relatou que "+A+" depois "+B);r=chart_result(t,select_roles(t,span_cache(t,DECL),SpanPolicy(1.,1.,True)))
        self.assertEqual(r["status"],"ambiguous")
        self.assertFalse({"state","terminal","trace","initial"}&set(r))
    def test_all_declared_roles_valid(self):
        self.assertTrue(all(valid_role(w,r) for w,rs in DECL.items() for r in rs))

class SpanLearningTests(unittest.TestCase):
    def setUp(self):
        self.model=SpanNet("word",("first:abriu","len:1","w:abriu"),tuple(tuple(.03*(i+j) for j in range(3)) for i in range(6)),tuple(.02*i for i in range(6)))
    def test_gradient(self):
        s=SpanSample(("abriu",),"event");loss,g=span_loss_gradient(self.model,s);eps=1e-5
        for i in range(6):
            for j in range(3):
                w=[list(r) for r in self.model.w];w[i][j]+=eps
                plus=span_loss_gradient(replace(self.model,w=w),s)[0];w[i][j]-=2*eps
                minus=span_loss_gradient(replace(self.model,w=w),s)[0]
                self.assertAlmostEqual(g["w"][i][j],(plus-minus)/(2*eps),places=6)
            b=list(self.model.b);b[i]+=eps;plus=span_loss_gradient(replace(self.model,b=b),s)[0];b[i]-=2*eps
            minus=span_loss_gradient(replace(self.model,b=b),s)[0]
            self.assertAlmostEqual(g["b"][i],(plus-minus)/(2*eps),places=6)
    def test_schema_roundtrip(self):self.assertEqual(self.model,SpanNet.from_object(self.model.to_object()))
    def test_invalid_model(self):
        o=self.model.to_object();o["schema"]=True
        with self.assertRaises(ValueError):SpanNet.from_object(o)
    def test_no_known_length_only(self):
        _,known=self.model.scores(("misterioso",));self.assertFalse(known)
    def test_policy_tie(self):
        self.assertIsNone(SpanPolicy(0.,0.).decide(dict.fromkeys(ROLES,1/6),True))
    def test_policy_reject(self):
        p=dict.fromkeys(ROLES,0.);p["reject"]=1.;self.assertIsNone(SpanPolicy(0.,0.).decide(p,True))
    def test_policy_no_evidence(self):
        p=dict.fromkeys(ROLES,0.);p["event"]=1.;self.assertIsNone(SpanPolicy(0.,0.).decide(p,False))
    def test_policy_invalid(self):
        for conf in (-1,2,float("nan"),True):
            with self.assertRaises(ValueError):SpanPolicy(conf,0.)
    def test_subwords(self):
        self.assertGreater(len(span_features(("abriu","a","porta"),"subword")),len(span_features(("abriu","a","porta"),"word")))
    def test_training_deterministic(self):
        rows=[SpanSample((w,),k) for w,k in zip(("abriu","não","relatou","planejou","talvez","zzqzx"),ROLES)]
        a=train_spans(rows,rows,mode="word",seed=17,epochs=3)
        b=train_spans(rows,rows,mode="word",seed=17,epochs=3)
        self.assertEqual(a,b);self.assertLess(a[2][-1]["train_ce"],a[2][0]["train_ce"])
    def test_declared_priority(self):
        p=ImplicitProposer(self.model,SpanPolicy(1.,1.,True),_digest(GRAMMAR.to_object()))
        self.assertEqual(p.propose(GRAMMAR,CONTRACT,A)["status"],"proposed")
    def test_checkpoint_hash(self):
        p=ImplicitProposer(self.model,SpanPolicy(1.,1.,True),"0"*64)
        with self.assertRaises(ValueError):p.propose(GRAMMAR,CONTRACT,A)
    def test_checkpoint_roundtrip(self):
        p=ImplicitProposer(self.model,SpanPolicy(.5,.1),_digest(GRAMMAR.to_object()))
        self.assertEqual(p,ImplicitProposer.from_object(p.to_object()))
    def test_contract_coupling(self):
        o=CONTRACT.to_object();o["aliases"][0]["effect"]="inactive";other=TemporalContract.from_object(o)
        p=ImplicitProposer(self.model,SpanPolicy(1.,1.,True),_digest(GRAMMAR.to_object()))
        with self.assertRaises(ValueError):p.propose(GRAMMAR,other,A)
    def test_proposal_never_state(self):
        p=ImplicitProposer(self.model,SpanPolicy(1.,1.,True),_digest(GRAMMAR.to_object()))
        for s in (A,"não "+A+" depois "+B,"???"):
            self.assertFalse({"terminal","trace","initial"}&set(p.propose(GRAMMAR,CONTRACT,s)))

if __name__=="__main__":unittest.main()
