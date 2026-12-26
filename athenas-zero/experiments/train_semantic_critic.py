"""E-015: recurrent critic, equal-parameter order ablation, held-out calibration."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import platform
from random import Random
import subprocess
import sys

from athenas_zero import (RecurrentCritic, RejectBand, SelectiveSemanticModel, SemanticLabel,
    SemanticReview, SemanticSample, feature_keys, proposer_fingerprint, review_labels, train_critic)
from athenas_zero.portuguese import _words
from athenas_zero.protocol import parse_json

ROOT=Path(__file__).resolve().parents[1]
HISTORICAL=tuple(ROOT/"data"/f"semantic_pt_v{i}"/"corpus.json" for i in (1,2))
CORPUS=ROOT/"data"/"semantic_pt_v3"/"corpus.json"
PROPOSER=ROOT/"models"/"semantic_pt_v2"/"selective_relation_v2.json"
CHECKPOINT=ROOT/"models"/"semantic_pt_v3"/"recurrent_critic_v3.json"
REPORT=ROOT/"experiments"/"results"/"semantic_critic_v3.json"
LEXICON=ROOT/"examples"/"semantic"/"lexicon.json"
SEEDS=(17,29,43);ORDERS=("sorted","sequence")
WIDTH=10;EPOCHS=35;RATE=.10;CLIP=5.
GRID=(.05,.10,.20,.30,.40,.50,.60,.70,.80,.90,.95)
MAX_RISK=.10;MAX_OOD=.10


def load_data():
    old=[parse_json(p.read_text(encoding="utf-8")) for p in HISTORICAL]
    labels=tuple(SemanticLabel(x["predicate"],x["arity"]) for x in old[0]["labels"])
    key=lambda x:(" ".join(_words(x["phrase"])),x["arity"])
    seen={key(r) for corpus in old for r in corpus["rows"]}
    old_train=tuple(SemanticSample(r["phrase"],r["arity"],tuple(r["labels"]))
        for corpus in old for r in corpus["rows"] if r["split"]=="train")
    obj=parse_json(CORPUS.read_text(encoding="utf-8"))
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid corpus schema")
    groups={};pairs=defaultdict(list);ids=set()
    splits={name:[] for name in ("train","validation","calibration","test")}
    for r in obj["rows"]:
        if (r["split"] not in splits or r["id"] in ids or key(r) in seen
                or groups.setdefault(r["group"],r["split"])!=r["split"]):
            raise ValueError("Duplicate or group leakage")
        seen.add(key(r));ids.add(r["id"])
        x=SemanticSample(r["phrase"],r["arity"],tuple(r["labels"]))
        if not set(x.labels)<={l.predicate for l in labels if l.arity==x.arity}:raise ValueError("Invalid targets")
        if r["pair"] is not None:pairs[r["pair"]].append(r)
        splits[r["split"]].append((r,x))
    for pair,rs in pairs.items():
        if (len(rs)!=2 or rs[0]["group"]!=rs[1]["group"] or rs[0]["split"]!=rs[1]["split"]
                or rs[0]["arity"]!=rs[1]["arity"] or {bool(r["labels"]) for r in rs}!={True,False}):
            raise ValueError("Invalid pair: "+pair)
    return labels,splits,old_train


def cache(proposer,critic,data):
    return tuple((row,x,proposer.predict(x.phrase,x.arity),*critic.scores(x.phrase,x.arity)) for row,x in data)


def metrics(items,policy=None,*,standalone=False,details=False):
    c=Counter({k:0 for k in ("cases","supported","supported_exact","ood","ood_false_accept","exact",
        "accepted","accepted_wrong","ambiguous","ambiguous_exact","pairs","pairs_both_exact",
        "same_bag_pairs","same_bag_pairs_both_exact","base_correct_proposals","base_wrong_proposals",
        "correct_proposals_rejected","wrong_proposals_rejected","new_labels_introduced")})
    pairs=defaultdict(list);rows=[]
    for row,x,proposal,scores,lexical in items:
        expected=frozenset(x.labels)
        if standalone:
            actual=frozenset(p for p,s in scores if lexical and s>=.5);reason=None
        elif policy is None:actual=proposal;reason=None
        else:actual,reason=review_labels(proposal,scores,lexical,policy)
        correct=actual==expected;accepted=bool(actual);supported=bool(expected)
        c["cases"]+=1;c["supported"]+=supported;c["supported_exact"]+=supported and correct
        c["ood"]+=not supported;c["ood_false_accept"]+=not supported and accepted
        c["exact"]+=correct;c["accepted"]+=accepted;c["accepted_wrong"]+=accepted and not correct
        c["ambiguous"]+=len(expected)>1;c["ambiguous_exact"]+=len(expected)>1 and correct
        c["base_correct_proposals"]+=bool(proposal) and proposal==expected
        c["base_wrong_proposals"]+=bool(proposal) and proposal!=expected
        c["correct_proposals_rejected"]+=bool(proposal) and proposal==expected and not actual
        c["wrong_proposals_rejected"]+=bool(proposal) and proposal!=expected and not actual
        c["new_labels_introduced"]+=len(actual-proposal)
        if row["pair"]:pairs[row["pair"]].append((correct,x))
        if details:rows.append({"id":row["id"],"group":row["group"],"expected":sorted(expected),
            "proposer":sorted(proposal),"scores":dict(scores),"predicted":sorted(actual),"reason":reason,"exact":correct})
    for _,members in pairs.items():
        good=all(v for v,_ in members);c["pairs"]+=1;c["pairs_both_exact"]+=good
        collision=len(members)==2 and feature_keys(members[0][1].phrase,members[0][1].arity)==feature_keys(members[1][1].phrase,members[1][1].arity)
        c["same_bag_pairs"]+=collision;c["same_bag_pairs_both_exact"]+=collision and good
    m=dict(c)
    m["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    m["coverage"]=c["accepted"]/c["cases"]
    m["ood_rate"]=c["ood_false_accept"]/c["ood"] if c["ood"] else None
    m["supported_exact_coverage"]=c["supported_exact"]/c["supported"] if c["supported"] else None
    return m,rows


def feasible(m):
    return m["accepted_wrong"]<=MAX_RISK*m["accepted"] and m["ood_false_accept"]<=MAX_OOD*m["ood"]


def utility(m):
    return (m["supported_exact"],-m["accepted_wrong"],-m["ood_false_accept"],m["exact"])


def calibrate(items):
    policies=[RejectBand(a,b) for b in GRID for a in GRID if a<=b]+[RejectBand(0.,1.,True)]
    results=[]
    for policy in policies:
        m,_=metrics(items,policy)
        results.append((policy,m))
    best=max((p for p in results if feasible(p[1])),
             key=lambda p:(utility(p[1]),not p[0].always_abstain,p[0].high,-p[0].low))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in results]


def grouped_bootstrap(rows,*,seed=171,replicates=1000):
    """Resample intact groups; descriptive uncertainty, not population guarantee."""
    grouped=defaultdict(list)
    for row in rows:grouped[row["group"]].append(row)
    keys=tuple(sorted(grouped));rng=Random(seed)
    # Summarize by group before drawing, preserving pairs and singleton units.
    values=[]
    for g in keys:
        items=grouped[g]
        values.append((len(items),sum(bool(x["predicted"]) for x in items),
            sum(bool(x["predicted"]) and not x["exact"] for x in items),
            sum(not x["expected"] for x in items),
            sum(not x["expected"] and bool(x["predicted"]) for x in items)))
    series={name:[] for name in ("coverage","risk","ood_rate")}
    for _ in range(replicates):
        totals=[0]*5
        for __ in keys:
            v=values[rng.randrange(len(values))]
            for i,z in enumerate(v):totals[i]+=z
        n,a,e,o,f=totals
        series["coverage"].append(a/n)
        if a:series["risk"].append(e/a)
        if o:series["ood_rate"].append(f/o)
    result={}
    for name,v in series.items():
        v.sort()
        result[name]={"valid_replicates":len(v),"percentile_95":[v[int(.025*(len(v)-1))],v[int(.975*(len(v)-1))]] if v else None}
    return {"groups":len(keys),"replicates":replicates,"seed":seed,"intervals":result}


def cli_checks(selected,proposer):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(*args):return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
        capture_output=True,text=True,encoding="utf-8",timeout=15)
    def review(phrase,*opts,subject="Ana Lúcia",checkpoint=CHECKPOINT,prop=PROPOSER):
        return run("review-proposal","--lexicon",LEXICON,"--proposer",prop,"--critic",checkpoint,
                   "--subject",subject,"--phrase",phrase,*opts)
    out=[]
    def check(name,r,code,ok):
        out.append({"case":name,"exit_code":r.returncode,"expected":code,"passed":r.returncode==code and bool(ok)})
    phrase="tem acesso a";r=review(phrase,"--object","Sala Azul");j=json.loads(r.stdout)
    approved,_=review_labels(proposer.predict(phrase,2),*selected.critic.scores(phrase,2),selected.policy)
    expected=[{"predicate":p,"terms":["ana","room_a"],"negative":False} for p in sorted(approved)]
    check("review_envelope",r,0 if expected else 4,j["scope"]=="unverified_neural_suggestions_only" and
          j["candidates"]==expected and "execution" not in j and j["review"]["proposer_sha256"]==selected.proposer_sha256)
    r=review(phrase,"--object","Sala Azul","--negative");j=json.loads(r.stdout)
    check("explicit_negative",r,0 if expected else 4,j["candidates"]==[{**x,"negative":True} for x in expected])
    r=review(phrase,"--object","Sala Azul",subject="inexistente");j=json.loads(r.stdout)
    check("unknown_alias_no_output",r,4,not j["candidates"] and j["review"]["status"]=="abstained")
    r=review("zzqzx");j=json.loads(r.stdout)
    check("no_features_abstention",r,4,not j["candidates"])
    r=review("não tem acesso","--object","Sala Azul")
    check("negative_token_reserved",r,2,not r.stdout and r.stderr)
    r=review(phrase,"--object","Sala Azul","--base","nonexistent.json")
    check("no_base_argument",r,2,not r.stdout and r.stderr)
    r=run("demo","--checkpoint",CHECKPOINT,"--format","json")
    check("no_fact_ranker_compatibility",r,2,not r.stdout and r.stderr)
    r=run("propose","--lexicon",LEXICON,"--checkpoint",CHECKPOINT,"--subject","Ana Lúcia","--phrase",phrase)
    check("review_not_proposer_checkpoint",r,2,not r.stdout and r.stderr)
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        altered=Path(tmp)/"proposer.json";obj=proposer.to_object()
        obj["policy"]={"low":.9,"high":.9,"always_abstain":False}
        altered.write_text(json.dumps(obj),encoding="utf-8")
        r=review(phrase,"--object","Sala Azul",prop=altered)
        check("changed_proposer_rejected",r,2,not r.stdout and r.stderr)
    return out


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");args=ap.parse_args()
    labels,splits,old=load_data();train=old+tuple(x for _,x in splits["train"])
    val=splits["validation"];cal=splits["calibration"];test=splits["test"]
    proposer=SelectiveSemanticModel.from_object(parse_json(PROPOSER.read_text(encoding="utf-8")))
    models=[];entries=[]
    for order in ORDERS:
        for seed in SEEDS:
            m,epoch,history=train_critic(train,(x for _,x in val),labels,order=order,width=WIDTH,
                seed=seed,epochs=EPOCHS,rate=RATE,clip=CLIP)
            models.append(m);entries.append({"order":order,"seed":seed,"best_epoch":epoch,
                "features":len(m.features),"parameters":m.parameter_count,"history":history,
                "validation_bce":history[epoch]["validation_bce"]})
            print("VAL",order,seed,epoch,history[epoch]["validation_bce"],flush=True)
    # Only validation BCE selects weights, seed, order. Calibration is withheld
    # until selection. A mode-specific winner is retained for the order control.
    key=lambda i:(entries[i]["validation_bce"],entries[i]["seed"],entries[i]["order"])
    index=min(range(len(entries)),key=key)
    mode_winners={o:min((i for i,e in enumerate(entries) if e["order"]==o),key=key) for o in ORDERS}
    for i in mode_winners.values():
        e=entries[i];m=models[i];ca=cache(proposer,m,cal)
        (p,stats),grid=calibrate(ca)
        e["calibrated_policy"]=p.to_object();e["calibration_metrics"]=stats;e["calibration_grid"]=grid
        print("CAL",e["order"],e["seed"],p,stats,flush=True)
    chosen=SemanticReview(models[index],RejectBand.from_object(entries[index]["calibrated_policy"]),proposer_fingerprint(proposer))
    selected_cache=cache(proposer,chosen.critic,test)
    baseline,baseline_rows=metrics(selected_cache,details=True)
    for i,e in enumerate(entries):
        t=cache(proposer,models[i],test)
        e["standalone_test"],e["standalone_test_rows"]=metrics(t,standalone=True,details=True)
        e["fixed_agreement_test"],e["fixed_agreement_rows"]=metrics(t,RejectBand(.5,.5),details=True)
        if i in mode_winners.values():
            p=RejectBand.from_object(e["calibrated_policy"])
            e["calibrated_test"],e["calibrated_test_rows"]=metrics(t,p,details=True)
        print("TEST",e["order"],e["seed"],"standalone",e["standalone_test"]["exact"],"fixed",e["fixed_agreement_test"],
            "calibrated",e.get("calibrated_test"),flush=True)
    selected_test=entries[index]["calibrated_test"]
    selected_rows=entries[index]["calibrated_test_rows"]
    data=json.dumps(chosen.to_object(),ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    digest=hashlib.sha256(data.encode("utf-8")).hexdigest()
    if args.write_report:CHECKPOINT.write_text(data,encoding="utf-8")
    elif hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest()!=digest:raise ValueError("Critic checkpoint reproduction mismatch")
    checks=cli_checks(chosen,proposer)
    report={"schema":1,"experiment":"E-015","version":"0.1.5",
        "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
        "history_corpus_sha256":[hashlib.sha256(x.read_bytes()).hexdigest() for x in HISTORICAL],
        "corpus_sha256":hashlib.sha256(CORPUS.read_bytes()).hexdigest(),"checkpoint_sha256":digest,
        "proposer_canonical_sha256":chosen.proposer_sha256,"proposer_file_sha256":hashlib.sha256(PROPOSER.read_bytes()).hexdigest(),
        "splits":{s:{"rows":len(v),"groups":len({r["group"] for r,_ in v}),"pairs":len({r["pair"] for r,_ in v if r["pair"]})} for s,v in splits.items()},
        "old_train":len(old),"total_train":len(train),"config":{"orders":list(ORDERS),"seeds":list(SEEDS),"width":WIDTH,
            "epochs":EPOCHS,"rate":RATE,"gradient_clip":CLIP,"grid":list(GRID),"max_risk":MAX_RISK,"max_ood":MAX_OOD,
            "selection":"validation BCE for all weights and mode; separate calibration set for gate only"},
        "entries":entries,"mode_winners":mode_winners,"selected_index":index,"selected_order":entries[index]["order"],
        "selected_seed":entries[index]["seed"],"selected_policy":chosen.policy.to_object(),"baseline_test":baseline,
        "baseline_test_rows":baseline_rows,"selected_test":selected_test,
        "bootstrap":{"baseline":grouped_bootstrap(baseline_rows),"review":grouped_bootstrap(selected_rows)},
        "transfer_limits_passed":bool(selected_test["accepted"]) and feasible(selected_test),
        "release_status":"research_only_no_automatic_inference","cli_cases":checks}
    print("BASELINE",baseline,flush=True)
    print("SELECTED",index,entries[index]["order"],entries[index]["seed"],selected_test,
          "CLI",sum(x["passed"] for x in checks),"/",len(checks),flush=True)
    if args.write_report:REPORT.write_text(json.dumps(report,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n",encoding="utf-8")
    else:
        previous=parse_json(REPORT.read_text(encoding="utf-8"))
        for name in ("entries","baseline_test","selected_test","selected_index","bootstrap","cli_cases","transfer_limits_passed"):
            if json.dumps(previous[name],sort_keys=True)!=json.dumps(report[name],sort_keys=True):raise ValueError("Report differs: "+name)
    return 0 if all(x["passed"] for x in checks) and selected_test["new_labels_introduced"]==0 and feasible(entries[index]["calibration_metrics"]) else 1


if __name__=="__main__":raise SystemExit(main())
