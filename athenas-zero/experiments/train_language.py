"""Reproduce E-007: train the first neural LM and compare fixed baselines."""
import argparse
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import platform
from time import perf_counter

from athenas_zero import (ContextDataset, NGramModel, NeuralLanguageModel,
                          Tokenizer, load_corpus, train_language_model)

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"data"/"synthetic_pt_v1"
OUT=ROOT/"models"/"synthetic_pt_v1"
SEED=20261225
WINDOW=4
EMBEDDING=8
HIDDEN=16
EPOCHS=22
BATCH=32
LR=0.01


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    if tokenizer != Tokenizer.fit_bpe(train,max_merges=64):
        raise ValueError("Vocabulary does not match train-only fit")
    td=ContextDataset.from_texts(tokenizer,train,WINDOW)
    vd=ContextDataset.from_texts(tokenizer,valid,WINDOW)
    init=NeuralLanguageModel(tokenizer,window=WINDOW,embedding=EMBEDDING,hidden=HIDDEN,seed=SEED)
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}",flush=True)
    print(f"parameters={init.parameter_count} train_tokens={td.predicted_tokens} train_contexts={len(td.groups)}",flush=True)
    def progress(entry):
        print(f"epoch={entry.epoch:02} train_CE={entry.training_ce:.6f} val_CE={entry.validation_ce:.6f}",flush=True)
    result=train_language_model(init,td,vd,epochs=EPOCHS,batch_groups=BATCH,
                                learning_rate=LR,seed=SEED,on_epoch=progress)
    model=result.model
    print(f"selected_epoch={result.selected_epoch}",flush=True)
    # Only now evaluate the test partition, without using it for selection.
    testd=ContextDataset.from_texts(tokenizer,test,WINDOW)
    metrics={}
    def record(name, validation, test):
        metrics[name]={"validation":asdict(validation),"test":asdict(test)}
        for split,m in metrics[name].items():
            print(f"{name:8} {split:10} tokens={m['predicted_tokens']} CE={m['cross_entropy_nats']:.6f} "
                  f"PPL={m['perplexity']:.6f} bpb={m['bits_per_byte']:.6f}",flush=True)
    for order in (1,2):
        baseline=NGramModel.fit(tokenizer,train,order=order,alpha=.1)
        record(f"ngram{order}",baseline.evaluate(valid),baseline.evaluate(test))
    record("neural",model.evaluate(vd),model.evaluate(testd))
    samples=[]
    for prompt,temp,seed in (("",0.,0),("A equipe ",0.,0),("O grupo ",.75,42),("Um dragão ",.75,43)):
        completion=model.complete(prompt,temperature=temp,seed=seed,max_tokens=80)
        item={"prompt":prompt,"temperature":temp,"seed":seed,**asdict(completion)}
        samples.append(item)
        print(f"sample {prompt!r}, temperature={temp}: {completion.text!r} "
              f"eos={completion.stopped_by_eos} valid_utf8={completion.valid_utf8}",flush=True)
    payload=model.to_json()
    restored=NeuralLanguageModel.from_json(payload)
    if (restored.parameters!=model.parameters or restored.evaluate(testd)!=model.evaluate(testd)
            or restored.tokenizer!=tokenizer):
        raise AssertionError("Checkpoint round-trip failed")
    report={"schema":1,"experiment":"E-007","seed":SEED,"config":{
        "window":WINDOW,"embedding":EMBEDDING,"hidden":HIDDEN,"epochs":EPOCHS,
        "batch_groups":BATCH,"learning_rate":LR,"optimizer":"Adam","beta1":.9,"beta2":.999,"epsilon":1e-8},
        "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
        "corpus_manifest_sha256":sha(DATA/"manifest.json"),"tokenizer_sha256":sha(vocab),
        "checkpoint_sha256":hashlib.sha256(payload.encode("utf-8")).hexdigest(),
        "parameter_count":model.parameter_count,"train_tokens":td.predicted_tokens,
        "train_contexts":len(td.groups),"selected_epoch":result.selected_epoch,
        "history":[asdict(x) for x in result.history],"metrics":metrics,"samples":samples}
    if args.write_artifacts:
        OUT.mkdir(parents=True,exist_ok=True)
        (OUT/"causal_mlp_v1.json").write_bytes(payload.encode("utf-8"))
        (OUT/"evaluation_v1.json").write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    print(f"checkpoint round-trip: PASS | elapsed={perf_counter()-start:.2f}s",flush=True)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
