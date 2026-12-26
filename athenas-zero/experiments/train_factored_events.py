"""E-018: matched-data flat/factored heads and separate sequence calibration."""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unicodedata

from athenas_zero import (ConditionalEvents, EventAlias, EventClass, EventNet, EventPolicy, EventSample,
    FactoredEventNet, LearnedEvents, SequencePolicy, TemporalContract, event_classes,
    temporal_fingerprint, train_events, train_factored_events)
from athenas_zero.temporal import _abstention
from train_event_learning import (calibrate, event_metrics, event_pass, feasible, jaccard, label, load,
    predict, project_trace, raw_scores, score_cache, sha, HISTORICAL, CONTRACT, SEEDS, WIDTH, EPOCHS, RATE)

ROOT=Path(__file__).resolve().parents[1]
EVENTS=ROOT/"data/event_pt_v2/events.json"
SEQUENCES=ROOT/"data/event_pt_v2/sequences.json"
PREVIOUS_EVENTS=ROOT/"data/event_pt_v1/events.json"
PREVIOUS_SEQUENCES=ROOT/"data/event_pt_v1/sequences.json"
PREVIOUS_MODEL=ROOT/"models/event_pt_v1/learned_events_v1.json"
CHECKPOINT=ROOT/"models/event_pt_v2/factored_events_v1.json"
FLAT_CHECKPOINT=ROOT/"models/event_pt_v2/flat_comparison_v1.json"
REPORT=ROOT/"experiments/results/factored_events_v1.json"
EVENT_CASES=ROOT/"experiments/results/factored_events_cases_v1.json"
SEQUENCE_CASES=ROOT/"experiments/results/factored_sequences_cases_v1.json"
SPLITS=("train","validation","event_calibration","sequence_calibration","test")
PRODUCT_GRID=(0.,.10,.20,.30,.40,.50,.60,.70,.80,.90,.95)


def norm(s):
    return " ".join(unicodedata.normalize("NFC",s).casefold().split())


def load_data(contract):
    classes=set(event_classes(contract))
    historical={(r["arity"],norm(r["phrase"])) for p in HISTORICAL[:3] for r in load(p)["rows"]}
    historical.update((r["arity"],norm(r["text"])) for r in load(HISTORICAL[3])["rows"])
    historical.update((r["arity"],norm(r["text"])) for r in load(PREVIOUS_SEQUENCES)["rows"])
    old=load(PREVIOUS_EVENTS)["rows"]
    historical.update((r["target"]["arity"],norm(r["text"])) for r in old)
    ids={r["id"]:r for r in old if r["split"]=="train" and r["anchor"]}
    prior_train=[(r,EventSample(r["text"],EventClass.from_object(r["target"]))) for r in old if r["split"]=="train"]
    if any(x.target not in classes for _,x in prior_train):raise ValueError("Prior class mismatch")
    splits={s:[] for s in SPLITS};groups={};keys=set()
    obj=load(EVENTS)
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid new events")
    for r in obj["rows"]:
        x=EventSample(r["text"],EventClass.from_object(r["target"]));key=(x.target.arity,norm(x.text))
        if (x.target not in classes or r["split"] not in splits or key in historical or key in keys or r["id"] in ids
                or groups.setdefault(r["group"],r["split"])!=r["split"]
                or r["variant"] not in ("finite","infinitive","modal") or (r["variant"]=="modal")==x.target.supported):
            raise ValueError("Event leakage or invalid contrast")
        ids[r["id"]]=r;keys.add(key);splits[r["split"]].append((r,x))
    if any({x.target for _,x in data}!=classes for data in splits.values()):raise ValueError("Incomplete classes")
    for data in splits.values():
        grouped=defaultdict(list)
        for r,x in data:grouped[r["group"]].append(r)
        for group in grouped.values():
            if len(group)!=9 or {(r["variant"],r["family_effect"]) for r in group}!={(v,e) for v in ("finite","infinitive","modal") for e in ("active","inactive","unknown")}:
                raise ValueError("Incomplete contrast family")
    sequences={s:[] for s in ("validation","sequence_calibration","test")};keys=set();seqids=set();seqgroups={}
    obj=load(SEQUENCES)
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid sequences schema")
    for r in obj["rows"]:
        key=(r["arity"],norm(r["text"]),tuple(sorted(r["initial"].items())))
        parts=[ids[x] for x in r["parts"]]
        if (r["split"] not in sequences or key in keys or r["id"] in seqids or key[:2] in historical
                or seqgroups.setdefault(r["group"],r["split"])!=r["split"]
                or sorted(r["order"])!=list(range(len(parts))) or not set(r["negated"])<=set(range(len(parts)))
                or any(x["target"]["arity"]!=r["arity"] or (x["split"]!=r["split"] and not x.get("anchor",False)) for x in parts)
                or all(x.get("anchor",False) for x in parts)):
            raise ValueError("Sequence split leakage or invalid order")
        state={p.predicate:r["initial"].get(p.predicate,"unknown") for p in contract.labels if p.arity==r["arity"]}
        trace=[]
        for i in r["order"]:
            t=parts[i]["target"];p=t["predicate"]
            if p is None:state=None;trace=None;break
            before=state[p];after=before if i in r["negated"] else t["effect"]
            state[p]=after;trace.append({"surface_index":i,"predicate":p,"effect":t["effect"],"negated":i in r["negated"],"before":before,"after":after})
        if state!=r["expected_terminal"] or trace!=r["expected_trace"]:raise ValueError("Bad sequence gold")
        keys.add(key);seqids.add(r["id"]);sequences[r["split"]].append(r)
    return prior_train,splits,sequences,ids


