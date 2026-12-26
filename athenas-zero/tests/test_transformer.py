import hashlib
import json
import math
from pathlib import Path
import unittest

from athenas_zero import (BOS, EOS, CausalTransformer, ContextDataset, ContextGroup, Tokenizer,
                          causal_attention, causal_attention_backward, train_transformer, load_corpus)
from athenas_zero.transformer import _layer_norm, _norm_backward


class AttentionTests(unittest.TestCase):
    def setUp(self):
        self.q=[[.3,-.2],[.6,.9],[-.4,.5]]
        self.k=[[.1,.2],[.3,-.4],[.2,.7]]
        self.v=[[.5,-.2,1.],[-.3,.4,.1],[.9,-.5,.7]]
        self.dy=[[.4,-.7,.2],[1.2,.2,-.4],[-.2,.5,.8]]

    def test_hand_calculation(self):
        q=[[1.,0.],[0.,1.]]
        r=causal_attention(q,q,[[1.,2.],[3.,4.]])
        p=1/(1+math.exp(1/math.sqrt(2)))
        self.assertEqual(r.weights[0],(1.,0.))
        self.assertAlmostEqual(r.weights[1][0],p)
        self.assertAlmostEqual(r.values[1][0],p+(1-p)*3)

    def test_mask_row_sum_and_suffix_invariance(self):
        a=causal_attention(self.q,self.k,self.v)
        for i,row in enumerate(a.weights):
            self.assertAlmostEqual(sum(row),1.,places=14)
            self.assertEqual(row[i+1:],(0.,)*(2-i))
        b=causal_attention(self.q[:2],self.k[:2],self.v[:2])
        self.assertEqual(a.values[:2],b.values)

    def test_uniform_ablation(self):
        r=causal_attention(self.q,self.k,self.v,uniform=True)
        self.assertEqual(r.weights,((1.,0.,0.),(.5,.5,0.),(1/3,1/3,1/3)))
        self.assertAlmostEqual(r.values[2][0],sum(row[0] for row in self.v)/3)

    def test_large_logits_stable(self):
        r=causal_attention([[1000.],[1000.]],[[1000.],[-1000.]],[[5.],[6.]])
        self.assertEqual(r.weights[1],(1.,0.))
        self.assertEqual(r.values[1],(5.,))

    def test_gradient_all_qkv_coordinates(self):
        for uniform in (False,True):
            analytic=causal_attention_backward(self.q,self.k,self.v,self.dy,uniform=uniform)
            values=(self.q,self.k,self.v); grads=(analytic.query,analytic.key,analytic.value)
            def objective(mats):
                out=causal_attention(*mats,uniform=uniform).values
                return sum(x*y for row,up in zip(out,self.dy) for x,y in zip(row,up))
            for block,mat in enumerate(values):
                for i,row in enumerate(mat):
                    for j,_ in enumerate(row):
                        with self.subTest(uniform=uniform,block=block,i=i,j=j):
                            plus=[[r.copy() for r in m] for m in values]
                            minus=[[r.copy() for r in m] for m in values]
                            plus[block][i][j]+=1e-5;minus[block][i][j]-=1e-5
                            fd=(objective(plus)-objective(minus))/2e-5
                            self.assertAlmostEqual(grads[block][i][j],fd,delta=2e-9)

    def test_gradient_no_future_influence(self):
        g=causal_attention_backward(self.q,self.k,self.v,[self.dy[0],[0.]*3,[0.]*3])
        self.assertEqual(g.query,((0.,0.),)*3)
        self.assertEqual(g.key,((0.,0.),)*3)
        self.assertEqual(g.value[1:],((0.,0.,0.),)*2)

    def test_shape_and_nonfinite_rejected(self):
        for q,k,v in (([],[],[]),([[1],[2,3]],[[1],[2]],[[1],[2]]),
                      ([[1]],[[1,2]],[[1]]),([[1]],[[1]],[[1],[2]]),
                      ([[float("nan")]],[[1]],[[1]])):
            with self.subTest(q=q),self.assertRaises((ValueError,TypeError)):
                causal_attention(q,k,v)
        with self.assertRaises(ValueError):
            causal_attention_backward(self.q,self.k,self.v,[[1.]])
        with self.assertRaises(TypeError):
            causal_attention(self.q,self.k,self.v,uniform=1)


