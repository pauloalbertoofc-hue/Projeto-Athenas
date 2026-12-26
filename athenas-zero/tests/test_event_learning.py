import copy
from dataclasses import replace
import importlib.util
import json
from pathlib import Path
import unittest

from athenas_zero import (EventAlias, EventClass, EventNet, EventPolicy, EventSample, LearnedEvents,
    SemanticLabel, State, TemporalContract, event_classes, event_features, event_loss_gradient,
    temporal_fingerprint, train_events)

ROOT=Path(__file__).resolve().parents[1]


class EventNetworkTests(unittest.TestCase):
    def setUp(self):
        self.classes=(EventClass(2,"access",State.ACTIVE),EventClass(2,"access",State.INACTIVE),
                      EventClass(2,None,None),EventClass(1,"ready",State.ACTIVE),EventClass(1,None,None))
        self.samples=(EventSample("abriu entrada",self.classes[0]),EventSample("fechou entrada",self.classes[1]),
                      EventSample("talvez entrada",self.classes[2]),EventSample("ficou pronta",self.classes[3]),
                      EventSample("quis ficar pronta",self.classes[4]))
        self.features=tuple(sorted(set().union(*(event_features(x.text,x.target.arity) for x in self.samples))))
        self.model=EventNet.initialized(self.features,self.classes,width=2,seed=17)

    def test_class_schema_roundtrip(self):
        for c in self.classes:
            self.assertEqual(EventClass.from_object(c.to_object()),c)

    def test_invalid_classes(self):
        for args in ((True,"x",State.ACTIVE),(1,"not good",State.ACTIVE),(1,"x","active"),(2,None,State.UNKNOWN),(3,None,None)):
            with self.subTest(args=args),self.assertRaises(ValueError):EventClass(*args)

    def test_event_feature_boundaries(self):
        for text in ("não abriu","abriu depois fechou","abriu e fechou","abriu, fechou","x "*9,""):
            with self.subTest(text=text),self.assertRaises(ValueError):event_features(text,2)

    def test_feature_normalization(self):
        self.assertEqual(event_features("  ABRIU  ENTRADA",2),event_features("abriu entrada",2))

    def test_parameter_count(self):
        self.assertEqual(self.model.parameter_count,2*(len(self.features)+1)+5*3)

    def test_probability_mass_arity_masked(self):
        a,l=self.model.scores("abriu entrada",2)
        self.assertTrue(l);self.assertAlmostEqual(sum(x for _,x in a),1.)
        self.assertEqual(tuple(c for c,_ in a),self.classes[:3])
        b,_=self.model.scores("ficou pronta",1)
        self.assertAlmostEqual(sum(x for _,x in b),1.)
        self.assertEqual(tuple(c for c,_ in b),self.classes[3:])

    def test_no_lexical_support(self):
        _,l=self.model.scores("zzqzx",2);self.assertFalse(l)

    def test_gradients_all_parameters(self):
        s=self.samples[0];loss,gradient=event_loss_gradient(self.model,s);self.assertGreater(loss,0)
        eps=1e-5
        for name in ("w","b","v","c"):
            original=getattr(self.model,name);matrix=name in ("w","v")
            for i,row in enumerate(original):
                for j in range(len(row) if matrix else 1):
                    def shifted(sign):
                        val=[list(r) for r in original] if matrix else list(original)
                        if matrix:val[i][j]+=sign*eps
                        else:val[i]+=sign*eps
                        return event_loss_gradient(replace(self.model,**{name:val}),s)[0]
                    numeric=(shifted(1)-shifted(-1))/(2*eps)
                    analytic=gradient[name][i][j] if matrix else gradient[name][i]
                    self.assertAlmostEqual(numeric,analytic,places=7,msg=(name,i,j))

    def test_masked_head_has_zero_gradient(self):
        _,g=event_loss_gradient(self.model,self.samples[0])
        self.assertEqual(g["v"][3:],((0.,0.),(0.,0.)))
        self.assertEqual(g["c"][3:],(0.,0.))

    def test_stable_extreme_logits(self):
        m=replace(self.model,c=(1000.,-1000.,0.,1000.,-1000.))
        _,g=event_loss_gradient(m,self.samples[1])
        self.assertAlmostEqual(sum(x for _,x in m.scores("entrada",2)[0]),1.)
        self.assertTrue(all(abs(x)<=1 for x in g["c"]))

    def test_strict_model_schema(self):
        o=self.model.to_object()
        self.assertEqual(EventNet.from_object(json.loads(json.dumps(o))),self.model)
        for modified in ({**o,"schema":True},{**o,"extra":1},{**o,"kind":"other"},{**o,"v":[[1.]]},
                         {**o,"c":[float("nan")]*5},{**o,"features":list(reversed(o["features"]))}):
            with self.subTest(modified=modified),self.assertRaises(ValueError):EventNet.from_object(modified)

    def test_arity_requires_reject_class(self):
        with self.assertRaises(ValueError):EventNet.initialized(self.features,self.classes[:-1],width=2,seed=1)

    def test_training_deterministic_vocab_and_selection(self):
        val=(EventSample("zanzibar",self.classes[2]),)
        args=dict(width=2,seed=29,epochs=5,rate=.2)
        a=train_events(self.samples,val,self.classes,**args);b=train_events(self.samples,val,self.classes,**args)
        self.assertEqual(a,b)
        m,epoch,history=a
        self.assertNotIn("w:zanzibar",m.features)
        self.assertEqual(history[epoch]["validation_ce"],min(e["validation_ce"] for e in history))
        self.assertEqual(len(history),6)

    def test_training_reduces_simple_train_loss(self):
        m,epoch,h=train_events(self.samples,self.samples,self.classes,width=4,seed=3,epochs=30,rate=.2)
        self.assertLess(h[epoch]["train_ce"],h[0]["train_ce"])

    def test_invalid_training_budget(self):
        for change in ({"epochs":True},{"epochs":0},{"rate":0},{"width":0}):
            args=dict(width=2,seed=1,epochs=2);args.update(change)
            with self.subTest(change=change),self.assertRaises(ValueError):train_events(self.samples,self.samples,self.classes,**args)


