"""E-017: learn event classes; compose only complete hypothetical sequences."""
from __future__ import annotations

import argparse
from collections import Counter,defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from athenas_zero import (EventAlias, EventClass, EventPolicy, EventSample, LearnedEvents, State,
    TemporalContract, event_classes, event_features, temporal_fingerprint, train_events)
from athenas_zero.portuguese import _words
from athenas_zero.protocol import parse_json

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/"examples/temporal/contract.json"
EVENTS=ROOT/"data/event_pt_v1/events.json"
SEQUENCES=ROOT/"data/event_pt_v1/sequences.json"
CHECKPOINT=ROOT/"models/event_pt_v1/learned_events_v1.json"
REPORT=ROOT/"experiments/results/event_learning_v1.json"
HISTORICAL=tuple(ROOT/"data"/f"semantic_pt_v{i}"/"corpus.json" for i in (1,2,3))+(ROOT/"data/temporal_pt_v1/corpus.json",)
SEEDS=(17,29,43);WIDTH=18;EPOCHS=45;RATE=.20
CONFIDENCES=(.20,.30,.40,.50,.60,.70,.80,.90,.95)
MARGINS=(0.,.10,.20,.30,.40,.50)
MAX_RISK=.10;MAX_OOD=.10;MIN_SUPPORTED=.50


def load(path):return parse_json(path.read_text(encoding="utf-8"))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def norm(text):return " ".join(_words(text))
def label(x):return x.to_object() if x is not None else None


def load_data(contract):
    classes=set(event_classes(contract))
    historical={(r["arity"],norm(r["phrase"])) for p in HISTORICAL[:3] for r in load(p)["rows"]}
    for r in load(HISTORICAL[3])["rows"]:
        try:historical.add((r["arity"],norm(r["text"])))
        except ValueError:pass
    declared={(x.arity," ".join(x.words)):EventClass(x.arity,x.predicate,x.effect) for x in contract.aliases}
    obj=load(EVENTS)
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid event corpus")
    groups={};ids={};texts=set();splits={s:[] for s in ("train","validation","calibration","test")}
    for r in obj["rows"]:
        x=EventSample(r["text"],EventClass.from_object(r["target"]));key=(x.target.arity,norm(x.text))
        if (x.target not in classes or r["split"] not in splits or type(r["anchor"]) is not bool
                or r["id"] in ids or key in texts or groups.setdefault(r["group"],r["split"])!=r["split"]
                or (r["anchor"] and (r["split"]!="train" or declared.get(key)!=x.target))
                or (not r["anchor"] and (key in historical or key in declared))):
            raise ValueError("Event leakage or invalid label: "+r["id"])
        ids[r["id"]]=r;texts.add(key);splits[r["split"]].append((r,x))
    if {(r["target"]["arity"],norm(r["text"])) for r,_ in splits["train"] if r["anchor"]}!=set(declared):
        raise ValueError("Missing declared anchors")
    if any({x.target for _,x in split}!=classes for split in splits.values()):
        raise ValueError("Missing class in split")
    obj=load(SEQUENCES)
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid sequences schema")
    seqids=set();seqkeys=set();rows=[]
    for r in obj["rows"]:
        key=(r["arity"],norm(r["text"]),tuple(sorted(r["initial"].items())))
        if r["id"] in seqids or key in seqkeys or (r["arity"],norm(r["text"])) in historical:
            raise ValueError("Sequence duplication")
        seqids.add(r["id"]);seqkeys.add(key)
        parts=[ids[i] for i in r["parts"]]
        if (not 1<=len(parts)<=12 or sorted(r["order"])!=list(range(len(parts)))
                or not set(r["negated"])<=set(range(len(parts)))
                or any(x["target"]["arity"]!=r["arity"] or (x["split"]!="test" and not x["anchor"]) for x in parts)
                or all(x["anchor"] for x in parts)):
            raise ValueError("Non-held-out sequence parts or invalid order")
        # Independent state/trace check from annotated event targets.
        states={p.predicate:r["initial"].get(p.predicate,"unknown") for p in contract.labels if p.arity==r["arity"]}
        gold=[]
        for i in r["order"]:
            t=parts[i]["target"];p=t["predicate"]
            if p is None:states=None;gold=None;break
            before=states[p];after=before if i in r["negated"] else t["effect"]
            states[p]=after;gold.append({"surface_index":i,"predicate":p,"effect":t["effect"],"negated":i in r["negated"],"before":before,"after":after})
        if states!=r["expected_terminal"] or gold!=r["expected_trace"]:raise ValueError("Bad sequence gold")
        rows.append(r)
    return splits,rows,ids