class NormTests(unittest.TestCase):
    def test_constant_input_finite(self):
        out,cache=_layer_norm([3.,3.,3.],[1.]*3,[0.]*3)
        self.assertEqual(out,[0.]*3)
        dx,dg,db=_norm_backward(cache,[1.,2.,3.],[1.]*3)
        self.assertTrue(all(math.isfinite(x) for x in dx+dg+db))
        self.assertAlmostEqual(sum(dx),0.)

    def test_layer_norm_finite_differences(self):
        x=[.3,-.7,.8,.1];g=[.9,1.2,.6,1.4];b=[.2,-.1,.4,-.2];up=[.5,.3,-.9,.7]
        out,cache=_layer_norm(x,g,b)
        analytic=_norm_backward(cache,up,g)
        def fn(args):
            return sum(a*c for a,c in zip(_layer_norm(*args)[0],up))
        for k,arr in enumerate((x,g,b)):
            for i,_ in enumerate(arr):
                plus=[a.copy() for a in (x,g,b)];minus=[a.copy() for a in (x,g,b)]
                plus[k][i]+=1e-5;minus[k][i]-=1e-5
                self.assertAlmostEqual(analytic[k][i],(fn(plus)-fn(minus))/2e-5,delta=2e-8)


class TransformerTests(unittest.TestCase):
    def setUp(self):
        self.tok=Tokenizer()
        self.m=CausalTransformer(self.tok,window=3,width=3,ff_width=4,seed=13)
        self.data=ContextDataset.from_texts(self.tok,["aaa","ab",""],3)

    def test_shape_count(self):
        m=CausalTransformer(Tokenizer(),window=4,width=12,ff_width=24)
        self.assertEqual(m.parameter_count,258*12+4*12+6*12+4*12*12+24*12+24+12*24+12+257*12+257)

    def test_initialization_determinism_and_ablation(self):
        ctrl=CausalTransformer(self.tok,window=3,width=3,ff_width=4,seed=13,uniform=True)
        self.assertEqual(ctrl.parameters,self.m.parameters)
        self.assertNotEqual(self.m.parameters,CausalTransformer(self.tok,window=3,width=3,ff_width=4,seed=14).parameters)

    def test_mask_end_to_end_no_suffix_influence(self):
        a=self.m.prefix_log_probabilities((BOS,97,98))
        b=self.m.prefix_log_probabilities((BOS,97,99))
        short=self.m.prefix_log_probabilities((BOS,97))
        self.assertEqual(a[:2],b[:2])
        self.assertEqual(a[:2],short)
        self.assertEqual(a[-1],self.m.log_probabilities((BOS,97,98)))

    def test_distribution_and_target_mask(self):
        for row in self.m.prefix_log_probabilities((BOS,BOS,97)):
            self.assertEqual(row[BOS],float("-inf"))
            self.assertTrue(math.isfinite(row[EOS]))
            self.assertAlmostEqual(sum(math.exp(x) for x in row),1.,places=13)

    def test_no_future_embedding_gradient_from_earlier_prefix(self):
        # Attention-specific check uses arbitrary suffix, and all model prefixes
        # coincide exactly. Earlier outputs must therefore not depend on suffix.
        a=(BOS,97,98);b=(BOS,97,99)
        self.assertEqual(self.m.attention_weights(a)[0],self.m.attention_weights(b)[0])
        self.assertEqual(self.m.prefix_log_probabilities(a)[0],self.m.prefix_log_probabilities(b)[0])

    def test_finite_differences_all_parameter_blocks(self):
        for uniform in (False,True):
            model=CausalTransformer(self.tok,window=3,width=3,ff_width=4,seed=13,uniform=uniform)
            p=list(model.parameters);_,grad=model.loss_and_gradient(self.data.groups)
            indices=set()
            for name,(offset,rows,cols) in model.parameter_blocks.items():
                if name=="embedding":
                    for token in (0,97,98,BOS,EOS):
                        indices.update(range(offset+token*cols,offset+(token+1)*cols))
                elif name in ("head","headb"):
                    if name=="head":
                        for token in (0,97,98,EOS):
                            k=model._class(token);indices.update(range(offset+k*cols,offset+(k+1)*cols))
                    else:
                        indices.update(offset+model._class(token) for token in (0,97,98,EOS))
                else:
                    indices.update(range(offset,offset+rows*cols))
            self.assertEqual(len(indices),125)
            for i in sorted(indices):
                with self.subTest(uniform=uniform,index=i):
                    plus=p.copy();minus=p.copy()
                    plus[i]+=1e-5;minus[i]-=1e-5
                    fd=(model._copy(plus).evaluate(self.data).cross_entropy_nats-
                        model._copy(minus).evaluate(self.data).cross_entropy_nats)/2e-5
                    self.assertAlmostEqual(grad[i],fd,delta=3e-7)

    def test_grouped_gradient_matches_expanded(self):
        groups=[ContextGroup(g.context,((t,1),)) for g in self.data.groups for t,n in g.targets for _ in range(n)]
        a,ga=self.m.loss_and_gradient(self.data.groups);b,gb=self.m.loss_and_gradient(groups)
        self.assertAlmostEqual(a,b,places=13)
        self.assertTrue(all(abs(x-y)<1e-12 for x,y in zip(ga,gb)))

    def test_uniform_qk_gradients_zero(self):
        m=CausalTransformer(self.tok,window=3,width=3,ff_width=4,uniform=True)
        _,g=m.loss_and_gradient(self.data.groups)
        for name in ("query","key"):
            o,r,c=m.parameter_blocks[name]
            self.assertEqual(g[o:o+r*c],(0.,)*(r*c))

    def test_metrics_and_empty_document(self):
        d=ContextDataset.from_texts(self.tok,[""],3)
        m=self.m.evaluate(d)
        self.assertEqual(m.predicted_tokens,1)
        self.assertIsNone(m.bits_per_byte)
        self.assertAlmostEqual(m.perplexity,math.exp(m.cross_entropy_nats))

    def test_checkpoint_and_shape_contract(self):
        r=CausalTransformer.from_json(self.m.to_json())
        self.assertEqual(r.parameters,self.m.parameters)
        self.assertEqual(r.log_probabilities((BOS,97,98)),self.m.log_probabilities((BOS,97,98)))
        for field,val in (("schema",True),("width",1),("uniform",1),("parameters",[float("nan")])):
            obj=json.loads(self.m.to_json());obj[field]=val
            with self.subTest(field=field),self.assertRaises((ValueError,TypeError)):
                CausalTransformer.from_json(json.dumps(obj))

    def test_invalid_inputs(self):
        for c in ((BOS,), (BOS,97,BOS), (BOS,EOS,97), (BOS,97,258), (True,97,98)):
            with self.subTest(c=c),self.assertRaises(ValueError):
                self.m.log_probabilities(c)
        for targets in ((),((BOS,1),),((97,0),),((97,1),(97,2))):
            with self.subTest(targets=targets),self.assertRaises(ValueError):
                self.m.loss_and_gradient([ContextGroup((BOS,BOS,BOS),targets)])
        with self.assertRaises(ValueError):self.m.loss_and_gradient([])
        with self.assertRaises(ValueError):
            self.m.evaluate(ContextDataset.from_texts(self.tok,["a"],2))

    def test_generation_termination_invalid_utf8_and_seed(self):
        def forced(token):
            p=[0.]*self.m.parameter_count
            o,_,_=self.m.parameter_blocks["headb"];p[o+self.m._class(token)]=100.
            return self.m._copy(p)
        self.assertTrue(forced(EOS).complete("").stopped_by_eos)
        bad=forced(255).complete("",max_tokens=1)
        self.assertFalse(bad.valid_utf8)
        self.assertEqual(bad.generated_ids,(255,))
        self.assertFalse(bad.stopped_by_eos)
        a=self.m.complete("",max_tokens=4,temperature=.75,seed=9)
        self.assertEqual(a,self.m.complete("",max_tokens=4,temperature=.75,seed=9))

    def test_training_selection_reproducible_without_mutation(self):
        train=ContextDataset.from_texts(self.tok,["aaaa","aaaa","aaa"],3)
        valid=ContextDataset.from_texts(self.tok,["aa"],3)
        initial=self.m.parameters
        r=train_transformer(self.m,train,valid,epochs=4,batch_groups=2,learning_rate=.05,seed=3)
        self.assertEqual(self.m.parameters,initial)
        best=min(r.history,key=lambda e:e.validation_ce)
        self.assertEqual(r.selected_epoch,best.epoch)
        self.assertLess(best.validation_ce,r.history[0].validation_ce)
        r2=train_transformer(self.m,train,valid,epochs=4,batch_groups=2,learning_rate=.05,seed=3)
        self.assertEqual(r.model.parameters,r2.model.parameters)


class ReleasedTransformerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=Path(__file__).resolve().parents[1]
        cls.data=cls.root/"data"/"synthetic_pt_v1"
        cls.folder=cls.root/"models"/"synthetic_pt_v1"
        cls.report=json.loads((cls.folder/"transformer_evaluation_v1.json").read_text(encoding="utf-8"))
        cls.models={}
        for name,item in cls.report["models"].items():
            cls.models[name]=CausalTransformer.from_json((cls.folder/item["checkpoint"]).read_text(encoding="utf-8"))
        corpus=load_corpus(cls.data)
        cls.splits={name:ContextDataset.from_texts(cls.models["attention"].tokenizer,
                    (d.text for d in getattr(corpus,name)),4) for name in ("validation","test")}

    def test_release_hashes_shapes_and_old_checkpoint(self):
        self.assertEqual(hashlib.sha256((self.data/"manifest.json").read_bytes()).hexdigest(),self.report["corpus_manifest_sha256"])
        self.assertEqual(hashlib.sha256((self.data/"tokenizer_bpe64.json").read_bytes()).hexdigest(),self.report["tokenizer_sha256"])
        self.assertEqual(hashlib.sha256((self.folder/"causal_mlp_v1.json").read_bytes()).hexdigest(),self.report["mlp_checkpoint_sha256"])
        for name,item in self.report["models"].items():
            self.assertEqual(hashlib.sha256((self.folder/item["checkpoint"]).read_bytes()).hexdigest(),item["sha256"])
            self.assertEqual(self.models[name].parameter_count,item["parameter_count"])
            self.assertEqual(self.models[name].uniform,name=="uniform")

    def test_release_metrics_and_epoch_selection(self):
        for name,model in self.models.items():
            for split,dataset in self.splits.items():
                metrics=model.evaluate(dataset);expected=self.report["metrics"][name][split]
                self.assertEqual(metrics.predicted_tokens,expected["predicted_tokens"])
                self.assertAlmostEqual(metrics.cross_entropy_nats,expected["cross_entropy_nats"],delta=1e-10)
                self.assertAlmostEqual(metrics.perplexity,expected["perplexity"],delta=1e-10)
                self.assertAlmostEqual(metrics.bits_per_byte,expected["bits_per_byte"],delta=1e-10)
            item=self.report["models"][name]
            self.assertEqual(min(item["history"],key=lambda e:e["validation_ce"])["epoch"],item["selected_epoch"])

    def test_release_causality_on_40_validation_contexts_each(self):
        groups=self.splits["validation"].groups
        self.assertGreaterEqual(len(groups),40)
        for model in self.models.values():
            for j in range(40):
                c=groups[j*(len(groups)-1)//39].context
                full=model.prefix_log_probabilities(c)
                for n in (1,2,3):
                    self.assertEqual(full[:n],model.prefix_log_probabilities(c[:n]))

    def test_release_samples_and_diagnostics(self):
        for name,model in self.models.items():
            item=self.report["models"][name]
            for sample in item["samples"]:
                got=model.complete(sample["prompt"],temperature=sample["temperature"],seed=sample["seed"],max_tokens=80)
                self.assertEqual(got.generated_ids,tuple(sample["generated_ids"]))
                self.assertEqual(got.text,sample["text"])
                self.assertEqual(got.valid_utf8,sample["valid_utf8"])
                self.assertEqual(got.stopped_by_eos,sample["stopped_by_eos"])
            diag=item["attention_diagnostics"]
            dataset=self.splits["validation"]
            rows=[(model.attention_weights(g.context)[-1],g.count) for g in dataset.groups]
            total=dataset.predicted_tokens
            self.assertEqual(diag["predicted_tokens"],total)
            self.assertAlmostEqual(diag["last_row_mean_max_weight"],sum(max(a)*n for a,n in rows)/total)
            self.assertAlmostEqual(diag["last_row_mean_entropy_nats"],sum(n*sum(-p*math.log(p) for p in a if p>0) for a,n in rows)/total)


if __name__=="__main__":
    unittest.main()
