"""E-024 bounded lexical groups, exact set loss, fusion and refusal."""
import json
import unittest
from dataclasses import replace
from pathlib import Path
from athenas_zero import (SetExample,SetNet,SetPolicy,StructuredProposer,set_loss_gradient,train_sets,
    lexical_signature,group_trees,OperatorGrammar,TemporalContract,ContextProposer,ContextNet,LatticePolicy,flat_tokens)
from athenas_zero.implicit_scope import (ROLES,chart,declared_roles,FlatNode)
from athenas_zero.structured_scope import (fusion_candidates,subset_options,target_index,review_envelope,reviewed_result,
    declared_result,group_features,MAX_GROUPS,MAX_SET_OPTIONS)
from athenas_zero.portuguese import _digest
from athenas_zero.operator_scope import ScopeError

ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text())
G=OperatorGrammar.from_object(load("examples/operators/grammar.json"))
C=TemporalContract.from_object(load("examples/temporal/contract.json"))
DECL=declared_roles(G,C)
A="liberou o acesso";B="bloqueou o acesso"
def fixture():
    t=flat_tokens("registrou que "+A+" depois "+B)
    roles={(0,2):("report",),(2,5):("event",),(0,5):("event",),(6,9):("event",)}
    trees,ops=chart(t,roles);groups=group_trees(trees)
    e={"trees":trees,"groups":groups,"reason":None,"operations":ops,"roles":roles,"core":roles,
        "cache":{},"merged":{(0,5):(2,)},"fusion_added":frozenset({(0,5)})}
    return t,e

def dummy_generator():
    m=ContextNet("local",("len:1",),tuple((0.,) for _ in ROLES),(0.,)*6)
    return ContextProposer(m,LatticePolicy(1.,0.,declared_only=True),_digest(G.to_object()))


class GroupTests(unittest.TestCase):
    def test_three_trees_two_groups(self):
        t,e=fixture();self.assertEqual(len(e["trees"]),3);self.assertEqual(len(e["groups"]),2)
        self.assertEqual(sorted(len(g[1]) for g in e["groups"]),[1,2])
    def test_same_lexical_different_attachment(self):
        _,e=fixture();g=next(g for g in e["groups"] if len(g[1])==2)
        self.assertEqual(lexical_signature(g[1][0]),lexical_signature(g[1][1]))
        self.assertNotEqual(g[1][0].signature,g[1][1].signature)
    def test_dual_role_groups(self):
        t=flat_tokens("conjecturou que "+A);trees,_=chart(t,{(0,2):("report","possible"),(2,5):("event",)})
        self.assertEqual(len(group_trees(trees)),2)
    def test_duplicate_tree_dedup(self):
        _,e=fixture();t=e["trees"][0]
        self.assertEqual(len(group_trees((t,t))[0][1]),1)
    def test_signature_marker_interval(self):
        _,e=fixture();g=next(g for g in e["groups"] if len(g[1])==2)
        self.assertIn((0,2,"report"),g[0]);self.assertIn((2,5,"event"),g[0])
    def test_all_subsets(self):
        t,e=fixture();o=subset_options(t,e,"structured")
        self.assertEqual(len(o),4);self.assertEqual(o[0][0],())
        self.assertEqual(sorted(len(s) for s,v in o),[0,1,2,3])
    def test_never_split_attachment_group(self):
        t,e=fixture();group=next(g for g in e["groups"] if len(g[1])==2)
        o=subset_options(t,e,"structured")
        self.assertEqual(target_index(o,[group[1][0].signature]),0)
    def test_target_complete_set(self):
        t,e=fixture();o=subset_options(t,e,"additive")
        gold=[x.signature for x in e["trees"]];i=target_index(o,gold)
        self.assertNotEqual(i,0);self.assertEqual(set(o[i][0]),set(gold))
    def test_target_missing(self):
        t,e=fixture();self.assertEqual(target_index(subset_options(t,e,"structured"),["unknown"]),0)
    def test_target_ood(self):
        t,e=fixture();self.assertEqual(target_index(subset_options(t,e,"structured"),[]),0)
    def test_set_interactions(self):
        t,e=fixture();a=subset_options(t,e,"additive");s=subset_options(t,e,"structured")
        self.assertEqual([x[0] for x in a],[x[0] for x in s])
        self.assertFalse(any(k.startswith("set:") for k in a[-1][1]))
        self.assertTrue(any(k.startswith("set:") for k in s[-1][1]))
    def test_group_cap(self):
        t,e=fixture();e["groups"]=e["groups"]*4
        with self.assertRaisesRegex(ScopeError,"review_group_limit"):subset_options(t,e,"structured")
    def test_limit_options(self):self.assertEqual(MAX_SET_OPTIONS,2**MAX_GROUPS)
    def test_order_deterministic(self):
        _,e=fixture();self.assertEqual(group_trees(e["trees"]),group_trees(tuple(reversed(e["trees"]))))
    def test_merge_features(self):
        t,e=fixture();g=next(g for g in e["groups"] if len(g[1])==1)
        self.assertIn("merge:pattern:regi|libe",group_features(t,g,e))