class EventPolicyTests(unittest.TestCase):
    def setUp(self):
        self.a=EventClass(2,"access",State.ACTIVE);self.b=EventClass(2,"access",State.INACTIVE)
        self.o=EventClass(2,None,None)

    def test_confidence_and_margin(self):
        scores=((self.a,.7),(self.b,.2),(self.o,.1))
        self.assertEqual(EventPolicy(.7,.4).decide(scores,True)[0],self.a)
        self.assertIsNone(EventPolicy(.8,.1).decide(scores,True)[0])
        self.assertIsNone(EventPolicy(.5,.6).decide(scores,True)[0])

    def test_unsupported_class_and_lexical(self):
        self.assertEqual(EventPolicy(0,0).decide(((self.a,.1),(self.o,.9)),True)[1],"unsupported_class")
        self.assertEqual(EventPolicy(0,0).decide(((self.a,.9),(self.o,.1)),False)[1],"no_known_lexical_feature")

    def test_tie_abstains(self):
        self.assertIsNone(EventPolicy(0,0).decide(((self.a,.5),(self.b,.5)),True)[0])

    def test_fallback_always_abstains(self):
        self.assertEqual(EventPolicy(0,0,True).decide(((self.a,1.),(self.o,0.)),True)[1],"policy_always_abstain")

    def test_invalid_scores(self):
        for scores in (((self.a,.8),(self.o,.8)),((self.a,.5),(self.a,.5)),((self.a,float("nan")),(self.o,0.)),
                       ((self.a,.5),(EventClass(1,None,None),.5))):
            with self.subTest(scores=scores),self.assertRaises(ValueError):EventPolicy(0,0).decide(scores,True)

    def test_invalid_policy(self):
        for args in ((-1,0),(0,1.1),(True,0),(0,float("inf")),(0,0,1)):
            with self.subTest(args=args),self.assertRaises(ValueError):EventPolicy(*args)


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.contract=TemporalContract((SemanticLabel("access",2),SemanticLabel("reserve",2)),
            (EventAlias("access",2,("liberou",),State.ACTIVE),EventAlias("reserve",2,("reservou",),State.ACTIVE)))
        classes=event_classes(self.contract);features=tuple(sorted(event_features("concedeu",2)))
        m=EventNet.initialized(features,classes,width=2,seed=1)
        # Deterministic toy checkpoint always suggests access inactive for
        # lexically supported novel inputs. No claim of learned performance.
        target=EventClass(2,"access",State.INACTIVE)
        m=replace(m,v=tuple((0.,0.) for _ in classes),c=tuple(10. if q==target else -10. for q in classes))
        self.review=LearnedEvents(m,EventPolicy(.5,.2),temporal_fingerprint(self.contract))

    def test_declared_alias_priority(self):
        r=self.review.interpret(self.contract,"liberou",2)
        self.assertEqual(r["terminal"]["access"],"active")
        self.assertEqual(r["trace"][0]["recognition"]["source"],"declared")

    def test_novel_event_resolution(self):
        r=self.review.interpret(self.contract,"concedeu",2)
        self.assertEqual(r["terminal"]["access"],"inactive")
        self.assertEqual(r["trace"][0]["recognition"]["source"],"learned")

    def test_retro_order(self):
        r=self.review.interpret(self.contract,"liberou depois de concedeu",2)
        self.assertEqual(r["terminal"]["access"],"active")
        self.assertEqual([s["surface_index"] for s in r["trace"]],[1,0])

    def test_negated_learned_event_preserves_state(self):
        r=self.review.interpret(self.contract,"liberou depois não concedeu",2)
        self.assertEqual(r["terminal"]["access"],"active")
        self.assertTrue(r["trace"][-1]["negated_event"])

    def test_unknown_suffix_abstains_atomically(self):
        r=self.review.interpret(self.contract,"liberou depois zzqzx",2)
        self.assertIsNone(r["terminal"]);self.assertEqual(r["trace"],[])
        self.assertEqual(r["active_predicates"],[])

    def test_nested_scope_blocks_even_high_confidence(self):
        r=self.review.interpret(self.contract,"liberou depois de concedeu depois reservou",2)
        self.assertEqual(r["reason"],"mixed_or_nested_temporal_scope")

    def test_double_negation_blocks(self):
        r=self.review.interpret(self.contract,"liberou depois não não concedeu",2)
        self.assertEqual(r["learned_rejection"],"unsupported_event_structure")

    def test_fallback_preserves_declared_only(self):
        c=replace(self.review,policy=EventPolicy(1,1,True))
        self.assertEqual(c.interpret(self.contract,"liberou",2)["status"],"interpreted")
        self.assertEqual(c.interpret(self.contract,"liberou depois concedeu",2)["status"],"abstained")

    def test_contract_hash_and_class_mismatch(self):
        changed=replace(self.contract,aliases=(replace(self.contract.aliases[0],effect=State.INACTIVE),self.contract.aliases[1]))
        with self.assertRaises(ValueError):self.review.interpret(changed,"liberou",2)
        with self.assertRaises(ValueError):replace(self.review,contract_sha256=temporal_fingerprint(changed)).interpret(self.contract,"liberou",2)

    def test_checkpoint_roundtrip(self):
        o=self.review.to_object();self.assertEqual(LearnedEvents.from_object(json.loads(json.dumps(o))),self.review)
        with self.assertRaises(ValueError):LearnedEvents.from_object({**o,"schema":True})
        with self.assertRaises(ValueError):replace(self.review,contract_sha256="bad")

    def test_no_executable_output(self):
        r=self.review.interpret(self.contract,"concedeu",2)
        self.assertEqual(r["recognition_scope"],"experimental_learned_event_suggestions_only")
        self.assertFalse({"candidates","execution","confirmation","selected_id"}&set(r))


class ArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("experiment_017",ROOT/"experiments/train_event_learning.py")
        cls.e=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.e)
        e=cls.e;cls.report=e.load(e.REPORT)
        cls.contract=TemporalContract.from_object(e.load(e.CONTRACT))
        cls.selected=LearnedEvents.from_object(e.load(e.CHECKPOINT))
        cls.splits,cls.seq,cls.ids=e.load_data(cls.contract)

    def test_corpus_partitions(self):
        self.assertEqual({k:len(v) for k,v in self.splits.items()},{"train":232,"validation":64,"calibration":64,"test":96})
        self.assertEqual(len(self.seq),144)

    def test_hashes(self):
        self.assertEqual(self.e.sha(self.e.CHECKPOINT),self.report["checkpoint_sha256"])
        for p,sha in self.report["data_sha256"].items():self.assertEqual(self.e.sha(ROOT/p),sha)
        self.assertEqual(temporal_fingerprint(self.contract),self.selected.contract_sha256)

    def test_selected_validation_only(self):
        es=self.report["entries"];i=self.report["selected_index"]
        self.assertEqual(i,min(range(len(es)),key=lambda i:(es[i]["validation_ce"],es[i]["seed"])))
        self.assertTrue(all(e["validation_ce"]==min(h["validation_ce"] for h in e["history"]) for e in es))

    def test_calibration_fallback_and_test(self):
        e=self.e;s=self.splits
        (p,m),grid=e.calibrate(s["calibration"],e.score_cache(self.selected.model,s["calibration"]))
        self.assertEqual(p,self.selected.policy);self.assertTrue(p.always_abstain)
        self.assertEqual(m,self.report["calibration"]);self.assertEqual(grid,self.report["calibration_grid"])
        metrics=e.event_metrics(s["test"],e.predict(e.score_cache(self.selected.model,s["test"]),p))
        self.assertEqual(metrics,self.report["test"]["calibrated"])
        self.assertIsNone(metrics["risk"]);self.assertFalse(e.event_pass(metrics))

    def test_sequence_reproduction(self):
        e=self.e
        r=e.sequence_eval(self.seq,lambda r:self.selected.interpret(self.contract,r["text"],r["arity"],r["initial"]))
        self.assertEqual(r,self.report["sequence"]["calibrated_hybrid"])
        self.assertEqual(self.report["sequence"]["oracle_events"]["metrics"]["supported_exact"],120)
        self.assertEqual(self.report["sequence"]["fixed_hybrid"]["metrics"]["terminal_correct_trace_wrong"],22)

    def test_cli(self):
        self.assertEqual(self.e.cli_checks(self.selected,self.contract,self.splits["test"][0][0]),self.report["cli_cases"])
        self.assertTrue(all(x["passed"] for x in self.report["cli_cases"]))


if __name__=="__main__":unittest.main()
