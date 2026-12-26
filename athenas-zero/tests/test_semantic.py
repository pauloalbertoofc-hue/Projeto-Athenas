import copy
from dataclasses import replace
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import unittest

from athenas_zero import (Entity, PortugueseLexicon, Relation, SemanticLabel, SemanticMLP,
    SemanticSample, feature_keys, propose, sample_loss_and_gradient, train_semantic)

ROOT=Path(__file__).resolve().parents[1]


class NeuralMathTests(unittest.TestCase):
    def setUp(self):
        self.labels=(SemanticLabel("p",2),SemanticLabel("q",1))
        self.sample=SemanticSample("tem acesso",2,("p",))
        self.features=tuple(sorted(feature_keys(self.sample.phrase,2)|feature_keys("pronto",1)))
        self.model=SemanticMLP.initialized(self.features,self.labels,hidden=3,seed=7)

    def test_seeded_initialization(self):
        self.assertEqual(self.model,SemanticMLP.initialized(self.features,self.labels,hidden=3,seed=7))
        self.assertNotEqual(self.model,SemanticMLP.initialized(self.features,self.labels,hidden=3,seed=8))

    def test_parameter_count(self):
        self.assertEqual(self.model.parameter_count,3*(len(self.features)+1)+2*(3+1))

    def test_feature_normalization(self):
        self.assertEqual(feature_keys("  TEM  ACESSO ",2),feature_keys("tem acesso",2))
        self.assertIn("arity:2",feature_keys("tem acesso",2))
        self.assertIn("c:^te",feature_keys("tem acesso",2))

    def test_phrase_limits(self):
        for phrase in ("","não usa","tem acesso?","a"*161," ".join(["a"]*17)):
            with self.subTest(phrase=phrase),self.assertRaises(ValueError):feature_keys(phrase,2)
        for arity in (True,0,3):
            with self.assertRaises(ValueError):feature_keys("pronto",arity)

    def test_multilabel_scores_not_softmax(self):
        model=replace(self.model,w2=((0.,)*3,(0.,)*3),b2=(5.,5.))
        # Different arities: prediction only returns labels in requested arity.
        self.assertEqual(model.predict("tem acesso",2),frozenset({"p"}))
        self.assertEqual(model.predict("pronto",1),frozenset({"q"}))

    def test_no_lexical_feature_abstains(self):
        model=replace(self.model,b2=(10.,10.))
        scores,eligible=model.scores("zzqx",2)
        self.assertFalse(eligible);self.assertEqual(model.predict("zzqx",2),frozenset())

    def test_gradient_all_parameters(self):
        m=self.model;loss,g=sample_loss_and_gradient(m,self.sample)
        self.assertTrue(math.isfinite(loss))
        eps=1e-5;checked=0
        for name in ("w1","b1","w2","b2"):
            original=getattr(m,name)
            if name.startswith("w"):
                indexes=[(i,j) for i,row in enumerate(original) for j in range(len(row))]
            else:indexes=[(i,) for i in range(len(original))]
            for ix in indexes:
                def perturb(delta):
                    v=copy.deepcopy([list(row) for row in original] if name.startswith("w") else list(original))
                    if len(ix)==2:v[ix[0]][ix[1]]+=delta
                    else:v[ix[0]]+=delta
                    return replace(m,**{name:v})
                plus=sample_loss_and_gradient(perturb(eps),self.sample)[0]
                minus=sample_loss_and_gradient(perturb(-eps),self.sample)[0]
                numeric=(plus-minus)/(2*eps);analytic=g[name][ix[0]]
                if len(ix)==2:analytic=analytic[ix[1]]
                self.assertAlmostEqual(numeric,analytic,places=7,msg=f"{name}{ix}")
                checked+=1
        self.assertEqual(checked,m.parameter_count)

    def test_gradient_for_empty_and_multilabel(self):
        labels=(SemanticLabel("p",2),SemanticLabel("q",2))
        m=replace(self.model,labels=labels)
        for target in ((),("p","q")):
            sample=SemanticSample("tem acesso",2,target);_,g=sample_loss_and_gradient(m,sample)
            for i,d in enumerate(g["b2"]):
                self.assertGreater(d,0.) if not target else self.assertLess(d,0.)

    def test_large_logits_stable(self):
        m=replace(self.model,w2=((0.,)*3,(0.,)*3),b2=(-1000.,1000.))
        loss,_=sample_loss_and_gradient(m,self.sample)
        self.assertEqual(loss,1000.)

    def test_target_arity_validation(self):
        with self.assertRaises(ValueError):sample_loss_and_gradient(self.model,SemanticSample("tem acesso",2,("q",)))

    def test_train_only_vocabulary_and_determinism(self):
        train=(self.sample,SemanticSample("pronto",1,("q",)),SemanticSample("dormiu",1,()))
        val=(SemanticSample("pronto",1,("q",)),SemanticSample("zzqx",2,()))
        a=train_semantic(train,val,self.labels,seed=9,epochs=15)
        b=train_semantic(train,val,self.labels,seed=9,epochs=15)
        self.assertEqual(a,b);self.assertNotIn("w:zzqx",a[0].features)
        self.assertLess(a[2][-1]["train_bce"],a[2][0]["train_bce"])
        self.assertEqual(a[1],min(range(len(a[2])),key=lambda i:a[2][i]["validation_bce"]))

    def test_checkpoint_roundtrip(self):
        self.assertEqual(self.model,SemanticMLP.from_object(json.loads(json.dumps(self.model.to_object()))))

    def test_checkpoint_strict(self):
        for field,value in (("schema",True),("kind","causal_mlp"),("threshold",1.0),
                            ("threshold",float("nan")),("b1",[True]*3),("w1",[]),("features",["b","a"])):
            obj=self.model.to_object();obj[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):SemanticMLP.from_object(obj)
        obj=self.model.to_object();obj["extra"]=True
        with self.assertRaises(ValueError):SemanticMLP.from_object(obj)