class FusionTests(unittest.TestCase):
    def test_merge_report_event(self):
        t=flat_tokens("registrou que "+A)
        self.assertEqual(fusion_candidates(t,{(0,2):("report",),(2,5):("event",)},{}),{(0,5):(2,)})
    def test_no_merge_intent(self):
        t=flat_tokens("planejou "+A);self.assertEqual(fusion_candidates(t,{(0,1):("intend",),(1,4):("event",)},{}),{})
    def test_exact_alias_priority(self):
        t=flat_tokens("registrou que "+A)
        self.assertEqual(fusion_candidates(t,{(0,2):("report",),(2,5):("event",)},{(0,5):(("report",),None,False)}),{})
    def test_limit_merge(self):
        t=flat_tokens("registrou que um dois três quatro cinco seis sete")
        self.assertEqual(fusion_candidates(t,{(0,2):("report",),(2,9):("event",)},{}),{})
    def test_reserved_merge(self):
        t=flat_tokens("não relatou que "+A)
        self.assertEqual(fusion_candidates(t,{(0,3):("report",),(3,6):("event",)},{}),{})
    def test_nonrecursive(self):
        t=flat_tokens("relatou que registrou que "+A)
        r=fusion_candidates(t,{(0,2):("report",),(2,4):("report",),(4,7):("event",)},{})
        self.assertEqual(r,{(2,7):(4,)})
    def test_no_connector_merge(self):
        t=flat_tokens("registrou que depois "+A)
        self.assertEqual(fusion_candidates(t,{(0,2):("report",),(3,6):("event",)},{}),{})
    def test_declared_only_route(self):
        r=declared_result(flat_tokens(A),DECL)
        self.assertEqual(r["status"],"proposed");self.assertEqual(r["source"],"declared")


class SetLearning(unittest.TestCase):
    def setUp(self):
        self.m=SetNet("structured",("a","b","c","d","e"),(.1,.2,-.1,.05,-.02))
        self.s=SetExample(((("a",1.),),(("b",.4),("c",.8)),(("b",.9),("d",.3))),2)
    def test_gradient(self):
        _,g=set_loss_gradient(self.m,self.s);h=1e-5
        for k in range(5):
            w=list(self.m.w);w[k]+=h;plus=set_loss_gradient(replace(self.m,w=w),self.s)[0]
            w[k]-=2*h;minus=set_loss_gradient(replace(self.m,w=w),self.s)[0]
            self.assertAlmostEqual(g[k],(plus-minus)/(2*h),places=6)
    def test_inactive_weight(self):
        _,g=set_loss_gradient(self.m,self.s);self.assertEqual(g[-1],0.)
    def test_zero_loss_single_reject(self):
        l,g=set_loss_gradient(self.m,SetExample(((("a",1.),),),0));self.assertAlmostEqual(l,0.);self.assertTrue(all(x==0 for x in g))
    def test_roundtrip(self):self.assertEqual(self.m,SetNet.from_object(self.m.to_object()))
    def test_invalid_schema(self):
        o=self.m.to_object();o["schema"]=True
        with self.assertRaises(ValueError):SetNet.from_object(o)
    def test_invalid_target(self):
        with self.assertRaises(ValueError):SetExample(self.s.vectors,3)
    def test_invalid_duplicate_feature(self):
        with self.assertRaises(ValueError):SetExample(((("a",1.),("a",1.)),),0)
    def test_invalid_feature_nan(self):
        with self.assertRaises(ValueError):SetExample(((("a",float("nan")),),),0)
    def test_scores_normalized(self):
        p=self.m.scores((((),{"a":1.}), (("tree",),{"b":1.})))
        self.assertAlmostEqual(sum(p),1.)
    def test_deterministic_training(self):
        a=train_sets((self.s,), (self.s,),mode="structured",seed=17,epochs=3)
        b=train_sets((self.s,), (self.s,),mode="structured",seed=17,epochs=3)
        self.assertEqual(a,b);self.assertLess(a[2][-1]["train_ce"],a[2][0]["train_ce"])
    def test_vocabulary_train_only(self):
        v=SetExample(((("novel",1.),), (("a",1.),)),0)
        m,*_=train_sets((self.s,), (v,),mode="structured",seed=17,epochs=1)
        self.assertNotIn("novel",m.features)


