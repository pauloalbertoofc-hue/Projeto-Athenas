"""E-008: learned causal self-attention versus a retrained uniform ablation."""
import argparse
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import platform
from time import perf_counter

from athenas_zero import (CausalTransformer, ContextDataset, NeuralLanguageModel, NGramModel,
                          Tokenizer, load_corpus, train_transformer)

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"synthetic_pt_v1"
MODELS=ROOT/"models"/"synthetic_pt_v1"
SEED=20261225
WINDOW=4
WIDTH=12
FF=24
EPOCHS=22
BATCH=32
LR=.01


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def attention_diagnostics(model,data):
    total=0;entropy=0.;max_mass=0.;concentrated=0;position_mass=[0.]*data.window
    for group in data.groups:
        a=model.attention_weights(group.context)[-1]
        n=group.count
        total+=n
        entropy+=n*sum(-p*math.log(p) for p in a if p>0)
        max_mass+=n*max(a)
        concentrated+=n*int(max(a)>.9)
        position_mass=[x+n*p for x,p in zip(position_mass,a)]
    return {"split":"validation","predicted_tokens":total,"last_row_mean_entropy_nats":entropy/total,
            "last_row_mean_max_weight":max_mass/total,"fraction_max_above_0_9":concentrated/total,
            "mean_position_mass":[x/total for x in position_mass]}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--write-artifacts",action="store_true")
    args=parser.parse_args()
    start=perf_counter()
    corpus=load_corpus(DATA)
    train,valid,test=(tuple(d.text for d in split) for split in
                      (corpus.train,corpus.validation,corpus.test))
    vocab=DATA/"tokenizer_bpe64.json"
    tokenizer=Tokenizer.from_json(vocab.read_text(encoding="utf-8"))
    if tokenizer!=Tokenizer.fit_bpe(train,max_merges=64):
        raise ValueError("Tokenizer mismatch")
    td=ContextDataset.from_texts(tokenizer,train,WINDOW)
    vd=ContextDataset.from_texts(tokenizer,valid,WINDOW)
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}",flush=True)
    report={"schema":1,"experiment":"E-008","seed":SEED,"config":{
        "window":WINDOW,"width":WIDTH,"ff_width":FF,"epochs":EPOCHS,"batch_groups":BATCH,
        "learning_rate":LR,"optimizer":"Adam","beta1":.9,"beta2":.999,"epsilon":1e-8,
        "layer_norm_epsilon":1e-5,"heads":1,"blocks":1},
        "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
        "corpus_manifest_sha256":sha(DATA/"manifest.json"),"tokenizer_sha256":sha(vocab),
        "train_tokens":td.predicted_tokens,"train_contexts":len(td.groups),"models":{}}
    trained={}
    for name,uniform in (("attention",False),("uniform",True)):
        init=CausalTransformer(tokenizer,window=WINDOW,width=WIDTH,ff_width=FF,seed=SEED,uniform=uniform)
        print(f"{name}: parameters={init.parameter_count}",flush=True)
        def progress(entry):
            print(f"{name} epoch={entry.epoch:02} train_CE={entry.training_ce:.6f} val_CE={entry.validation_ce:.6f}",flush=True)
        trained[name]=train_transformer(init,td,vd,epochs=EPOCHS,batch_groups=BATCH,learning_rate=LR,
                                        seed=SEED,on_epoch=progress)
        print(f"{name} selected_epoch={trained[name].selected_epoch}",flush=True)
    # All new checkpoints selected on validation; only now compute test metrics.
    testd=ContextDataset.from_texts(tokenizer,test,WINDOW)
    baseline=NeuralLanguageModel.from_json((MODELS/"causal_mlp_v1.json").read_text(encoding="utf-8"))
    if baseline.tokenizer!=tokenizer or baseline.window!=WINDOW:
        raise ValueError("MLP baseline mismatch")
    metrics={}
    def record(name,val,te):
        metrics[name]={"validation":asdict(val),"test":asdict(te)}
        for split,m in metrics[name].items():
            print(f"{name:10} {split:10} CE={m['cross_entropy_nats']:.6f} PPL={m['perplexity']:.6f} bpb={m['bits_per_byte']:.6f}",flush=True)
    for order in (1,2):
        model=NGramModel.fit(tokenizer,train,order=order,alpha=.1)
        record(f"ngram{order}",model.evaluate(valid),model.evaluate(test))
    record("mlp",baseline.evaluate(vd),baseline.evaluate(testd))
    report["mlp_checkpoint_sha256"]=sha(MODELS/"causal_mlp_v1.json")
    report["mlp_parameters"]=baseline.parameter_count
    artifacts={}
    for name,result in trained.items():
        model=result.model
        record(name,model.evaluate(vd),model.evaluate(testd))
        payload=model.to_json().encode("utf-8")
        restored=CausalTransformer.from_json(payload.decode("utf-8"))
        if restored.parameters!=model.parameters or restored.evaluate(testd)!=model.evaluate(testd):
            raise AssertionError("Checkpoint round-trip failed")
        samples=[]
        for prompt,temp,seed in (("",0.,0),("A equipe ",0.,0),("O grupo ",.75,42),("Um dragão ",.75,43)):
            completion=model.complete(prompt,temperature=temp,seed=seed,max_tokens=80)
            samples.append({"prompt":prompt,"temperature":temp,"seed":seed,**asdict(completion)})
            print(f"{name} sample {prompt!r}, T={temp}: {completion.text!r} eos={completion.stopped_by_eos} utf8={completion.valid_utf8}",flush=True)
        filename=f"transformer_{name}_v1.json"
        artifacts[filename]=payload
        diag=attention_diagnostics(model,vd)
        print(f"{name} validation attention diagnostic: {diag}",flush=True)
        report["models"][name]={"attention_diagnostics":diag,"checkpoint":filename,"sha256":hashlib.sha256(payload).hexdigest(),
            "parameter_count":model.parameter_count,"selected_epoch":result.selected_epoch,
            "history":[asdict(x) for x in result.history],"samples":samples,
            "attention_weights_example":model.attention_weights(tuple(tokenizer.encode("A equipe ",boundaries=True)[:-1])[-WINDOW:])
                if len(tokenizer.encode("A equipe ",boundaries=True)[:-1])>=WINDOW else None}
    report["metrics"]=metrics
    if args.write_artifacts:
        for filename,payload in artifacts.items():
            (MODELS/filename).write_bytes(payload)
        (MODELS/"transformer_evaluation_v1.json").write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    print(f"checkpoint round-trips: PASS | elapsed={perf_counter()-start:.2f}s",flush=True)


if __name__=="__main__":
    main()