def contrast_metrics(rows,predictions):
    by=defaultdict(list);pairs=Counter();effects=Counter()
    for (r,x),p in zip(rows,predictions):
        good=(p==x.target if x.target.supported else p is None)
        by[(r["group"],r["family_effect"])].append((r["variant"],good))
        if x.target.supported:
            effects[x.target.effect.value+"_total"]+=1;effects[x.target.effect.value+"_correct"]+=good
    for g in by.values():
        d=dict(g);pairs["pairs"]+=1
        pairs["finite_modal_both_exact"]+=d["finite"] and d["modal"]
        pairs["infinitive_modal_both_exact"]+=d["infinitive"] and d["modal"]
        pairs["all_three_exact"]+=all(d.values())
    return {**dict(pairs),"by_effect":dict(effects)}


def sequence_metrics(rows,results):
    c=Counter({k:0 for k in ("cases","supported","supported_exact","ood","ood_false_accept","accepted","accepted_wrong",
                      "terminal_exact_supported","terminal_correct_trace_wrong","exact","paired_groups","paired_both_exact")})
    groups=defaultdict(list)
    for r,x in zip(rows,results):
        s=r["expected_terminal"] is not None;a=x["status"]=="interpreted"
        term=a and s and x["terminal"]==r["expected_terminal"]
        correct=term and project_trace(x["trace"])==r["expected_trace"]
        exact=correct if s else not a
        if not a and (x["trace"] or x["terminal"] is not None or x["active_predicates"]):raise ValueError("Partial output")
        c["cases"]+=1;c["supported"]+=s;c["supported_exact"]+=bool(correct);c["ood"]+=not s
        c["ood_false_accept"]+=not s and a;c["accepted"]+=a;c["accepted_wrong"]+=a and not correct
        c["terminal_exact_supported"]+=bool(term);c["terminal_correct_trace_wrong"]+=term and not correct
        c["exact"]+=bool(exact);groups[r["group"]].append(bool(exact))
    for g in groups.values():
        if len(g)==2:c["paired_groups"]+=1;c["paired_both_exact"]+=all(g)
    m=dict(c);m["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    m["coverage"]=c["accepted"]/c["cases"];m["supported_coverage"]=c["supported_exact"]/c["supported"]
    m["ood_rate"]=c["ood_false_accept"]/c["ood"]
    return m


def apply_sequence_policy(result,policy):
    # Same gate as ConditionalEvents.interpret, on cached complete results.
    if result["status"]!="interpreted":return result
    scores=[x["recognition"]["confidence"] for x in result["trace"] if x["recognition"]["source"]=="learned"]
    accepted,score,reason=policy.decide(scores)
    if accepted:return result
    return {**result,**_abstention(reason,result["arity"],result["initial"]),"learned_rejection":reason,"learned_sequence_score":score}


def calibrate_sequence(rows,cache):
    grid=[]
    for p in [SequencePolicy(x) for x in PRODUCT_GRID]+[SequencePolicy(1.,True)]:
        m=sequence_metrics(rows,[apply_sequence_policy(x,p) for x in cache]);grid.append((p,m))
    best=max((q for q in grid if feasible(q[1])),key=lambda q:(q[1]["supported_exact"],-q[1]["accepted_wrong"],
        -q[1]["ood_false_accept"],q[0].learned_abstain if not q[1]["accepted"] else not q[0].learned_abstain,q[0].minimum_product))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def run_sequences(rows,method):
    return [method(r) for r in rows]


def method(model,contract,event_policy,sequence_policy):
    c=ConditionalEvents(model,event_policy,sequence_policy,temporal_fingerprint(contract))
    return lambda r:c.interpret(contract,r["text"],r["arity"],r["initial"])


def model_stats(model,rows,policy):
    cache=score_cache(model,rows);out=predict(cache,policy)
    return event_metrics(rows,out),contrast_metrics(rows,out)


def compact_result(r):
    return {"status":r["status"],"reason":r["reason"],"learned_rejection":r.get("learned_rejection"),
            "sequence_score":r.get("learned_sequence_score"),"terminal":r["terminal"],"trace":project_trace(r["trace"])}


def cli_checks(selected,contract,example):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(*args):return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
        capture_output=True,text=True,encoding="utf-8",timeout=10)
    def call(phrase,a,*args,ctp=CONTRACT,cp=CHECKPOINT):
        return run("interpret-factored-state","--contract",ctp,"--checkpoint",cp,"--arity",a,"--text",phrase,*args)
    checks=[]
    def check(name,r,code,ok):
        try:j=json.loads(r.stdout) if r.stdout else None;passed=r.returncode==code and ok(j,r)
        except (ValueError,KeyError,TypeError):passed=False
        checks.append({"case":name,"code":r.returncode,"expected":code,"passed":bool(passed)})
    check("declared_priority",call("liberou o acesso",2),0,lambda j,r:j["terminal"]["access"]=="active" and j["trace"][0]["recognition"]["source"]=="declared")
    t=example["target"];actual=selected.interpret(contract,example["text"],t["arity"])
    check("novel_policy",call(example["text"],t["arity"]),0 if actual["status"]=="interpreted" else 4,lambda j,r:all(j[k]==v for k,v in actual.items()))
    check("unsupported_scope",call("liberou o acesso depois de bloquear o acesso depois liberou o acesso",2),4,lambda j,r:j["terminal"] is None and not j["trace"])
    check("unknown_event",call("liberou o acesso depois zzqzx",2),4,lambda j,r:j["terminal"] is None and not j["trace"])
    check("no_execution",call("liberou o acesso",2),0,lambda j,r:j["recognition_scope"]=="experimental_factored_event_suggestions_only" and not {"candidates","execution","selected_id","confirmation"}&set(j))
    check("no_base",call("liberou o acesso",2,"--base","bad"),2,lambda j,r:j is None and bool(r.stderr))
    check("no_confirm",call("liberou o acesso",2,"--confirm","bad"),2,lambda j,r:j is None and bool(r.stderr))
    check("flat_checkpoint_comparison",call("liberou o acesso",2,cp=FLAT_CHECKPOINT),0,lambda j,r:j["terminal"]["access"]=="active")
    check("old_checkpoint_incompatible",call("liberou o acesso",2,cp=PREVIOUS_MODEL),2,lambda j,r:j is None and bool(r.stderr))
    check("not_ranker",run("demo","--checkpoint",CHECKPOINT,"--format","json"),2,lambda j,r:j is None and bool(r.stderr))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"changed.json";o=contract.to_object();o["aliases"][0]["effect"]="inactive";p.write_text(json.dumps(o),encoding="utf-8")
        check("changed_contract",call("liberou o acesso",2,ctp=p),2,lambda j,r:j is None and bool(r.stderr))
    check("old_interpret_unchanged",run("interpret-state","--contract",CONTRACT,"--arity",2,"--text","liberou o acesso"),0,
          lambda j,r:"recognition_scope" not in j and j["terminal"]["access"]=="active")
    return checks


