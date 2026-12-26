import importlib.util
import json
import math
from dataclasses import replace
from pathlib import Path
import sys
import unittest

from athenas_zero import (ConditionalEvents, EventAlias, EventClass, EventNet, EventPolicy, EventSample,
    FactoredEventNet, SemanticLabel, SequencePolicy, State, TemporalContract, event_classes, event_features,
    factored_loss_gradient, temporal_fingerprint, train_factored_events)
from athenas_zero.factored_events import _layout

ROOT=Path(__file__).resolve().parents[1]


class FactoredNetworkTests(unittest.TestCase):
    def setUp(self):
        self.contract=TemporalContract((SemanticLabel("access",2),SemanticLabel("reserve",2),SemanticLabel("ready",1)),
            (EventAlias("access",2,("liberou",),State.ACTIVE),EventAlias("reserve",2,("reservou",),State.ACTIVE),
             EventAlias("ready",1,("preparou",),State.ACTIVE)))
        self.classes=event_classes(self.contract)
        self.samples=(EventSample("abriu entrada",EventClass(2,"access",State.ACTIVE)),
            EventSample("cancelou reserva",EventClass(2,"reserve",State.INACTIVE)),
            EventSample("talvez entrada",EventClass(2,None,None)),EventSample("ficou pronta",EventClass(1,"ready",State.ACTIVE)),
            EventSample("quis preparar",EventClass(1,None,None)))
        self.features=tuple(sorted(set().union(*(event_features(x.text,x.target.arity) for x in self.samples))))
        self.model=FactoredEventNet.initialized(self.features,self.classes,width=2,seed=17)

    def test_distribution_sums_one(self):
        for text,a in (("abriu entrada",2),("ficou pronta",1)):
            scores,lexical=self.model.scores(text,a)
            self.assertTrue(lexical);self.assertAlmostEqual(sum(p for _,p in scores),1.)
            self.assertTrue(all(q.arity==a for q,_ in scores))

    def test_factorization_joint_product(self):
        o,p,e,_=self.model.factors("abriu entrada",2)
        self.assertAlmostEqual(sum(p.values()),1.)
        for ef in e.values():self.assertAlmostEqual(sum(ef.values()),1.)
        for q,v in self.model.scores("abriu entrada",2)[0]:
            self.assertAlmostEqual(v,o*p[q.predicate]*e[q.predicate][q.effect] if q.supported else 1-o)

    def test_loss_equals_negative_log_joint(self):
        for s in self.samples:
            score=dict(self.model.scores(s.text,s.target.arity)[0])[s.target]
            loss,_=factored_loss_gradient(self.model,s)
            self.assertAlmostEqual(loss,-math.log(score))

    def test_unsupported_masks_predicate_effect(self):
        s=self.samples[2];_,g=factored_loss_gradient(self.model,s)
        layout,_=_layout(self.classes);eligible=layout[2][0]
        for i,(v,c) in enumerate(zip(g["v"],g["c"])):
            if i not in eligible:self.assertEqual((v,c),((0.,0.),0.))
        self.assertNotEqual(sum(abs(g["c"][i]) for i in eligible),0.)

    def test_supported_masks_other_predicate_effect(self):
        _,g=factored_loss_gradient(self.model,self.samples[0]);layout,_=_layout(self.classes)
        occ,pred,_,efs=layout[2];eligible=set(occ+pred+efs["access"])
        for i,(v,c) in enumerate(zip(g["v"],g["c"])):
            if i not in eligible:self.assertEqual((v,c),((0.,0.),0.))

    def test_all_gradients_finite_differences(self):
        eps=1e-5
        for s in (self.samples[0],self.samples[2]):
            _,grad=factored_loss_gradient(self.model,s)
            for name in ("w","b","v","c"):
                original=getattr(self.model,name);matrix=name in ("w","v")
                for i,row in enumerate(original):
                    for j in range(len(row) if matrix else 1):
                        def shifted(sign):
                            val=[list(r) for r in original] if matrix else list(original)
                            if matrix:val[i][j]+=sign*eps
                            else:val[i]+=sign*eps
                            return factored_loss_gradient(replace(self.model,**{name:val}),s)[0]
                        numeric=(shifted(1)-shifted(-1))/(2*eps)
                        expected=grad[name][i][j] if matrix else grad[name][i]
                        self.assertAlmostEqual(numeric,expected,places=7,msg=(s.text,name,i,j))

    def test_extreme_logits_stability(self):
        m=replace(self.model,c=tuple(1000. if j%2 else -1000. for j in range(len(self.model.c))))
        loss,grad=factored_loss_gradient(m,self.samples[0])
        self.assertTrue(math.isfinite(loss))
        self.assertTrue(all(math.isfinite(x) for x in grad["c"]))

    def test_initial_shared_weights_match_flat(self):
        flat=EventNet.initialized(self.features,self.classes,width=2,seed=17)
        self.assertEqual(flat.w,self.model.w);self.assertEqual(flat.b,self.model.b)
        self.assertNotEqual(flat.parameter_count,self.model.parameter_count)

    def test_schema_roundtrip_strict(self):
        o=self.model.to_object();self.assertEqual(FactoredEventNet.from_object(json.loads(json.dumps(o))),self.model)
        for change in ({"schema":True},{"kind":"invalid"},{"extra":0},{"classes":o["classes"][:-1]},
                       {"c":[0.]},{"c":[float("nan")]*len(self.model.c)},{"features":list(reversed(o["features"]))}):
            with self.subTest(change=change),self.assertRaises(ValueError):FactoredEventNet.from_object({**o,**change})

    def test_no_known_lexical_features(self):
        self.assertFalse(self.model.scores("zzqzx",2)[1])

    def test_invalid_arity(self):
        for a in (True,0,3):
            with self.subTest(a=a),self.assertRaises(ValueError):self.model.scores("abriu entrada",a)

    def test_deterministic_training_and_validation_selection(self):
        val=(EventSample("zanzibar",EventClass(2,None,None)),)
        args=dict(width=2,seed=29,epochs=4,rate=.2)
        a=train_factored_events(self.samples,val,self.classes,**args);b=train_factored_events(self.samples,val,self.classes,**args)
        self.assertEqual(a,b)
        m,i,h=a;self.assertNotIn("w:zanzibar",m.features)
        self.assertEqual(h[i]["validation_ce"],min(x["validation_ce"] for x in h))

    def test_train_loss_decreases(self):
        m,i,h=train_factored_events(self.samples,self.samples,self.classes,width=4,seed=17,epochs=15,rate=.2)
        self.assertLess(h[i]["train_ce"],h[0]["train_ce"])

    def test_invalid_budget(self):
        with self.assertRaises(ValueError):train_factored_events(self.samples,self.samples,self.classes,width=2,seed=17,epochs=0)
        with self.assertRaises(ValueError):train_factored_events(self.samples,self.samples,self.classes,width=2,seed=17,rate=float("nan"))


