import hashlib
import json
from pathlib import Path
import math
import unittest

from athenas_zero import (BOS, EOS, ContextDataset, ContextGroup,
                          NeuralLanguageModel, Tokenizer, load_corpus, train_language_model)


class CausalDatasetTests(unittest.TestCase):
    def setUp(self):
        self.tokenizer=Tokenizer()

    def test_document_boundaries_and_counts(self):
        data=ContextDataset.from_texts(self.tokenizer,["ab","a",""],2)
        actual={g.context:dict(g.targets) for g in data.groups}
        self.assertEqual(actual,{(BOS,BOS):{97:2,EOS:1},(BOS,97):{98:1,EOS:1},(97,98):{EOS:1}})
        self.assertEqual((data.documents,data.predicted_tokens,data.utf8_bytes),(3,6,3))

    def test_no_future_token_in_context(self):
        data=ContextDataset.from_texts(self.tokenizer,["abc","abd"],2)
        actual={g.context:dict(g.targets) for g in data.groups}
        self.assertEqual(actual[(97,98)],{99:1,100:1})
        self.assertNotIn((99,100),actual)

    def test_repeated_tokens_and_unicode_bytes(self):
        data=ContextDataset.from_texts(self.tokenizer,["éé","é"],1)
        self.assertEqual(data.predicted_tokens,8)
        self.assertEqual(data.utf8_bytes,6)

    def test_reject_empty_corpus(self):
        with self.assertRaises(ValueError):
            ContextDataset.from_texts(self.tokenizer,[],2)

    def test_reject_string_as_corpus(self):
        with self.assertRaises(TypeError):
            ContextDataset.from_texts(self.tokenizer,"abc",2)

    def test_invalid_windows(self):
        for window in (0,33,True,2.5):
            with self.subTest(window=window),self.assertRaises(ValueError):
                ContextDataset.from_texts(self.tokenizer,["a"],window)