class PolicyTests(unittest.TestCase):
    def test_win(self):self.assertEqual(SetPolicy(.5,.1).decide((.1,.7,.2)),1)
    def test_reject_wins(self):self.assertEqual(SetPolicy(.1,0.).decide((.8,.2)),0)
    def test_tie(self):self.assertEqual(SetPolicy(.1,0.).decide((.1,.45,.45)),0)
    def test_margin(self):self.assertEqual(SetPolicy(.3,.2).decide((.1,.5,.4)),0)
    def test_confidence(self):self.assertEqual(SetPolicy(.8,0.).decide((.1,.7,.2)),0)
    def test_declared_only(self):self.assertEqual(SetPolicy(0.,0.,True).decide((.1,.9)),0)
    def test_invalid_probability(self):
        with self.assertRaises(ValueError):SetPolicy(.1,0.).decide((.3,.3))
    def test_policy_invalid(self):
        for x in (True,-1,2,float("nan")):
            with self.assertRaises(ValueError):SetPolicy(x,0.)
    def test_group_selection_complete(self):
        t,e=fixture();o=subset_options(t,e,"structured");i=next(i for i,(s,v) in enumerate(o) if len(s)==2)
        p=tuple(1. if j==i else 0. for j in range(len(o)))
        r=reviewed_result(t,e,o,p,SetPolicy(.5,0.));self.assertEqual(r["status"],"ambiguous");self.assertEqual(len(r["candidates"]),2)
    def test_guard_no_partial(self):
        t,e=fixture();o=subset_options(t,e,"structured")
        r=reviewed_result(t,e,o,(.25,)*4,SetPolicy(.1,0.));self.assertEqual(r["candidates"],[])
    def test_bad_option_distribution(self):
        t,e=fixture();o=subset_options(t,e,"structured")
        with self.assertRaises(ValueError):reviewed_result(t,e,o,(.5,.5),SetPolicy(0.,0.))
    def test_proposer_roundtrip(self):
        gen=dummy_generator();m=SetNet("additive",("reject:bias",),(0.,))
        p=StructuredProposer(m,SetPolicy(1.,1.,True),_digest(gen.to_object()),_digest(G.to_object()))
        self.assertEqual(p,StructuredProposer.from_object(p.to_object()))
    def test_generator_hash(self):
        gen=dummy_generator();m=SetNet("additive",("reject:bias",),(0.,))
        p=StructuredProposer(m,SetPolicy(1.,1.,True),"0"*64,_digest(G.to_object()))
        with self.assertRaises(ValueError):p.propose(G,C,gen,A)
    def test_no_state(self):
        gen=dummy_generator();m=SetNet("additive",("reject:bias",),(0.,))
        p=StructuredProposer(m,SetPolicy(1.,1.,True),_digest(gen.to_object()),_digest(G.to_object()))
        for text,status in ((A,"proposed"),("relatou que "+A+" depois "+B,"ambiguous"),("???","abstained")):
            r=p.propose(G,C,gen,text);self.assertEqual(r["status"],status);self.assertFalse({"state","terminal","trace","initial"}&set(r))
    def test_bad_input(self):
        gen=dummy_generator();p=StructuredProposer(SetNet("structured",("reject:bias",),(0.,)),SetPolicy(0.,0.),_digest(gen.to_object()),_digest(G.to_object()))
        self.assertEqual(p.propose(G,C,gen,A+".")["reason"],"flat_words_required")
    def test_empty_envelope(self):
        gen=dummy_generator();e=review_envelope(flat_tokens("zzqzx"),DECL,gen)
        self.assertEqual(e["trees"],());self.assertEqual(e["reason"],"no_complete_parse")

if __name__=="__main__":unittest.main()
