"""E-013: grouped paraphrase holdout, train-only features, multi-label MLP.

Selection uses validation only. Test results are reported, never used to
choose epochs, seed or threshold. No downloaded data or weight initialization.
"""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

from athenas_zero import (Entity, PortugueseLexicon, Relation, SemanticLabel, SemanticMLP,
    SemanticSample, feature_keys, propose, train_semantic)
from athenas_zero.portuguese import _words
from athenas_zero.protocol import parse_json

ROOT=Path(__file__).resolve().parents[1]
CORPUS=ROOT/"data"/"semantic_pt_v1"/"corpus.json"
CHECKPOINT=ROOT/"models"/"semantic_pt_v1"/"relation_mlp_v1.json"
REPORT=ROOT/"experiments"/"results"/"semantic_v1.json"
LEXICON=ROOT/"examples"/"semantic"/"lexicon.json"
SEEDS=(17,29,43)
EPOCHS=60
HIDDEN=12
RATE=.10
THRESHOLDS=tuple(i/20 for i in range(1,20))


def load_data():
    obj=parse_json(CORPUS.read_text(encoding="utf-8"))
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Corpus schema")
    labels=tuple(SemanticLabel(r["predicate"],r["arity"]) for r in obj["labels"])
    groups={};seen=set();ids=set();splits={k:[] for k in ("train","validation","test")}
    for r in obj["rows"]:
        if r["split"] not in splits or r["id"] in ids:raise ValueError("Duplicate ID or split")
        ids.add(r["id"])
        group=r["group"]
        if groups.setdefault(group,r["split"])!=r["split"]:raise ValueError("Group crosses splits")
        normalized=(" ".join(_words(r["phrase"])),r["arity"])
        if normalized in seen:raise ValueError("Duplicated normalized phrase: "+str(normalized))
        seen.add(normalized)
        example=SemanticSample(r["phrase"],r["arity"],tuple(r["labels"]))
        if not set(example.labels)<={x.predicate for x in labels if x.arity==example.arity}:
            raise ValueError("Wrong target arity")
        splits[r["split"]].append((r,example))
    return labels,splits


def score_metrics(data,predict):
    c=Counter({k:0 for k in ("cases","exact","supported_cases","supported_exact","ambiguous_cases",
                                     "ambiguous_exact","ood_cases","ood_false_accept","tp","fp","fn","abstained")})
    rows=[]
    for row,x in data:
        expected=set(x.labels);observed=set(predict(x))
        c["cases"]+=1;c["exact"]+=expected==observed;c["abstained"]+=not observed
        c["supported_cases"]+=bool(expected);c["supported_exact"]+=bool(expected) and expected==observed
        c["ambiguous_cases"]+=len(expected)>1;c["ambiguous_exact"]+=len(expected)>1 and expected==observed
        c["ood_cases"]+=not expected;c["ood_false_accept"]+=not expected and bool(observed)
        c["tp"]+=len(expected&observed);c["fp"]+=len(observed-expected);c["fn"]+=len(expected-observed)
        rows.append({"id":row["id"],"expected":sorted(expected),"predicted":sorted(observed),"exact":expected==observed})
    result=dict(c)
    result["micro_precision"]=c["tp"]/(c["tp"]+c["fp"]) if c["tp"]+c["fp"] else 0.
    result["micro_recall"]=c["tp"]/(c["tp"]+c["fn"]) if c["tp"]+c["fn"] else 0.
    return result,rows


def select_threshold(data,scorer):
    cache={r["id"]:scorer(x) for r,x in data}
    pairs=[]
    for threshold in THRESHOLDS:
        # cache score arrays, preserving order and arity; no test involved.
        by_sample={id(x):cache[r["id"]] for r,x in data}
        def predict(x):
            scores,eligible=by_sample[id(x)]
            return {p for p,v in scores if eligible and v>=threshold}
        metrics,_=score_metrics(data,predict)
        pairs.append((threshold,metrics))
    return max(pairs,key=lambda pair:(pair[1]["exact"],-pair[1]["ood_false_accept"],-pair[1]["fp"],pair[0])),pairs


def nearest_scorer(train,labels):
    prepared=[(x.arity,feature_keys(x.phrase,x.arity)-{f"arity:{x.arity}"},x.labels) for _,x in train]
    def score(x):
        keys=feature_keys(x.phrase,x.arity)-{f"arity:{x.arity}"}
        scores={lab.predicate:0. for lab in labels if lab.arity==x.arity}
        for arity,features,targets in prepared:
            if arity!=x.arity:continue
            sim=len(keys&features)/len(keys|features)
            for target in targets:scores[target]=max(scores[target],sim)
        return tuple(scores.items()),bool(keys)
    return score