class NeuralLanguageTests(unittest.TestCase):
    def setUp(self):
        self.tokenizer=Tokenizer()
        self.model=NeuralLanguageModel(self.tokenizer,window=2,embedding=2,hidden=3,seed=17)
        self.data=ContextDataset.from_texts(self.tokenizer,["aaa","ab",""],2)

    def cloned(self,parameters):
        return NeuralLanguageModel(self.tokenizer,window=2,embedding=2,hidden=3,parameters=parameters)

    def test_parameter_count(self):
        self.assertEqual(self.model.parameter_count,258*2+3*4+3+257*3+257)

    def test_initialization_deterministic_and_seed_sensitive(self):
        other=NeuralLanguageModel(self.tokenizer,window=2,embedding=2,hidden=3,seed=17)
        self.assertEqual(self.model.parameters,other.parameters)
        different=NeuralLanguageModel(self.tokenizer,window=2,embedding=2,hidden=3,seed=18)
        self.assertNotEqual(self.model.parameters,different.parameters)

    def test_probability_normalization_and_bos_mask(self):
        lp=self.model.log_probabilities((BOS,BOS))
        self.assertEqual(len(lp),258)
        self.assertEqual(lp[BOS],float("-inf"))
        self.assertAlmostEqual(math.fsum(math.exp(p) for p in lp),1.,places=13)
        self.assertTrue(math.isfinite(lp[EOS]))

    def test_uniform_zero_weights(self):
        model=self.cloned([0.]*self.model.parameter_count)
        m=model.evaluate(self.data)
        self.assertAlmostEqual(m.cross_entropy_nats,math.log(257),places=13)
        self.assertAlmostEqual(m.perplexity,257,places=10)

    def test_stable_large_logits(self):
        p=[0.]*self.model.parameter_count
        p[self.model.b2]=1000.
        p[self.model.b2+1]=-1000.
        lp=self.cloned(p).log_probabilities((BOS,BOS))
        self.assertAlmostEqual(lp[0],0.)
        self.assertAlmostEqual(lp[1],-2000.)
        self.assertAlmostEqual(math.fsum(math.exp(x) for x in lp),1.)

    def test_loss_weighted_grouped_matches_expanded(self):
        model=self.model
        grouped=model.loss_and_gradient(self.data.groups)
        expanded=[ContextGroup(g.context,((t,1),)) for g in self.data.groups
                  for t,count in g.targets for _ in range(count)]
        individual=model.loss_and_gradient(expanded)
        self.assertAlmostEqual(grouped[0],individual[0],places=13)
        for a,b in zip(grouped[1],individual[1]):
            self.assertAlmostEqual(a,b,places=13)
        self.assertAlmostEqual(model.evaluate(self.data).cross_entropy_nats,grouped[0],places=13)

    def test_finite_differences_every_parameter_block(self):
        model=self.model
        p=list(model.parameters)
        _,g=model.loss_and_gradient(self.data.groups)
        # Include repeated a and BOS embeddings, unused byte and EOS rows, all hidden
        # weights/biases, output rows of a, b, EOS, and an unobserved class.
        indices=set(range(97*2,99*2))|set(range(BOS*2,258*2))|{0,1}
        indices.update(range(model.w1,model.w2))
        for token in (0,97,98,EOS):
            k=model._class(token)
            indices.update(range(model.w2+k*model.hidden,model.w2+(k+1)*model.hidden))
            indices.add(model.b2+k)
        self.assertEqual(len(indices),41)
        for i in sorted(indices):
            with self.subTest(index=i):
                plus=p.copy(); minus=p.copy()
                plus[i]+=1e-5; minus[i]-=1e-5
                fd=(self.cloned(plus).evaluate(self.data).cross_entropy_nats-
                    self.cloned(minus).evaluate(self.data).cross_entropy_nats)/2e-5
                self.assertAlmostEqual(g[i],fd,delta=2e-8)

    def test_unseen_embedding_has_zero_gradient(self):
        _,g=self.model.loss_and_gradient(self.data.groups)
        self.assertEqual(g[0:2],(0.,0.))
        self.assertEqual(g[EOS*2:EOS*2+2],(0.,0.))

    def test_metrics_include_eos_and_original_bytes(self):
        m=self.model.evaluate(self.data)
        self.assertEqual(m.predicted_tokens,8)
        self.assertEqual(m.documents,3)
        self.assertEqual(m.utf8_bytes,5)
        self.assertAlmostEqual(m.bits_per_byte,m.cross_entropy_nats*8/(5*math.log(2)))

    def test_empty_text_has_no_bits_per_byte(self):
        data=ContextDataset.from_texts(self.tokenizer,[""],2)
        m=self.model.evaluate(data)
        self.assertIsNone(m.bits_per_byte)
        self.assertEqual(m.predicted_tokens,1)

    def test_context_contract(self):
        for context in ((BOS,), (EOS,BOS), (97,BOS), (BOS,258),(BOS,True),[BOS,BOS]):
            with self.subTest(context=context),self.assertRaises(ValueError):
                self.model.log_probabilities(context)

    def test_invalid_groups(self):
        for targets in ((),((BOS,1),),((99,0),),((99,True),),((99,1),(99,2))):
            with self.subTest(targets=targets),self.assertRaises(ValueError):
                self.model.loss_and_gradient([ContextGroup((BOS,BOS),targets)])
        with self.assertRaises(ValueError):
            self.model.loss_and_gradient([])

    def test_dataset_contract(self):
        for data in (ContextDataset.from_texts(self.tokenizer,["a"],1),
                     ContextDataset.from_texts(Tokenizer(((97,97),)),["a"],2)):
            with self.assertRaises(ValueError):
                self.model.evaluate(data)

    def test_checkpoint_exact_round_trip(self):
        model=NeuralLanguageModel(Tokenizer(((97,97),)),window=2,embedding=3,hidden=4)
        restored=NeuralLanguageModel.from_json(model.to_json())
        self.assertEqual(restored.parameters,model.parameters)
        self.assertEqual(restored.tokenizer,model.tokenizer)
        self.assertEqual(restored.log_probabilities((BOS,258)),model.log_probabilities((BOS,258)))

    def test_bad_checkpoints(self):
        for field,value in (("schema",True),("kind","other"),("parameters",[0.]),
                            ("parameters",[float("nan")]*self.model.parameter_count),("window",0)):
            obj=json.loads(self.model.to_json()); obj[field]=value
            with self.subTest(field=field),self.assertRaises((ValueError,TypeError)):
                NeuralLanguageModel.from_json(json.dumps(obj))
        with self.assertRaises(ValueError):
            NeuralLanguageModel.from_json('{"schema":1,"schema":1}')

    def test_invalid_dimensions_and_seed(self):
        for kwargs in ({"window":0},{"embedding":0},{"hidden":257},{"seed":True},{"parameters":[0.]}):
            with self.subTest(kwargs=kwargs),self.assertRaises((ValueError,TypeError)):
                NeuralLanguageModel(self.tokenizer,**kwargs)

    def forced(self,token):
        p=[0.]*self.model.parameter_count
        p[self.model.b2+self.model._class(token)]=100.
        return self.cloned(p)

    def test_greedy_eos(self):
        result=self.forced(EOS).complete("a")
        self.assertTrue(result.stopped_by_eos)
        self.assertEqual(result.text,"")
        self.assertEqual(result.generated_ids,())

    def test_max_token_limit(self):
        result=self.forced(97).complete("a",max_tokens=4)
        self.assertEqual(result.text,"aaaa")
        self.assertEqual(result.generated_ids,(97,)*4)
        self.assertFalse(result.stopped_by_eos)

    def test_invalid_utf8_reported_not_silently_discarded(self):
        result=self.forced(255).complete("",max_tokens=1)
        self.assertFalse(result.valid_utf8)
        self.assertEqual(result.text,"\ufffd")
        self.assertEqual(result.generated_ids,(255,))

    def test_sampling_reproducibility(self):
        a=self.model.complete("",max_tokens=8,temperature=.7,seed=42)
        b=self.model.complete("",max_tokens=8,temperature=.7,seed=42)
        self.assertEqual(a,b)
        self.assertNotIn(BOS,a.generated_ids)
        self.assertNotIn(EOS,a.generated_ids)

    def test_completion_bad_options(self):
        for kwargs in ({"max_tokens":0},{"temperature":-1.},{"temperature":1e-12},{"seed":True}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                self.model.complete("",**kwargs)

    def test_train_improves_and_selects_validation_best_without_mutation(self):
        train=ContextDataset.from_texts(self.tokenizer,["aaaa","aaaa","aaa"],2)
        valid=ContextDataset.from_texts(self.tokenizer,["aa"],2)
        initial=self.model.parameters
        r=train_language_model(self.model,train,valid,epochs=6,batch_groups=2,learning_rate=.05,seed=3)
        self.assertEqual(initial,self.model.parameters)
        self.assertEqual(len(r.history),7)
        best=min(r.history,key=lambda x:x.validation_ce)
        self.assertEqual(r.selected_epoch,best.epoch)
        self.assertAlmostEqual(r.model.evaluate(valid).cross_entropy_nats,best.validation_ce)
        self.assertLess(best.validation_ce,r.history[0].validation_ce)
        r2=train_language_model(self.model,train,valid,epochs=6,batch_groups=2,learning_rate=.05,seed=3)
        self.assertEqual(r.model.parameters,r2.model.parameters)
        self.assertEqual(r.history,r2.history)

    def test_epoch_zero_is_eligible_for_selection(self):
        train=ContextDataset.from_texts(self.tokenizer,["aaa"],2)
        valid=ContextDataset.from_texts(self.tokenizer,["bbb"],2)
        # Bias the starting distribution toward b and EOS, then train toward a.
        p=[0.]*self.model.parameter_count
        p[self.model.b2+98]=15.
        p[self.model.b2+self.model._class(EOS)]=15.-math.log(3)
        prior=self.cloned(p)
        result=train_language_model(prior,train,valid,epochs=3,batch_groups=32,learning_rate=.1)
        self.assertEqual(result.selected_epoch,0)
        self.assertEqual(result.model.parameters,prior.parameters)

    def test_invalid_training_configuration(self):
        for kwargs in ({"epochs":0},{"batch_groups":0},{"learning_rate":0},{"seed":True}):
            with self.subTest(kwargs=kwargs),self.assertRaises(ValueError):
                train_language_model(self.model,self.data,self.data,**kwargs)


class ReleasedCheckpointTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(__file__).resolve().parents[1]
        cls.data=cls.root/"data"/"synthetic_pt_v1"
        folder=cls.root/"models"/"synthetic_pt_v1"
        cls.payload=(folder/"causal_mlp_v1.json").read_bytes()
        cls.report=json.loads((folder/"evaluation_v1.json").read_text(encoding="utf-8"))
        cls.model=NeuralLanguageModel.from_json(cls.payload.decode("utf-8"))

    def test_release_hashes_and_shape(self):
        self.assertEqual(hashlib.sha256(self.payload).hexdigest(),self.report["checkpoint_sha256"])
        for filename,key in (("manifest.json","corpus_manifest_sha256"),("tokenizer_bpe64.json","tokenizer_sha256")):
            self.assertEqual(hashlib.sha256((self.data/filename).read_bytes()).hexdigest(),self.report[key])
        self.assertEqual(self.model.parameter_count,self.report["parameter_count"])
        self.assertEqual(self.model.tokenizer,Tokenizer.from_json((self.data/"tokenizer_bpe64.json").read_text()))

    def test_release_metrics_and_selection(self):
        corpus=load_corpus(self.data)
        for name in ("validation","test"):
            data=ContextDataset.from_texts(self.model.tokenizer,(d.text for d in getattr(corpus,name)),self.model.window)
            m=self.model.evaluate(data)
            expected=self.report["metrics"]["neural"][name]
            self.assertEqual(m.predicted_tokens,expected["predicted_tokens"])
            self.assertAlmostEqual(m.cross_entropy_nats,expected["cross_entropy_nats"],delta=1e-10)
            self.assertAlmostEqual(m.perplexity,expected["perplexity"],delta=1e-10)
            self.assertAlmostEqual(m.bits_per_byte,expected["bits_per_byte"],delta=1e-10)
        best=min(self.report["history"],key=lambda x:x["validation_ce"])
        self.assertEqual(best["epoch"],self.report["selected_epoch"])

    def test_release_samples_reproduced(self):
        for sample in self.report["samples"]:
            result=self.model.complete(sample["prompt"],temperature=sample["temperature"],seed=sample["seed"],max_tokens=80)
            self.assertEqual(result.generated_ids,tuple(sample["generated_ids"]))
            self.assertEqual(result.text,sample["text"])
            self.assertEqual(result.valid_utf8,sample["valid_utf8"])
            self.assertEqual(result.stopped_by_eos,sample["stopped_by_eos"])


if __name__=="__main__":
    unittest.main()