def event_metrics(rows,predictions):
    c=Counter({k:0 for k in ("cases","supported","supported_exact","ood","ood_false_accept","accepted","accepted_wrong","exact")})
    for (_,x),p in zip(rows,predictions):
        s=x.target.supported;good=(p==x.target if s else p is None)
        c["cases"]+=1;c["supported"]+=s;c["supported_exact"]+=s and good
        c["ood"]+=not s;c["ood_false_accept"]+=not s and p is not None
        c["accepted"]+=p is not None;c["accepted_wrong"]+=p is not None and not good;c["exact"]+=good
    m=dict(c)
    m["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    m["coverage"]=c["accepted"]/c["cases"]
    m["supported_coverage"]=c["supported_exact"]/c["supported"] if c["supported"] else None
    m["ood_rate"]=c["ood_false_accept"]/c["ood"] if c["ood"] else None
    return m


def feasible(m):
    return m["accepted_wrong"]<=MAX_RISK*m["accepted"] and m["ood_false_accept"]<=MAX_OOD*m["ood"]


def event_pass(m):
    return bool(m["accepted"]) and feasible(m) and m["supported_coverage"]>=MIN_SUPPORTED


def score_cache(model,rows):
    return tuple(model.scores(x.text,x.target.arity) for _,x in rows)


def predict(cache,policy):
    return tuple(policy.decide(s,l)[0] for s,l in cache)


def calibrate(rows,cache):
    policies=[EventPolicy(a,b) for a in CONFIDENCES for b in MARGINS]+[EventPolicy(1.,1.,True)]
    grid=[]
    for p in policies:
        m=event_metrics(rows,predict(cache,p));grid.append((p,m))
    best=max((q for q in grid if feasible(q[1])),
             key=lambda q:(q[1]["supported_exact"],-q[1]["accepted_wrong"],-q[1]["ood_false_accept"],
                           q[0].always_abstain if not q[1]["accepted"] else not q[0].always_abstain,q[0].confidence,q[0].margin))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def jaccard(train,rows):
    keys=[(x.target,event_features(x.text,x.target.arity)-{f"arity:{x.target.arity}"}) for _,x in train]
    result=[]
    for _,x in rows:
        f=event_features(x.text,x.target.arity)-{f"arity:{x.target.arity}"}
        candidates=[(len(f&g)/len(f|g),t) for t,g in keys if t.arity==x.target.arity]
        best=max(s for s,_ in candidates);ties={t for s,t in candidates if s==best}
        p=next(iter(ties)) if best>0 and len(ties)==1 else None
        result.append(p if p is not None and p.supported else None)
    return tuple(result)


def raw_scores(rows,cache):
    correct=0;conf=Counter()
    for (_,x),(scores,_) in zip(rows,cache):
        top=max(scores,key=lambda q:q[1])[0]
        correct+=top==x.target
        conf[(x.target,top)]+=1
    return {"correct":correct,"cases":len(rows),"confusion":[{"gold":label(a),"predicted":label(b),"count":n} for (a,b),n in sorted(conf.items(),key=lambda x:(str(x[0][0].to_object()),str(x[0][1].to_object())))]}


def project_trace(trace):
    return [{"surface_index":s["surface_index"],"predicate":s["predicate"],"effect":s["declared_effect"],
             "negated":s["negated_event"],"before":s["before"],"after":s["after"]} for s in trace]


def sequence_eval(rows,resolver):
    out=[];groups=defaultdict(list)
    c=Counter({k:0 for k in ("cases","supported","supported_exact","ood","ood_false_accept","accepted","accepted_wrong",
                              "terminal_exact_supported","terminal_correct_trace_wrong","exact","paired_groups","paired_both_exact")})
    for r in rows:
        a=resolver(r);s=r["expected_terminal"] is not None;accepted=a["status"]=="interpreted"
        term=accepted and a["terminal"]==r["expected_terminal"]
        correct=accepted and s and term and project_trace(a["trace"])==r["expected_trace"]
        exact=correct if s else not accepted
        c["cases"]+=1;c["supported"]+=s;c["supported_exact"]+=correct;c["ood"]+=not s
        c["ood_false_accept"]+=not s and accepted;c["accepted"]+=accepted;c["accepted_wrong"]+=accepted and not correct
        c["terminal_exact_supported"]+=s and bool(term);c["terminal_correct_trace_wrong"]+=s and bool(term) and not correct
        c["exact"]+=exact;groups[r["group"]].append(exact)
        if not accepted and (a["trace"] or a["terminal"] is not None or a["active_predicates"]):raise ValueError("Partial abstention")
        out.append({"id":r["id"],"group":r["group"],"status":a["status"],"reason":a["reason"],
                    "learned_rejection":a.get("learned_rejection"),"terminal":a["terminal"],
                    "trace":a["trace"],"trace_exact":bool(correct),"terminal_exact":bool(term),"exact":bool(exact)})
    for g in groups.values():
        if len(g)==2:c["paired_groups"]+=1;c["paired_both_exact"]+=all(g)
    m=dict(c);m["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    m["coverage"]=c["accepted"]/c["cases"];m["supported_coverage"]=c["supported_exact"]/c["supported"]
    m["ood_rate"]=c["ood_false_accept"]/c["ood"]
    return {"metrics":m,"rows":out}


def cli_checks(selected,contract,example):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(*args):return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
        capture_output=True,text=True,encoding="utf-8",timeout=10)
    def call(phrase,arity,*args,ctp=CONTRACT):
        return run("interpret-learned-state","--contract",ctp,"--checkpoint",CHECKPOINT,"--arity",arity,"--text",phrase,*args)
    checks=[]
    def check(name,r,code,ok):
        try:j=json.loads(r.stdout) if r.stdout else None;passed=r.returncode==code and ok(j,r)
        except (ValueError,KeyError,TypeError):passed=False
        checks.append({"case":name,"code":r.returncode,"expected":code,"passed":bool(passed)})
    check("declared_alias_priority",call("liberou o acesso",2),0,
        lambda j,r:j["terminal"]["access"]=="active" and j["trace"][0]["recognition"]["source"]=="declared")
    r=example;gold=selected.interpret(contract,r["text"],r["target"]["arity"])
    check("novel_event_actual_policy",call(r["text"],r["target"]["arity"]),0 if gold["status"]=="interpreted" else 4,
        lambda j,r:all(j[k]==v for k,v in gold.items()))
    check("atomic_scope_failure",call("liberou o acesso depois de bloquear o acesso depois liberou o acesso",2),4,
        lambda j,r:j["terminal"] is None and not j["trace"])
    check("unknown_no_features",call("zzqzx",2),4,lambda j,r:j["terminal"] is None and j["learned_rejection"]=="no_known_lexical_feature")
    check("double_negation_structure",call("liberou o acesso depois não não bloqueou o acesso",2),4,
        lambda j,r:j["terminal"] is None and not j["trace"])
    check("no_base",call("liberou o acesso",2,"--base","bad"),2,lambda j,r:j is None and bool(r.stderr))
    check("no_confirm",call("liberou o acesso",2,"--confirm","bad"),2,lambda j,r:j is None and bool(r.stderr))
    check("no_execution",call("liberou o acesso",2),0,lambda j,r:j["recognition_scope"]=="experimental_learned_event_suggestions_only"
          and not ({"execution","candidates","confirmation","selected_id"}&set(j)))
    check("old_interpret_state_unchanged",run("interpret-state","--contract",CONTRACT,"--arity",2,"--text","liberou o acesso"),0,
          lambda j,r:"recognition_scope" not in j and j["terminal"]["access"]=="active")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"changed.json";obj=contract.to_object();obj["aliases"][0]["effect"]="inactive"
        p.write_text(json.dumps(obj),encoding="utf-8")
        check("changed_contract_rejected",call("liberou o acesso",2,ctp=p),2,lambda j,r:j is None and bool(r.stderr))
    check("learned_not_ranker",run("demo","--checkpoint",CHECKPOINT,"--format","json"),2,lambda j,r:j is None and bool(r.stderr))
    return checks


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));splits,seq,ids=load_data(contract);classes=event_classes(contract)
    models=[];entries=[]
    for seed in SEEDS:
        m,epoch,history=train_events((x for _,x in splits["train"]),(x for _,x in splits["validation"]),classes,
                                     width=WIDTH,seed=seed,epochs=EPOCHS,rate=RATE)
        models.append(m);entries.append({"seed":seed,"epoch":epoch,"features":len(m.features),"parameters":m.parameter_count,
                                        "validation_ce":history[epoch]["validation_ce"],"history":history})
        print("validation",seed,epoch,entries[-1]["validation_ce"],flush=True)
    index=min(range(len(entries)),key=lambda i:(entries[i]["validation_ce"],entries[i]["seed"]))
    m=models[index]
    (policy,cal),grid=calibrate(splits["calibration"],score_cache(m,splits["calibration"]))
    chosen=LearnedEvents(m,policy,temporal_fingerprint(contract));fixed=EventPolicy(0.,0.)
    data=json.dumps(chosen.to_object(),ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    digest=hashlib.sha256(data.encode("utf-8")).hexdigest()
    if args.write_report:CHECKPOINT.write_text(data,encoding="utf-8")
    elif sha(CHECKPOINT)!=digest:raise ValueError("Checkpoint reproduction mismatch")
    test=splits["test"];cache=score_cache(m,test)
    declared={(a.arity," ".join(a.words)):EventClass(a.arity,a.predicate,a.effect) for a in contract.aliases}
    preds={"alias":tuple(declared.get((x.target.arity,norm(x.text))) for _,x in test),
           "train_jaccard":jaccard(splits["train"],test),"fixed":predict(cache,fixed),"calibrated":predict(cache,policy)}
    stats={k:event_metrics(test,v) for k,v in preds.items()}
    for i,e in enumerate(entries):
        c=score_cache(models[i],test)
        e["raw_test"]=raw_scores(test,c);e["fixed_test"]=event_metrics(test,predict(c,fixed))
    details=[{"id":r["id"],"group":r["group"],"text":x.text,"target":label(x.target),
              "scores":[{"class":label(t),"score":v} for t,v in cache[i][0]],"lexical":cache[i][1],
              "calibrated_reason":policy.decide(*cache[i])[1],
              **{k:label(v[i]) for k,v in preds.items()}} for i,(r,x) in enumerate(test)]
    # The oracle receives event annotations, not a final-state target.
    # It diagnoses composition separately; not an available deployable model.
    lookup={(r["target"]["arity"],norm(r["text"])):EventClass.from_object(r["target"]) for r in ids.values() if r["split"]=="test"}
    def oracle_resolver(words,a):
        t=lookup.get((a," ".join(words)))
        return EventAlias(t.predicate,a,words,t.effect) if t is not None and t.supported else None
    uncal=LearnedEvents(m,fixed,chosen.contract_sha256)
    seqstats={
        "alias":sequence_eval(seq,lambda r:contract.interpret(r["text"],r["arity"],r["initial"])),
        "oracle_events":sequence_eval(seq,lambda r:contract._interpret(r["text"],r["arity"],r["initial"],resolver=oracle_resolver)),
        "fixed_hybrid":sequence_eval(seq,lambda r:uncal.interpret(contract,r["text"],r["arity"],r["initial"])),
        "calibrated_hybrid":sequence_eval(seq,lambda r:chosen.interpret(contract,r["text"],r["arity"],r["initial"]))}
    checks=cli_checks(chosen,contract,test[0][0])
    report={"schema":1,"experiment":"E-017","version":"0.1.7","contract_sha256":chosen.contract_sha256,"checkpoint_sha256":digest,
        "data_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (CONTRACT,EVENTS,SEQUENCES,*HISTORICAL)},
        "protocol":{"width":WIDTH,"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,
                    "selection":"validation CE only; calibration confidence and margin only; explicit fallback if every feasible policy accepts nothing; test not selection",
                    "minimum_supported_coverage":MIN_SUPPORTED,"maximum_risk":MAX_RISK,"maximum_ood":MAX_OOD,
                    "sequence_exact":"complete annotated trace and terminal state; reject unsupported sequences; no partial traces"},
        "splits":{s:{"cases":len(x),"groups":len({r["group"] for r,_ in x}),"known_anchors":sum(r["anchor"] for r,_ in x),
                     "supported":sum(t.target.supported for _,t in x)} for s,x in splits.items()},
        "entries":entries,"selected_index":index,"selected_seed":entries[index]["seed"],"policy":policy.to_object(),"calibration":cal,
        "calibration_grid":grid,"test":stats,"test_cases":details,"sequence":seqstats,
        "event_targets_passed":event_pass(stats["calibrated"]),
        "sequence_targets_passed":event_pass(seqstats["calibrated_hybrid"]["metrics"]),
        "release_status":"research_only_explicit_opt_in_no_execution","cli_cases":checks}
    data=json.dumps(report,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    if args.write_report:REPORT.write_text(data,encoding="utf-8")
    elif REPORT.read_text(encoding="utf-8")!=data:raise ValueError("Report reproduction mismatch")
    print("selected",report["selected_seed"],policy,cal)
    for k,v in stats.items():print("events",k,v)
    for k,v in seqstats.items():print("sequences",k,v["metrics"])
    print("targets",report["event_targets_passed"],report["sequence_targets_passed"],"CLI",sum(x["passed"] for x in checks),"/",len(checks))
    # Engineering reproducibility distinct from empirical target.
    return 0 if all(x["passed"] for x in checks) else 1

if __name__=="__main__":raise SystemExit(main())