def write_or_verify(path,obj,write):
    data=json.dumps(obj,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    if write:path.write_text(data,encoding="utf-8")
    elif path.read_text(encoding="utf-8")!=data:raise ValueError("Reproduction mismatch: "+str(path))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));prior,splits,seq,ids=load_data(contract);classes=event_classes(contract)
    train=prior+splits["train"];entries={};winners={};selected={};checkpoints={}
    test=splits["test"];seqtest=seq["test"];fixed=EventPolicy(0.,0.);open_seq=SequencePolicy(0.)
    for name,trainer in (("flat",train_events),("factored",train_factored_events)):
        models=[];hist=[]
        for seed in SEEDS:
            m,e,h=trainer((x for _,x in train),(x for _,x in splits["validation"]),classes,width=WIDTH,seed=seed,epochs=EPOCHS,rate=RATE)
            models.append(m);hist.append({"seed":seed,"epoch":e,"features":len(m.features),"parameters":m.parameter_count,
                "validation_ce":h[e]["validation_ce"],"history":h})
            print("validation",name,seed,e,h[e]["validation_ce"],flush=True)
        index=min(range(len(hist)),key=lambda i:(hist[i]["validation_ce"],hist[i]["seed"]))
        winners[name]=index;m=models[index]
        (ep,cal),grid=calibrate(splits["event_calibration"],score_cache(m,splits["event_calibration"]))
        validation_seq=run_sequences(seq["validation"],method(m,contract,fixed,open_seq))
        s_cache=run_sequences(seq["sequence_calibration"],method(m,contract,ep,open_seq))
        (sp,scal),sgrid=calibrate_sequence(seq["sequence_calibration"],s_cache)
        chosen=ConditionalEvents(m,ep,sp,temporal_fingerprint(contract));selected[name]=chosen
        path=CHECKPOINT if name=="factored" else FLAT_CHECKPOINT
        checkpoints[name]=write_or_verify(path,chosen.to_object(),args.write_report)
        for i,e in enumerate(hist):
            cache=score_cache(models[i],test);e["raw_test"]=raw_scores(test,cache);e["fixed_test"]=event_metrics(test,predict(cache,fixed))
        entries[name]={"seeds":hist,"selected_index":index,"event_policy":ep.to_object(),"event_calibration":cal,
            "event_grid":grid,"sequence_policy":sp.to_object(),"sequence_calibration":scal,"sequence_grid":sgrid,
            "validation_sequence_fixed":sequence_metrics(seq["validation"],validation_seq),
            "sequence_calibration_before_gate":sequence_metrics(seq["sequence_calibration"],s_cache)}
        print("selected",name,hist[index]["seed"],ep,cal,sp,scal,flush=True)
    # No test information was used to fit/choose weights or either policy.
    prev=LearnedEvents.from_object(load(PREVIOUS_MODEL))
    if prev.contract_sha256!=temporal_fingerprint(contract):raise ValueError("Frozen E017 contract mismatch")
    alias={(x.arity," ".join(x.words)):EventClass(x.arity,x.predicate,x.effect) for x in contract.aliases}
    predictions={"alias":tuple(alias.get((x.target.arity,norm(x.text))) for _,x in test),
                 "train_jaccard":jaccard(train,test),"e017_fixed":predict(score_cache(prev.model,test),fixed),
                 "e017_published":predict(score_cache(prev.model,test),prev.policy)}
    test_caches={}
    for name,c in selected.items():
        cache=score_cache(c.model,test);test_caches[name]=cache
        predictions[name+"_fixed"]=predict(cache,fixed);predictions[name+"_calibrated"]=predict(cache,c.event_policy)
    event_stats={k:{"metrics":event_metrics(test,v),"contrasts":contrast_metrics(test,v)} for k,v in predictions.items()}
    event_details=[]
    for i,(r,x) in enumerate(test):
        d={"id":r["id"],"group":r["group"],"target":label(x.target),
           "predictions":{k:label(v[i]) for k,v in predictions.items()},
           "scores":{k:[{"class":label(t),"score":p} for t,p in cache[i][0]] for k,cache in test_caches.items()}}
        o,p,e,_=selected["factored"].model.factors(x.text,x.target.arity)
        d["factored_heads"]={"occurrence":o,"predicates":p,"effects":{k:{q.value:v for q,v in vv.items()} for k,vv in e.items()}}
        event_details.append(d)
    oracle={(r["target"]["arity"],norm(r["text"])):EventClass.from_object(r["target"]) for r in ids.values() if r["split"]=="test"}
    def oracle_resolver(words,a):
        q=oracle.get((a," ".join(words)))
        return EventAlias(q.predicate,a,words,q.effect) if q is not None and q.supported else None
    methods={"alias":lambda r:contract.interpret(r["text"],r["arity"],r["initial"]),
             "oracle_events":lambda r:contract._interpret(r["text"],r["arity"],r["initial"],resolver=oracle_resolver),
             "e017_fixed":method(prev.model,contract,fixed,open_seq)}
    for name,c in selected.items():
        methods[name+"_fixed"]=method(c.model,contract,fixed,open_seq)
        methods[name+"_event_only"]=method(c.model,contract,c.event_policy,open_seq)
        methods[name+"_calibrated"]=method(c.model,contract,c.event_policy,c.sequence_policy)
    seq_results={k:run_sequences(seqtest,fn) for k,fn in methods.items()}
    seq_stats={k:sequence_metrics(seqtest,v) for k,v in seq_results.items()}
    seq_details=[{"id":r["id"],"group":r["group"],"results":{k:compact_result(v[i]) for k,v in seq_results.items()}}
                 for i,r in enumerate(seqtest)]
    case_hashes={EVENT_CASES.name:write_or_verify(EVENT_CASES,{"schema":1,"rows":event_details},args.write_report),
                 SEQUENCE_CASES.name:write_or_verify(SEQUENCE_CASES,{"schema":1,"rows":seq_details},args.write_report)}
    checks=cli_checks(selected["factored"],contract,test[0][0])
    report={"schema":1,"experiment":"E-018","version":"0.1.8","checkpoint_sha256":checkpoints,"case_sha256":case_hashes,
            "data_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (CONTRACT,EVENTS,SEQUENCES,PREVIOUS_EVENTS,PREVIOUS_SEQUENCES,PREVIOUS_MODEL,*HISTORICAL)},
            "protocol":{"width":WIDTH,"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,
                        "heads":"flat 14 logits vs factored 20 logits, same shared width and train; parameter counts differ",
                        "selection":"best epoch and seed separately per architecture by validation joint CE; event calibration then disjoint sequence calibration; never test selection",
                        "sequence_score":"product of accepted learned joint scores; heuristic, not probability of sequence truth",
                        "criteria":{"minimum_supported_exact":.5,"maximum_risk":.1,"maximum_ood":.1}},
            "historical_train":len(prior),"total_train":len(train),
            "splits":{s:{"cases":len(data),"groups":len({r["group"] for r,_ in data}),"supported":sum(x.target.supported for _,x in data)} for s,data in splits.items()},
            "sequence_splits":{s:{"cases":len(data),"groups":len({r["group"] for r in data}),"supported":sum(r["expected_terminal"] is not None for r in data)} for s,data in seq.items()},
            "architectures":entries,"event_test":event_stats,"sequence_test":seq_stats,
            "targets":{name:{"event":event_pass(event_stats[name+"_calibrated"]["metrics"]),"sequence":event_pass(seq_stats[name+"_calibrated"])} for name in selected},
            "cli_cases":checks,"release_status":"research_only_opt_in_no_execution"}
    write_or_verify(REPORT,report,args.write_report)
    for k,v in event_stats.items():print("event",k,v["metrics"])
    for k,v in seq_stats.items():print("sequence",k,v)
    print("targets",report["targets"],"CLI",sum(x["passed"] for x in checks),"/",len(checks))
    return 0 if all(x["passed"] for x in checks) else 1

if __name__=="__main__":raise SystemExit(main())