def predict_score(score,threshold):
    def predict(x):
        scores,eligible=score(x)
        return {p for p,v in scores if eligible and v>=threshold}
    return predict


def exact_predict(lexicon):
    def predict(x):
        phrase=" ".join(_words(x.phrase))
        return {r.predicate for r in lexicon.relations if r.arity==x.arity and phrase in r.aliases}
    return predict


def ground_test(model,test):
    # New literal IDs/aliases/types, same four predicate concepts; not transfer
    # to new predicates. One domain has unique entity mentions, one homonyms.
    counts=Counter({k:0 for k in ("cases","exact","invalid_candidates","unknown_alias_abstentions")})
    rows=[]
    for domain,ambiguous in (("oficina",False),("arquivo",True)):
        entities=(Entity(domain+"_a",("actor",),("grupo alfa",)),
                  Entity(domain+"_b",("actor",),("grupo alfa" if ambiguous else "grupo beta",)),
                  Entity(domain+"_x",("resource",),("recurso azul",)),
                  Entity(domain+"_y",("resource",),("recurso azul" if ambiguous else "recurso verde",)))
        lex=PortugueseLexicon(entities,tuple(Relation(lab.predicate,lab.arity,(lab.predicate,),
            "actor","resource" if lab.arity==2 else None) for lab in model.labels))
        subjects=(domain+"_a",domain+"_b") if ambiguous else (domain+"_a",)
        objects=(domain+"_x",domain+"_y") if ambiguous else (domain+"_x",)
        for i,(r,x) in enumerate(test):
            negative=bool(i%2)
            def expected_for(labels):
                return {(p,(s,o) if x.arity==2 else (s,),negative)
                        for p in labels for s in subjects for o in (objects if x.arity==2 else (None,))}
            expected=expected_for(x.labels)
            result=propose(model,lex,"grupo alfa",x.phrase,"recurso azul" if x.arity==2 else None,negative=negative)
            actual={(q["predicate"],tuple(q["terms"]),q["negative"]) for q in result["candidates"]}
            allowed=expected_for(lab.predicate for lab in model.labels if lab.arity==x.arity)
            counts["cases"]+=1;counts["exact"]+=actual==expected;counts["invalid_candidates"]+=len(actual-allowed)
            rows.append({"domain":domain,"id":r["id"],"negative":negative,"expected_count":len(expected),
                        "actual_count":len(actual),"exact":actual==expected})
        x=test[0][1]
        invalid=propose(model,lex,"entidade ausente",x.phrase,"recurso azul" if x.arity==2 else None)
        counts["unknown_alias_abstentions"]+=invalid["status"]=="abstained" and not invalid["candidates"]
    return {"counts":dict(counts),"rows":rows}


