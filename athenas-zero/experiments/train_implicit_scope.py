"""E-022 reproducible lexical span model, chart and set-valued evaluation."""
from __future__ import annotations
import argparse
from collections import Counter
import json
import os
from pathlib import Path
from random import Random
import subprocess
import sys
from athenas_zero import (OperatorGrammar, TemporalContract, ImplicitProposer, SpanPolicy,
                          SpanSample, train_spans, flat_tokens)
from athenas_zero.implicit_scope import (ROLES, CONNECTORS, MAX_SPAN, chart_result, declared_roles,
                                      span_cache, select_roles, valid_role)
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/implicit_pt_v1/sentences.json"
GRAMMAR=ROOT/"examples/operators/grammar.json";CONTRACT=ROOT/"examples/temporal/contract.json"
OUT=ROOT/"models/implicit_pt_v1";REPORT=ROOT/"experiments/results/implicit_scope_v1.json"
CASES=ROOT/"experiments/results/implicit_scope_cases_v1.json"
SEEDS=(17,29);EPOCHS=14;RATE=.2


def load(path):return json.loads(path.read_text(encoding="utf-8"))


def data():
    groups={k:[] for k in ("train","validation","calibration","test")};seen=set();ids=set();owners={};lex={}
    for r in load(DATA)["rows"]:
        t=flat_tokens(r["text"]);s=r["split"]
        if t in seen or r["id"] in ids or owners.setdefault(r["group"],s)!=s:raise ValueError("Partition leakage")
        seen.add(t);ids.add(r["id"]);roles={}
        for i,j,k in r["roles"]:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or any(w in CONNECTORS for w in t[i:j]) or not valid_role(t[i:j],k):
                raise ValueError("Invalid gold span")
            if (i,j) in roles:raise ValueError("Duplicate role")
            roles[i,j]=(k,)
            if k=="event" and not r["declared_control"] and lex.setdefault(t[i:j],s)!=s:raise ValueError("Event split leakage")
        if chart_result(t,roles)["signatures"]!=r["gold"]:raise ValueError("Independent gold disagrees with chart "+r["id"])
        groups[s].append((r,t,roles))
    return groups


def samples(rows,*,balance=False):
    # Context-free span model: any annotated lexical form in a particular split
    # remains a possible lexical role at every position. Reject only forms not
    # annotated anywhere in that partition; count conflicts separately.
    positive={};pool=set();negative_occurrences=set()
    for r,t,roles in rows:
        for (i,j),(k,) in roles.items():
            w=t[i:j]
            if w in positive and positive[w]!=k:raise ValueError("Conflicting positive lexical roles")
            positive[w]=k
        for i in range(len(t)):
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                if t[j-1] in CONNECTORS:break
                w=t[i:j];pool.add(w)
                if (i,j) not in roles:negative_occurrences.add(w)
    values={k:[] for k in ROLES}
    for w in sorted(pool):
        k=positive.get(w,"reject");values[k].append(SpanSample(w,k))
    result=[v for k in ROLES for v in values[k]]
    if balance:
        # Keep every reject once. Oversample rare positives deterministically
        # to roughly equal mass per role, without inventing new samples.
        target=max(1,len(values["reject"])//5)
        rng=Random(17)
        for k in ROLES[:-1]:
            v=values[k]
            if not v:raise ValueError("Missing role")
            result.extend(rng.choice(v) for _ in range(max(0,target-len(v))))
    return result,{"unique":{k:len(v) for k,v in values.items()},"positive_forms_also_unannotated":len(set(positive)&negative_occurrences),"training_rows":len(result)}


def metrics(rows,results):
    c=Counter({k:0 for k in ("cases","unique","ambiguous","ood","exact_unique","exact_ambiguous","ood_accept","any_candidate","wrong_set","ambiguous_to_unique","ambiguous_abstained","limit_refusals","unique_wrong_single")})
    for (r,t,g),res in zip(rows,results):
        gold=r["gold"];actual=res["signatures"];c["cases"]+=1
        kind="unique" if len(gold)==1 else "ambiguous" if gold else "ood";c[kind]+=1
        c["any_candidate"]+=bool(actual);c["wrong_set"]+=bool(actual) and actual!=gold
        c["ood_accept"]+=not gold and bool(actual)
        c["exact_unique"]+=kind=="unique" and actual==gold
        c["exact_ambiguous"]+=kind=="ambiguous" and actual==gold
        c["ambiguous_to_unique"]+=kind=="ambiguous" and len(actual)==1
        c["ambiguous_abstained"]+=kind=="ambiguous" and not actual
        c["unique_wrong_single"]+=kind=="unique" and len(actual)==1 and actual!=gold
        c["limit_refusals"]+=str(res["reason"]).startswith("chart_")
    m=dict(c);m["supported_exact"]=m["exact_unique"]+m["exact_ambiguous"]
    m["supported_coverage"]=m["supported_exact"]/(m["unique"]+m["ambiguous"]) if m["unique"]+m["ambiguous"] else None
    m["set_risk"]=m["wrong_set"]/m["any_candidate"] if m["any_candidate"] else None
    m["ood_rate"]=m["ood_accept"]/m["ood"] if m["ood"] else None
    m["false_unique_rate"]=m["ambiguous_to_unique"]/m["ambiguous"] if m["ambiguous"] else None
    return m


def feasible(m):
    return all(m[k] is None or m[k]<=.10 for k in ("set_risk","ood_rate","false_unique_rate"))


def cached(rows,decl,model=None):return [span_cache(t,decl,model) for _,t,_ in rows]
def infer(rows,cache,policy):return [chart_result(t,select_roles(t,q,policy)) for (_,t,_),q in zip(rows,cache)]
def oracle(rows):return [chart_result(t,g) for _,t,g in rows]
def lexical_metrics(rows,cache,policy):
    counts={k:Counter({"gold":0,"predicted":0,"matched":0}) for k in ROLES[:-1]}
    exact_rows=0;exact_supported=0
    for (r,t,g),q in zip(rows,cache):
        p=select_roles(t,q,policy)
        gold={(i,j,k) for (i,j),ks in g.items() for k in ks}
        pred={(i,j,k) for (i,j),ks in p.items() for k in ks}
        exact_rows+=gold==pred;exact_supported+=bool(r["gold"]) and gold==pred
        for k in counts:
            counts[k]["gold"]+=sum(x[2]==k for x in gold)
            counts[k]["predicted"]+=sum(x[2]==k for x in pred)
            counts[k]["matched"]+=sum(x[2]==k for x in gold&pred)
    out={}
    for k,c in counts.items():
        out[k]={**c,"precision":c["matched"]/c["predicted"] if c["predicted"] else None,
                "recall":c["matched"]/c["gold"] if c["gold"] else None}
    return {"roles":out,"exact_rows":exact_rows,"exact_supported_rows":exact_supported,
            "note":"annotated lexical span roles; extras can be legitimate lexical forms in other contexts"}
def calibrate(rows,cache):
    policies=[SpanPolicy(c,m) for c in (.4,.5,.6,.7,.8,.9,.95,.98) for m in (0.,.1,.2)]+[SpanPolicy(1.,1.,True)]
    grid=[]
    for p in policies:
        met=metrics(rows,infer(rows,cache,p));grid.append((p,met))
    best=max((x for x in grid if feasible(x[1])),key=lambda x:(x[1]["supported_exact"],-x[1]["wrong_set"],
        -x[1]["ambiguous_to_unique"],-x[1]["ood_accept"],x[0].declared_only,x[0].confidence,x[0].margin))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def cli_checks(checkpoint,rows,expected):
    env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));checks=[]
    # Representative unique, ambiguous, refusal and declared controls, not a new tuning split.
    picks={}
    for (r,t,_),o in zip(rows,expected):
        picks.setdefault((o["status"],r["declared_control"]), (r,o))
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","propose-implicit-tree","--grammar",str(GRAMMAR),
                          "--contract",str(CONTRACT),"--checkpoint",str(checkpoint),"--text",r["text"]],env=env,capture_output=True,text=True)
        actual=json.loads(p.stdout) if p.stdout else {}
        checks.append({"id":r["id"],"pass":p.returncode==(0 if o["status"]=="proposed" else 4) and
            all(actual.get(k)==v for k,v in o.items()) and not ({"initial","terminal","trace","state"}&set(actual))})
    return checks


