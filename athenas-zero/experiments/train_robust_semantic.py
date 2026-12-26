"""E-014: controlled hard contrasts, feature ablation and selective risk.

E-013 test is intentionally excluded from the fresh suite and new fit.
Threshold/band/seed/feature-mode selection uses only the new validation.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys

from athenas_zero import (RejectBand, SelectiveSemanticModel, SemanticLabel, SemanticMLP,
    SemanticSample, feature_keys, train_semantic)
from athenas_zero.portuguese import _words
from athenas_zero.protocol import parse_json

ROOT=Path(__file__).resolve().parents[1]
OLD=ROOT/"data"/"semantic_pt_v1"/"corpus.json"
CORPUS=ROOT/"data"/"semantic_pt_v2"/"corpus.json"
FROZEN=ROOT/"models"/"semantic_pt_v1"/"relation_mlp_v1.json"
CHECKPOINT=ROOT/"models"/"semantic_pt_v2"/"selective_relation_v2.json"
REPORT=ROOT/"experiments"/"results"/"robust_semantic_v2.json"
LEXICON=ROOT/"examples"/"semantic"/"lexicon.json"
SEEDS=(17,29,43)
MODES=("unordered","ordered")
EPOCHS=60;HIDDEN=12;RATE=.10
GRID=(.05,.10,.20,.30,.40,.50,.60,.70,.80,.90,.95)
# Empirical validation constraints, not statistical guarantees.
MAX_OOD_RATE=.10
MAX_SELECTIVE_RISK=.10


def load_data():
    old=parse_json(OLD.read_text(encoding="utf-8"))
    obj=parse_json(CORPUS.read_text(encoding="utf-8"))
    if type(obj.get("schema")) is not int or obj["schema"]!=1:
        raise ValueError("Invalid corpus schema")
    labels=tuple(SemanticLabel(x["predicate"],x["arity"]) for x in old["labels"])
    key=lambda r:(" ".join(_words(r["phrase"])),r["arity"])
    seen={key(r) for r in old["rows"]};groups={};ids=set();pairs=defaultdict(list)
    rows={split:[] for split in ("train","validation","test")}
    for r in obj["rows"]:
        if (r["split"] not in rows or r["id"] in ids or key(r) in seen
                or groups.setdefault(r["group"],r["split"])!=r["split"]):
            raise ValueError("Duplicated row, invalid split or group leakage")
        ids.add(r["id"]);seen.add(key(r))
        x=SemanticSample(r["phrase"],r["arity"],tuple(r["labels"]))
        if not set(x.labels)<={a.predicate for a in labels if a.arity==x.arity}:
            raise ValueError("Invalid target")
        if r["pair"] is not None:pairs[r["pair"]].append(r)
        rows[r["split"]].append((r,x))
    for p,rs in pairs.items():
        if (len(rs)!=2 or rs[0]["split"]!=rs[1]["split"] or rs[0]["arity"]!=rs[1]["arity"]
                or rs[0]["group"]!=rs[1]["group"] or {bool(r["labels"]) for r in rs}!={True,False}):
            raise ValueError("Invalid contrast pair "+p)
    original_train=tuple(SemanticSample(x["phrase"],x["arity"],tuple(x["labels"])) for x in old["rows"] if x["split"]=="train")
    return labels,rows,original_train


def cache_scores(model,data):
    return tuple((row,x,*model.scores(x.phrase,x.arity)) for row,x in data)


def measure(cache,policy,*,details=False):
    c=Counter({k:0 for k in ("cases","exact","supported","supported_accepted","supported_exact",
        "ood","ood_false_accept","ambiguous","ambiguous_exact","accepted","accepted_wrong","abstentions",
        "tp","fp","fn","pairs","pairs_both_exact","same_bag_pairs","same_bag_pairs_both_exact")})
    pairs=defaultdict(list);rows=[]
    for row,x,scores,lexical in cache:
        expected=frozenset(x.labels);actual,reason=policy.decide(scores,lexical)
        good=expected==actual;accepted=bool(actual);supported=bool(expected)
        c["cases"]+=1;c["exact"]+=good;c["supported"]+=supported
        c["supported_accepted"]+=supported and accepted;c["supported_exact"]+=supported and good
        c["ood"]+=not supported;c["ood_false_accept"]+=not supported and accepted
        c["ambiguous"]+=len(expected)>1;c["ambiguous_exact"]+=len(expected)>1 and good
        c["accepted"]+=accepted;c["accepted_wrong"]+=accepted and not good;c["abstentions"]+=not accepted
        c["tp"]+=len(expected&actual);c["fp"]+=len(actual-expected);c["fn"]+=len(expected-actual)
        if row["pair"]:pairs[row["pair"]].append((good,x))
        if details:rows.append({"id":row["id"],"group":row["group"],"expected":sorted(expected),
                              "predicted":sorted(actual),"reason":reason,"scores":dict(scores),"exact":good})
    for p,items in pairs.items():
        exact=all(v for v,_ in items);c["pairs"]+=1;c["pairs_both_exact"]+=exact
        collision=(len(items)==2 and feature_keys(items[0][1].phrase,items[0][1].arity)==
                                  feature_keys(items[1][1].phrase,items[1][1].arity))
        c["same_bag_pairs"]+=collision;c["same_bag_pairs_both_exact"]+=collision and exact
    result=dict(c)
    result["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    result["coverage"]=c["accepted"]/c["cases"]
    result["supported_exact_coverage"]=c["supported_exact"]/c["supported"] if c["supported"] else 0.
    result["ood_rate"]=c["ood_false_accept"]/c["ood"] if c["ood"] else None
    return result,rows


def feasible(m):
    # Empty accepted sets obey the constraints vacuously, with undefined risk.
    return (m["ood_false_accept"]<=MAX_OOD_RATE*m["ood"]
            and m["accepted_wrong"]<=MAX_SELECTIVE_RISK*m["accepted"])


def utility(m):
    return (m["supported_exact"],m["supported_accepted"],-m["accepted_wrong"],-m["ood_false_accept"],m["exact"])


def select_policy(cache,*,band):
    policies=[RejectBand(l,h) for h in GRID for l in GRID if l<h or (not band and l==h)]
    if not band:policies=[p for p in policies if p.low==p.high]
    policies.append(RejectBand(0.,1.,True))
    candidates=[]
    for p in policies:
        m,_=measure(cache,p)
        candidates.append((p,m))
    allowed=[(p,m) for p,m in candidates if feasible(m)]
    best=max(allowed,key=lambda item:(utility(item[1]),not item[0].always_abstain,item[0].high,-item[0].low))
    curve=[{"policy":p.to_object(),"validation":m,"feasible":feasible(m)} for p,m in candidates]
    return best,curve


def evaluate_model(model,val):
    cache=cache_scores(model,val)
    (single,sm),sc=select_policy(cache,band=False)
    (band,bm),bc=select_policy(cache,band=True)
    options=[("single",single,sm),("band",band,bm)]
    choice=max(options,key=lambda x:(utility(x[2]),x[0]=="band"))
    return {"single":{"policy":single.to_object(),"validation":sm,"grid":sc},
            "band":{"policy":band.to_object(),"validation":bm,"grid":bc},
            "selected_policy":choice[0],"selected_validation":choice[2]},choice[1]


def test_policies(model,entry,test):
    cache=cache_scores(model,test)
    m,rows=measure(cache,RejectBand(model.threshold,model.threshold),details=True)
    entry["raw_test"]=m
    for kind in ("single","band"):
        policy=RejectBand.from_object(entry[kind]["policy"])
        entry[kind]["test"],entry[kind]["test_rows"]=measure(cache,policy,details=True)
    entry["raw_test_rows"]=rows
    entry["selected_test"]=entry[entry["selected_policy"]]["test"]


def cli_checks(selected):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    d=ROOT/"examples"/"semantic"
    def run(*args):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
            capture_output=True,text=True,encoding="utf-8",timeout=15)
    def proposal(phrase,*args,subject="Ana Lúcia",checkpoint=CHECKPOINT):
        return run("propose","--lexicon",LEXICON,"--checkpoint",checkpoint,"--subject",subject,"--phrase",phrase,*args)
    checks=[]
    def check(name,r,code,ok):
        checks.append({"case":name,"exit_code":r.returncode,"expected":code,"passed":r.returncode==code and bool(ok)})
    # Selected policy may abstain on any particular phrase: derive expected
    # permitted candidate set from direct model prediction, not external truth.
    phrase="tem acesso a";expected=selected.predict(phrase,2)
    r=proposal(phrase,"--object","Sala Azul");j=json.loads(r.stdout)
    expected_candidates=[{"predicate":p,"terms":["ana","room_a"],"negative":False} for p in sorted(expected)]
    check("selective_envelope",r,0 if expected else 4,j["scope"]=="unverified_neural_suggestions_only" and
          j["policy"]==selected.policy.to_object() and j["candidates"]==expected_candidates and "execution" not in j)
    r=proposal(phrase,"--object","Sala Azul","--negative");j=json.loads(r.stdout)
    check("explicit_polarity",r,0 if expected else 4,j["negative"] is True and j["candidates"]==
          [{**q,"negative":True} for q in expected_candidates])
    r=proposal(phrase,"--object","Sala Azul",subject="entidade inexistente");j=json.loads(r.stdout)
    check("unknown_alias",r,4,j["reason"]=="unknown_entity_alias" and not j["candidates"])
    r=proposal("zzqzx");j=json.loads(r.stdout);check("no_lexical_support",r,4,j["reason"]=="no_known_lexical_feature")
    r=proposal("não tem acesso", "--object","Sala Azul");check("negative_token_rejected",r,2,not r.stdout and r.stderr)
    r=proposal(phrase,"--object","Sala Azul",checkpoint=FROZEN);j=json.loads(r.stdout)
    check("legacy_checkpoint_still_works",r,0,j["candidates"]==[{"predicate":"access","terms":["ana","room_a"],"negative":False}] and "policy" not in j)
    r=run("demo","--checkpoint",CHECKPOINT,"--format","json");check("not_inference_ranker",r,2,not r.stdout and r.stderr)
    r=proposal(phrase,"--object","Sala Azul","--base",d/"base.json");check("cannot_open_base",r,2,not r.stdout and r.stderr)
    return checks


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");args=ap.parse_args()
    labels,splits,original=load_data();train=original+tuple(x for _,x in splits["train"])
    val=splits["validation"];test=splits["test"]
    frozen=SemanticMLP.from_object(parse_json(FROZEN.read_text(encoding="utf-8")))
    old_entry,old_policy=evaluate_model(frozen,val);old_entry.update(mode="frozen_v1",seed=None,features=len(frozen.features),parameters=frozen.parameter_count)
    trained=[];models=[];policies=[]
    for mode in MODES:
        for seed in SEEDS:
            m,epoch,history=train_semantic(train,(x for _,x in val),labels,seed=seed,epochs=EPOCHS,
                                       hidden=HIDDEN,rate=RATE,feature_mode=mode)
            entry,policy=evaluate_model(m,val)
            entry.update(mode=mode,seed=seed,features=len(m.features),parameters=m.parameter_count,best_epoch=epoch,history=history)
            trained.append(entry);models.append(m);policies.append(policy)
            print("VAL",mode,seed,epoch,entry["selected_policy"],policy.to_object(),
                  entry["selected_validation"],flush=True)
    def selection(i):
        x=trained[i]
        return (utility(x["selected_validation"]),
                -x["parameters"],-x["history"][x["best_epoch"]]["validation_bce"],-x["seed"])
    best=max(range(len(trained)),key=selection)
    selected_by_mode={mode:max((i for i,x in enumerate(trained) if x["mode"]==mode),key=selection) for mode in MODES}
    selected=SelectiveSemanticModel(models[best],policies[best])
    # No test access used to select the model or policy.
    test_policies(frozen,old_entry,test)
    for m,e in zip(models,trained):test_policies(m,e,test)
    data=json.dumps(selected.to_object(),ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    digest=hashlib.sha256(data.encode("utf-8")).hexdigest()
    if args.write_report:CHECKPOINT.write_text(data,encoding="utf-8")
    elif hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()!=digest:
        raise ValueError("Selective checkpoint reproduction mismatch")
    checks=cli_checks(selected)
    report={"schema":1,"experiment":"E-014","version":"0.1.4","environment":{"python":platform.python_version(),
        "system":platform.system(),"machine":platform.machine()},
        "corpus_sha256":hashlib.sha256(CORPUS.read_bytes()).hexdigest(),"old_corpus_sha256":hashlib.sha256(OLD.read_bytes()).hexdigest(),
        "frozen_checkpoint_sha256":hashlib.sha256(FROZEN.read_bytes()).hexdigest(),"checkpoint_sha256":digest,
        "config":{"seed":list(SEEDS),"modes":list(MODES),"epochs":EPOCHS,"hidden":HIDDEN,"rate":RATE,"grid":list(GRID),
            "validation_ood_target":MAX_OOD_RATE,"validation_selective_risk_target":MAX_SELECTIVE_RISK,
            "selection":"validation BCE epoch; constrained policy maximizing supported exact coverage; validation utility then fewer parameters and BCE then seed"},
        "splits":{s:{"rows":len(v),"groups":len({r["group"] for r,_ in v}),
                    "pairs":len({r["pair"] for r,_ in v if r["pair"]})} for s,v in splits.items()},
        "original_train":len(original),"total_train":len(train),"frozen":old_entry,"trained":trained,
        "selected_index":best,"selected_by_mode":selected_by_mode,"selected_mode":trained[best]["mode"],
        "selected_seed":trained[best]["seed"],"selected_policy":selected.policy.to_object(),
        "selected_test":trained[best]["selected_test"],"cli_cases":checks,
        "transfer_limits_passed":feasible(trained[best]["selected_test"]),
        "release_status":"research_only_no_automatic_inference"}
    print("FROZEN RAW",old_entry["raw_test"],"FROZEN SELECTIVE",old_entry["selected_test"],flush=True)
    for x in trained:print("TEST",x["mode"],x["seed"],"raw",x["raw_test"],"selective",x["selected_test"],flush=True)
    print("SELECTED",best,trained[best]["mode"],trained[best]["seed"],selected.policy,"CLI",sum(x["passed"] for x in checks),"/",len(checks),flush=True)
    if args.write_report:REPORT.write_text(json.dumps(report,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
    else:
        recorded=parse_json(REPORT.read_text(encoding="utf-8"))
        for name in ("selected_index","selected_test","selected_policy","frozen","trained","cli_cases","transfer_limits_passed"):
            if json.dumps(recorded[name],sort_keys=True)!=json.dumps(report[name],sort_keys=True):raise ValueError("Report reproduction mismatch: "+name)
    return 0 if all(x["passed"] for x in checks) and feasible(trained[best]["selected_validation"]) else 1


if __name__=="__main__":raise SystemExit(main())