def cli_acceptance():
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(*opts):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,opts)],
            cwd=ROOT,env=env,capture_output=True,text=True,encoding="utf-8",timeout=15)
    def call(*opts):
        return run("propose","--lexicon",LEXICON,"--checkpoint",CHECKPOINT,*opts)
    rows=[]
    def check(name,r,condition,expected):
        rows.append({"case":name,"exit_code":r.returncode,"expected":expected,
                     "passed":r.returncode==expected and bool(condition)})
    r=call("--subject","Ana Lúcia","--phrase","tem acesso a","--object","Sala Azul");j=json.loads(r.stdout)
    check("suggestion_only_envelope",r,j["scope"]=="unverified_neural_suggestions_only" and "execution" not in j
          and "verified_answer" not in j and "id" not in j
          and j["candidates"]==[{"predicate":"access","terms":["ana","room_a"],"negative":False}],0)
    r=call("--subject","inexistente","--phrase","tem acesso a","--object","Sala Azul");j=json.loads(r.stdout)
    check("unknown_alias",r,j["reason"]=="unknown_entity_alias" and not j["candidates"],4)
    r=call("--subject","Sala Azul","--phrase","tem acesso a","--object","Ana Lúcia");j=json.loads(r.stdout)
    check("type_mismatch",r,not j["candidates"],4)
    r=call("--subject","Ana Lúcia","--phrase","xqz");j=json.loads(r.stdout)
    check("no_lexical_features",r,j["reason"]=="no_known_lexical_feature",4)
    r=call("--subject","Ana Lúcia","--phrase","não tem acesso a","--object","Sala Azul")
    check("polarity_reserved_in_phrase",r,not r.stdout and bool(r.stderr),2)
    r=call("--subject","Ana Lúcia","--phrase","tem acesso a","--object","Sala Azul","--negative");j=json.loads(r.stdout)
    check("explicit_negative",r,j["negative"] is True
          and j["candidates"]==[{"predicate":"access","terms":["ana","room_a"],"negative":True}],0)
    r=run("propose","--lexicon",LEXICON,"--checkpoint",ROOT/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json",
          "--subject","Ana Lúcia","--phrase","está pronta")
    check("reject_language_checkpoint",r,not r.stdout and bool(r.stderr),2)
    r=run("demo","--checkpoint",CHECKPOINT,"--format","json")
    check("semantic_checkpoint_cannot_rank_proof",r,not r.stdout and bool(r.stderr),2)
    return rows


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--write-report",action="store_true");args=parser.parse_args()
    labels,splits=load_data();train=splits["train"];validation=splits["validation"];test=splits["test"]
    lex=PortugueseLexicon.from_object(parse_json(LEXICON.read_text(encoding="utf-8")))
    exact=exact_predict(lex);nearest=nearest_scorer(train,labels)
    (nt,nval),ncurve=select_threshold(validation,nearest)
    baselines={"exact_alias":{"validation":score_metrics(validation,exact)[0],"test":score_metrics(test,exact)[0],
                              "test_rows":score_metrics(test,exact)[1]},
               "nearest_jaccard":{"threshold":nt,"validation":nval,"validation_thresholds":ncurve,
                "test":score_metrics(test,predict_score(nearest,nt))[0],"test_rows":score_metrics(test,predict_score(nearest,nt))[1]}}
    trained=[];models=[]
    # All model/threshold selection performed on validation before neural test evaluation.
    for seed in SEEDS:
        model,best_epoch,history=train_semantic((x for _,x in train),(x for _,x in validation),labels,
                    seed=seed,epochs=EPOCHS,hidden=HIDDEN,rate=RATE)
        score=lambda x:model.scores(x.phrase,x.arity)
        (threshold,val),curve=select_threshold(validation,score)
        model=replace(model,threshold=threshold)
        models.append(model);trained.append({"seed":seed,"best_epoch":best_epoch,"threshold":threshold,
            "validation":val,"validation_thresholds":curve,"history":history})
        print("seed",seed,"epoch",best_epoch,"threshold",threshold,"validation",val,flush=True)
    best=max(range(len(models)),key=lambda i:(trained[i]["validation"]["exact"],
                -trained[i]["validation"]["ood_false_accept"],-trained[i]["validation"]["fp"],
                -trained[i]["history"][trained[i]["best_epoch"]]["validation_bce"],-SEEDS[i]))
    chosen=models[best]
    for model,row in zip(models,trained):
        row["test"],row["test_rows"]=score_metrics(test,lambda x:model.predict(x.phrase,x.arity))
        print("test",row["seed"],row["test"],flush=True)
    grounding=ground_test(chosen,test)
    payload=json.dumps(chosen.to_object(),ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    digest=hashlib.sha256(payload.encode("utf-8")).hexdigest()
    if args.write_report:CHECKPOINT.write_text(payload,encoding="utf-8")
    else:
        if not CHECKPOINT.exists() or hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()!=digest:
            raise ValueError("Checkpoint reproduction mismatch; use --write-report to regenerate")
    cli=cli_acceptance()
    report={"schema":1,"experiment":"E-013","version":"0.1.3",
        "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
        "corpus_sha256":hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
        "checkpoint_sha256":digest,"config":{"seeds":list(SEEDS),"epochs":EPOCHS,"hidden":HIDDEN,"sgd_rate":RATE,
            "threshold_grid":list(THRESHOLDS),"selection":"validation BCE for epoch, validation exact/false accepts/FP for threshold and seed"},
        "splits":{name:{"rows":len(rows),"groups":len({r["group"] for r,_ in rows})} for name,rows in splits.items()},
        "feature_count":len(chosen.features),"parameter_count":chosen.parameter_count,
        "baselines":baselines,"models":trained,"selected_seed":SEEDS[best],"selected_test":trained[best]["test"],
        "grounding":grounding,"cli_cases":cli}
    print("baselines",[(k,v["test"]) for k,v in baselines.items()],flush=True)
    print("selected",SEEDS[best],"grounding",grounding["counts"],"CLI",sum(x["passed"] for x in cli),"/",len(cli),flush=True)
    if args.write_report:REPORT.write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return 0 if grounding["counts"]["invalid_candidates"]==0 and grounding["counts"]["unknown_alias_abstentions"]==2 and all(x["passed"] for x in cli) else 1


if __name__=="__main__":raise SystemExit(main())