def main():
    arg=argparse.ArgumentParser();arg.add_argument("--write-report",action="store_true");a=arg.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract)
    rows=data();train,ts=samples(rows["train"],balance=True);val,vs=samples(rows["validation"])
    print("samples",ts,vs,flush=True)
    report={"schema":1,"experiment":"E-022","corpus_sha256":_digest(load(DATA)),
            "seed_candidates":list(SEEDS),"epochs":EPOCHS,"rate":RATE,"train_spans":ts,"validation_spans":vs,
            "splits":{s:len(rs) for s,rs in rows.items()},"targets":{"set_risk_max":.10,"ood_max":.10,"false_unique_max":.10,"supported_exact_min":.50},
            "models":{},"baselines":{}}
    test=rows["test"];cal=rows["calibration"]
    results={"oracle":oracle(test),"declared":infer(test,cached(test,decl),SpanPolicy(1.,1.,True))}
    report["baselines"]={k:metrics(test,v) for k,v in results.items()}
    for mode in ("word","subword"):
        trials=[];models=[]
        for seed in SEEDS:
            model,epoch,hist=train_spans(train,val,mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            ce=hist[epoch]["validation_ce"];trials.append({"seed":seed,"best_epoch":epoch,"history":list(hist),"validation_ce":ce});models.append((ce,seed,model,epoch))
            print(mode,seed,epoch,ce,flush=True)
        ce,seed,model,epoch=min(models,key=lambda p:p[:2])
        (policy,calmet),grid=calibrate(cal,cached(cal,decl,model))
        ck=ImplicitProposer(model,policy,_digest(grammar.to_object()));path=OUT/(mode+"_spans_v1.json")
        sha=write_or_verify(path,ck.to_object(),a.write_report)
        testcache=cached(test,decl,model)
        res=infer(test,testcache,policy);results[mode]=res;met=metrics(test,res)
        cli=cli_checks(path,test,res)
        if not all(q["pass"] for q in cli):raise ValueError("CLI verification failed")
        report["models"][mode]={"seed":seed,"epoch":epoch,"parameters":model.parameter_count,"features":len(model.features),
            "trials":trials,"policy":policy.to_object(),"calibration":calmet,"calibration_grid":grid,"test":met,
            "test_lexical_diagnostic":lexical_metrics(test,testcache,policy),
            "test_target_pass":feasible(met) and met["supported_coverage"]>=.5,"checkpoint_sha256":sha,"cli":cli}
        print(mode,"policy",policy,"cal",calmet,"test",met,"CLI",len(cli),flush=True)
    cases={"schema":1,"experiment":"E-022","rows":[{"id":r["id"],"text":r["text"],"gold":r["gold"],
        "declared_control":r["declared_control"],"predictions":{k:{"status":v[i]["status"],"reason":v[i]["reason"],
        "signatures":v[i]["signatures"]} for k,v in results.items()}} for i,(r,t,g) in enumerate(test)]}
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print("baselines",report["baselines"],flush=True)

if __name__=="__main__":main()