class ProposalTests(unittest.TestCase):
    def setUp(self):
        labels=(SemanticLabel("p",2),SemanticLabel("q",2),SemanticLabel("u",1))
        features=tuple(sorted(feature_keys("usa",2)|feature_keys("pronto",1)))
        m=SemanticMLP.initialized(features,labels,hidden=2,seed=1)
        # Deterministic test stub: all scores near one, not claimed learned.
        self.model=replace(m,w2=((0.,0.),)*3,b2=(5.,5.,5.))
        self.lex=PortugueseLexicon((Entity("a",("person",),("ana","central")),
                                   Entity("b",("person",),("ana",)),
                                   Entity("x",("room",),("sala","central")),
                                   Entity("y",("room",),("sala",))),
                                (Relation("p",2,("usa",),"person","room"),
                                 Relation("q",2,("reserva",),"person","room"),
                                 Relation("u",1,("pronto",),"person")))

    def test_set_valued_proposals(self):
        r=propose(self.model,self.lex,"ana","usa","sala")
        self.assertEqual(len(r["candidates"]),8)
        self.assertEqual({x["predicate"] for x in r["candidates"]},{"p","q"})

    def test_direct_alias_type_filter_and_signed(self):
        r=propose(self.model,self.lex,"central","usa","central",negative=True)
        self.assertEqual({tuple(q["terms"]) for q in r["candidates"]},{("a","x")})
        self.assertTrue(all(q["negative"] for q in r["candidates"]))

    def test_unary_arity_filter(self):
        r=propose(self.model,self.lex,"central","pronto")
        self.assertEqual(r["candidates"],[{"predicate":"u","terms":["a"],"negative":False}])

    def test_proposals_only_no_execution(self):
        r=propose(self.model,self.lex,"ana","usa","sala")
        self.assertEqual(r["scope"],"unverified_neural_suggestions_only")
        self.assertNotIn("execution",r);self.assertNotIn("verified_answer",r)
        self.assertTrue(all("id" not in x for x in r["candidates"]))

    def test_unknown_alias_abstention(self):
        r=propose(self.model,self.lex,"estranha","usa","sala")
        self.assertEqual((r["status"],r["reason"],r["candidates"]),("abstained","unknown_entity_alias",[]))

    def test_wrong_type_abstention(self):
        r=propose(self.model,self.lex,"sala","usa","ana")
        self.assertEqual(r["reason"],"no_compatible_proposal");self.assertFalse(r["candidates"])

    def test_absent_and_wrong_arity_relation_not_proposed(self):
        lex=PortugueseLexicon(self.lex.entities,(Relation("p",1,("pronto",)),))
        r=propose(self.model,lex,"ana","usa","sala")
        self.assertFalse(r["candidates"])

    def test_candidate_limit_no_partial(self):
        lex=PortugueseLexicon(tuple(Entity(f"e{i}",("t",),("x",)) for i in range(17)),
                             (Relation("u",1,("pronto",)),))
        r=propose(self.model,lex,"x","pronto")
        self.assertEqual((r["reason"],r["candidates"]),("candidate_limit",[]))

    def test_combination_limit_no_partial(self):
        lex=PortugueseLexicon(tuple(Entity(f"e{i}",("t",),("x",)) for i in range(100))+
                             (Entity("other",("other",),("o",)),),
                             (Relation("p",2,("usa",),"other","t"),))
        r=propose(self.model,lex,"x","usa","x")
        self.assertEqual((r["reason"],r["candidates"]),("combination_limit",[]))

    def test_polarity_not_coerced(self):
        with self.assertRaises(ValueError):propose(self.model,self.lex,"ana","usa","sala",negative=1)


class ExperimentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        spec=importlib.util.spec_from_file_location("train_semantic",ROOT/"experiments"/"train_semantic.py")
        cls.ex=importlib.util.module_from_spec(spec);spec.loader.exec_module(cls.ex)
        cls.labels,cls.splits=cls.ex.load_data()
        cls.report=json.loads(cls.ex.REPORT.read_text(encoding="utf-8"))
        cls.model=SemanticMLP.from_object(json.loads(cls.ex.CHECKPOINT.read_text(encoding="utf-8")))

    def test_group_holdout_and_train_only_features(self):
        self.assertEqual({k:len(v) for k,v in self.splits.items()},{"train":98,"validation":32,"test":54})
        groups={k:{r["group"] for r,_ in v} for k,v in self.splits.items()}
        self.assertFalse(groups["train"]&groups["test"]);self.assertFalse(groups["validation"]&groups["test"])
        known=set().union(*(feature_keys(x.phrase,x.arity) for _,x in self.splits["train"]))
        self.assertEqual(set(self.model.features),known)

    def test_report_artifact_digests(self):
        for key,path in (("corpus_sha256",self.ex.CORPUS),("checkpoint_sha256",self.ex.CHECKPOINT)):
            self.assertEqual(self.report[key],hashlib.sha256(path.read_bytes()).hexdigest())

    def test_selected_metrics_reproduce(self):
        metrics,rows=self.ex.score_metrics(self.splits["test"],lambda x:self.model.predict(x.phrase,x.arity))
        self.assertEqual(metrics,self.report["selected_test"])
        entry=next(x for x in self.report["models"] if x["seed"]==self.report["selected_seed"])
        self.assertEqual(rows,entry["test_rows"])
        self.assertEqual((metrics["exact"],metrics["ood_false_accept"]),(43,9))

    def test_selection_is_validation_only(self):
        models=self.report["models"]
        best=max(models,key=lambda m:(m["validation"]["exact"],-m["validation"]["ood_false_accept"],
              -m["validation"]["fp"],-m["history"][m["best_epoch"]]["validation_bce"],-m["seed"]))
        self.assertEqual(best["seed"],self.report["selected_seed"])
        for m in models:self.assertEqual(m["best_epoch"],min(range(len(m["history"])),key=lambda i:m["history"][i]["validation_bce"]))

    def test_grounding_reproduction(self):
        result=self.ex.ground_test(self.model,self.splits["test"])
        self.assertEqual(result,self.report["grounding"])
        self.assertEqual(result["counts"]["invalid_candidates"],0)

    def test_cli(self):
        result=self.ex.cli_acceptance()
        self.assertEqual(result,self.report["cli_cases"]);self.assertTrue(all(x["passed"] for x in result))


if __name__=="__main__":unittest.main()