class SequencePolicyTests(unittest.TestCase):
    def test_product_not_mean(self):
        p=SequencePolicy(.7)
        a,s,r=p.decide((.8,.8));self.assertFalse(a);self.assertAlmostEqual(s,.64)
        self.assertEqual(r,"sequence_score_below_threshold")
        self.assertTrue(p.decide((.8,))[0])
    def test_declared_exemption(self):
        self.assertTrue(SequencePolicy(1,True).decide(())[0])
        self.assertFalse(SequencePolicy(1,True).decide((1.,))[0])
    def test_invalid_values(self):
        for args in ((-1,False),(1.1,False),(True,False),(0,1)):
            with self.assertRaises(ValueError):SequencePolicy(*args)
        with self.assertRaises(ValueError):SequencePolicy(0).decide((1.1,))
    def test_schema(self):
        self.assertEqual(SequencePolicy.from_object(SequencePolicy(.7).to_object()),SequencePolicy(.7))
        with self.assertRaises(ValueError):SequencePolicy.from_object({"minimum_product":.5})


class HybridTests(unittest.TestCase):
    def setUp(self):
        self.contract=TemporalContract((SemanticLabel("access",2),SemanticLabel("reserve",2)),
            (EventAlias("access",2,("liberou",),State.ACTIVE),EventAlias("reserve",2,("reservou",),State.ACTIVE)))
        classes=event_classes(self.contract);features=tuple(sorted(event_features("concedeu",2)))
        m=FactoredEventNet.initialized(features,classes,width=2,seed=1)
        layout,_=_layout(classes);occ,pred,pr,ef=layout[2]
        # High-confidence invented toy weights only for contract tests.
        biases=[0.]*len(m.c)
        for indices,index in ((occ,1),(pred,pr.index("access")),(ef["access"],tuple(State).index(State.INACTIVE))):
            for i,j in enumerate(indices):biases[j]=3. if i==index else -3.
        self.model=replace(m,v=tuple((0.,0.) for _ in m.c),c=tuple(biases))
        self.hybrid=ConditionalEvents(self.model,EventPolicy(.2,.1),SequencePolicy(0),temporal_fingerprint(self.contract))

    def test_declared_alias_first(self):
        r=self.hybrid.interpret(self.contract,"liberou",2)
        self.assertEqual(r["terminal"]["access"],"active");self.assertEqual(r["trace"][0]["recognition"]["source"],"declared")

    def test_factor_diagnostics_product(self):
        r=self.hybrid.interpret(self.contract,"concedeu",2)
        d=r["trace"][0]["recognition"];self.assertEqual(r["terminal"]["access"],"inactive")
        self.assertAlmostEqual(d["confidence"],d["occurrence_score"]*d["predicate_score"]*d["effect_score"])

    def test_sequence_abstention_removes_trace(self):
        m=replace(self.hybrid,sequence_policy=SequencePolicy(1.))
        r=m.interpret(self.contract,"liberou depois concedeu",2)
        self.assertIsNone(r["terminal"]);self.assertEqual(r["trace"],[]);self.assertEqual(r["active_predicates"],[])
        self.assertEqual(r["reason"],"sequence_score_below_threshold")
        self.assertGreater(r["learned_sequence_score"],0)

    def test_sequence_fallback_keeps_alias_only(self):
        m=replace(self.hybrid,sequence_policy=SequencePolicy(1.,True))
        self.assertEqual(m.interpret(self.contract,"liberou",2)["status"],"interpreted")
        self.assertEqual(m.interpret(self.contract,"concedeu",2)["status"],"abstained")

    def test_failed_segment_no_score(self):
        r=self.hybrid.interpret(self.contract,"concedeu depois zzqzx",2)
        self.assertIsNone(r["terminal"]);self.assertIsNone(r["learned_sequence_score"]);self.assertFalse(r["trace"])

    def test_negation_and_retrospection(self):
        r=self.hybrid.interpret(self.contract,"liberou depois de concedeu",2)
        self.assertEqual(r["terminal"]["access"],"active")
        self.assertEqual([s["surface_index"] for s in r["trace"]],[1,0])
        r=self.hybrid.interpret(self.contract,"liberou depois não concedeu",2)
        self.assertEqual(r["terminal"]["access"],"active")

    def test_fingerprint_mismatch(self):
        c=replace(self.contract,aliases=(replace(self.contract.aliases[0],effect=State.INACTIVE),self.contract.aliases[1]))
        with self.assertRaises(ValueError):self.hybrid.interpret(c,"liberou",2)

    def test_roundtrip_and_non_executable(self):
        o=self.hybrid.to_object();self.assertEqual(ConditionalEvents.from_object(json.loads(json.dumps(o))),self.hybrid)
        r=self.hybrid.interpret(self.contract,"concedeu",2);self.assertFalse({"candidates","execution","confirmation"}&set(r))
        with self.assertRaises(ValueError):ConditionalEvents.from_object({**o,"schema":False})

    def test_flat_comparison_supported(self):
        flat=EventNet.initialized(self.model.features,self.model.classes,width=2,seed=17)
        c=replace(self.hybrid,model=flat);self.assertEqual(ConditionalEvents.from_object(c.to_object()),c)
        self.assertEqual(c.interpret(self.contract,"liberou",2)["status"],"interpreted")


class ArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0,str(ROOT/"experiments"))
        spec=importlib.util.spec_from_file_location("experiment_018",ROOT/"experiments/train_factored_events.py")
        cls.e=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.e)
        e=cls.e;cls.report=e.load(e.REPORT);cls.contract=TemporalContract.from_object(e.load(e.CONTRACT))
        cls.selected=ConditionalEvents.from_object(e.load(e.CHECKPOINT))
        cls.prior,cls.splits,cls.seq,cls.ids=e.load_data(cls.contract)

    def test_split_leakage_and_count(self):
        self.assertEqual(len(self.prior),232)
        self.assertEqual({k:len(v) for k,v in self.splits.items()},
                         {"train":216,"validation":108,"event_calibration":108,"sequence_calibration":108,"test":180})
        self.assertEqual({k:len(v) for k,v in self.seq.items()},{"validation":192,"sequence_calibration":192,"test":320})

    def test_hashes(self):
        e=self.e;r=self.report
        self.assertEqual(e.sha(e.CHECKPOINT),r["checkpoint_sha256"]["factored"])
        self.assertEqual(e.sha(e.FLAT_CHECKPOINT),r["checkpoint_sha256"]["flat"])
        for p,h in r["data_sha256"].items():self.assertEqual(e.sha(ROOT/p),h)
        for p,h in r["case_sha256"].items():self.assertEqual(e.sha(e.REPORT.parent/p),h)

    def test_best_validation_seed(self):
        for a in self.report["architectures"].values():
            es=a["seeds"]
            self.assertEqual(a["selected_index"],min(range(len(es)),key=lambda i:(es[i]["validation_ce"],es[i]["seed"])))

    def test_calibration_reproduction(self):
        e=self.e;a=self.report["architectures"]["factored"];s=self.splits
        (ep,em),_=e.calibrate(s["event_calibration"],e.score_cache(self.selected.model,s["event_calibration"]))
        self.assertEqual(ep,self.selected.event_policy);self.assertEqual(em,a["event_calibration"])
        cache=e.run_sequences(self.seq["sequence_calibration"],e.method(self.selected.model,self.contract,ep,SequencePolicy(0)))
        (sp,sm),_=e.calibrate_sequence(self.seq["sequence_calibration"],cache)
        self.assertEqual(sp,self.selected.sequence_policy);self.assertEqual(sm,a["sequence_calibration"])

    def test_test_metrics_reproduce_and_oracle(self):
        e=self.e;rows=self.seq["test"]
        result=e.run_sequences(rows,e.method(self.selected.model,self.contract,self.selected.event_policy,self.selected.sequence_policy))
        self.assertEqual(e.sequence_metrics(rows,result),self.report["sequence_test"]["factored_calibrated"])
        self.assertEqual(self.report["sequence_test"]["oracle_events"]["supported_exact"],240)
        self.assertEqual(self.report["sequence_test"]["oracle_events"]["ood_false_accept"],0)

    def test_cli_checks(self):
        self.assertEqual(self.e.cli_checks(self.selected,self.contract,self.splits["test"][0][0]),self.report["cli_cases"])
        self.assertTrue(all(x["passed"] for x in self.report["cli_cases"]))


if __name__=="__main__":unittest.main()
