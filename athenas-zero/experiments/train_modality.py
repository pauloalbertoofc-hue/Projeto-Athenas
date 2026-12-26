"""E-019: independent prefix modality review on frozen E-018 event scores."""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from athenas_zero import (ConditionalEvents, EventAlias, EventClass, EventPolicy, EventSample,
    ModalEvents, ModalityPolicy, ModalitySample, SequencePolicy, TemporalContract,
    event_classes, train_modality, temporal_fingerprint)
from athenas_zero.modality import MODALITIES
from athenas_zero.portuguese import _digest
from train_event_learning import (CONTRACT, CONFIDENCES, MARGINS, SEEDS, event_metrics, event_pass,
    feasible, calibrate, predict, score_cache, label, load, sha)
from train_factored_events import (norm, sequence_metrics, calibrate_sequence, method,
    compact_result, write_or_verify)

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/event_pt_v3"
EVENTS=DATA/"events.json";STRESS=DATA/"suffix_stress.json";SEQUENCES=DATA/"sequences.json"
BACKBONE=ROOT/"models/event_pt_v2/factored_events_v1.json"
REPORT=ROOT/"experiments/results/modality_v1.json"
CASES=ROOT/"experiments/results/modality_cases_v1.json"
SEQ_CASES=ROOT/"experiments/results/modality_sequences_cases_v1.json"
OUT=ROOT/"models/event_pt_v3"
SPLITS=("train","validation","event_calibration","sequence_calibration","test")
GRID=(.35,.45,.55,.65,.75,.85,.95)
EPOCHS=60;RATE=.3


def load_data(contract):
    historical=set()
    for name in ("semantic_pt_v1","semantic_pt_v2","semantic_pt_v3","temporal_pt_v1","event_pt_v1","event_pt_v2"):
        for path in (ROOT/"data"/name).glob("*.json"):
            for r in load(path).get("rows",[]):
                text=r.get("text",r.get("phrase"));a=r.get("arity",r.get("target",{}).get("arity"))
                if isinstance(text,str):historical.add((a,norm(text)))
    historical.update((r.arity," ".join(r.words)) for r in contract.aliases)
    ids={r["id"]:r for r in load(ROOT/"data/event_pt_v1/events.json")["rows"] if r["split"]=="train" and r["anchor"]}
    classes=set(event_classes(contract));splits={s:[] for s in (*SPLITS,"stress")};seen=set();groups={};markers={}
    for path in (EVENTS,STRESS):
        obj=load(path)
        if obj.get("schema")!=1:raise ValueError("Invalid corpus schema")
        for r in obj["rows"]:
            t=EventClass.from_object(r["target"]);x=EventSample(r["text"],t);m=ModalitySample(r["text"],r["modality"])
            k=(t.arity,norm(x.text));s=r["split"]
            if (t not in classes or r["id"] in ids or k in seen or k in historical or s not in splits
                or (path==STRESS)!=(s=="stress") or (m.modality=="asserted")!=t.supported
                or (s!="stress" and groups.setdefault(r["group"],s)!=s)):
                raise ValueError("Invalid/overlapping modality data")
            marker=r["marker"]
            if s!="stress" and marker:
                if markers.setdefault(marker,s)!=s or not x.text.startswith(marker+" "):raise ValueError("Marker leakage or prefix mismatch")
            if (m.modality=="asserted")!= (not marker):raise ValueError("Invalid marker annotation")
            if s=="stress" and not x.text.endswith(" "+marker):raise ValueError("Invalid suffix stress")
            ids[r["id"]]=r;seen.add(k);splits[s].append((r,x))
    for s in SPLITS:
        family=defaultdict(list)
        for r,x in splits[s]:family[r["group"]].append(r)
        for rows in family.values():
            if len(rows)!=15 or {(r["family_effect"],r["variant"]) for r in rows}!={(e,v) for e in ("active","inactive","unknown") for v in ("finite","infinitive","intention","attributed","uncertain")}:
                raise ValueError("Incomplete modality family")
        if {x.target for _,x in splits[s]}!=classes:raise ValueError("Missing event class")
    seq={s:[] for s in ("validation","sequence_calibration","test")};seqseen=set();seqids=set();seqgroups={}
    for r in load(SEQUENCES)["rows"]:
        s=r["split"];a=r["arity"];parts=[ids[i] for i in r["parts"]];key=(a,norm(r["text"]))
        if (s not in seq or key in seqseen or key in historical or r["id"] in seqids
            or seqgroups.setdefault(r["group"],s)!=s or sorted(r["order"])!=list(range(len(parts)))
            or not set(r["negated"])<=set(range(len(parts))) or any(x["target"]["arity"]!=a or
                (x["split"]!=s and not x.get("anchor",False)) for x in parts)):raise ValueError("Invalid sequence split")
        state={q.predicate:r["initial"].get(q.predicate,"unknown") for q in contract.labels if q.arity==a};trace=[]
        for i in r["order"]:
            t=parts[i]["target"];p=t["predicate"]
            if p is None:state=None;trace=None;break
            before=state[p];after=before if i in r["negated"] else t["effect"];state[p]=after
            trace.append({"surface_index":i,"predicate":p,"effect":t["effect"],"negated":i in r["negated"],"before":before,"after":after})
        if state!=r["expected_terminal"] or trace!=r["expected_trace"]:raise ValueError("Invalid sequence annotation")
        seqseen.add(key);seqids.add(r["id"]);seq[s].append(r)
    return splits,seq,ids,markers


def modality_cache(net,rows):
    return tuple(net.scores(x.text) for _,x in rows)


def gated(cache,mc,ep,mp):
    return tuple(ep.decide(s,l)[0] if mp.decide(m,k)[0] else None for (s,l),(m,k) in zip(cache,mc))


def joint_calibrate(rows,cache,mc):
    eps=[EventPolicy(a,b) for a in CONFIDENCES for b in MARGINS]+[EventPolicy(1.,1.,True)]
    grid=[]
    base=[(ep,predict(cache,ep)) for ep in eps]
    for threshold in GRID:
        mp=ModalityPolicy(threshold);mask=tuple(mp.decide(m,k)[0] for m,k in mc)
        for ep,pred in base:
            m=event_metrics(rows,tuple(q if ok else None for q,ok in zip(pred,mask)))
            grid.append((ep,mp,m))
    chosen=max((q for q in grid if feasible(q[2])),key=lambda q:(q[2]["supported_exact"],-q[2]["accepted_wrong"],
        -q[2]["ood_false_accept"],q[0].always_abstain if not q[2]["accepted"] else not q[0].always_abstain,
        q[1].minimum_asserted,q[0].confidence,q[0].margin))
    return chosen,[{"event_policy":ep.to_object(),"modality_policy":mp.to_object(),"metrics":m,"feasible":feasible(m)} for ep,mp,m in grid]


def modal_stats(rows,mc):
    counts=Counter();nll=0.
    from math import log
    for (r,x),(scores,known) in zip(rows,mc):
        actual=r["modality"];top=max(MODALITIES,key=lambda k:scores[k])
        counts[actual,top]+=1;nll-=log(scores[actual])
    return {"correct":sum(v for (a,b),v in counts.items() if a==b),"cases":len(rows),
            "ce":nll/len(rows),"confusion":[{"gold":a,"predicted":b,"count":counts[a,b]} for a in MODALITIES for b in MODALITIES]}


def breakdown(rows,pred):
    counts=defaultdict(Counter);families=defaultdict(list);markers=defaultdict(Counter)
    for (r,x),p in zip(rows,pred):
        exact=p==x.target if x.target.supported else p is None
        c=counts[r["modality"]];c["cases"]+=1;c["accepted"]+=p is not None;c["exact"]+=exact
        if r["marker"]:
            c=markers[r["marker"]];c["cases"]+=1;c["false_accept"]+=p is not None
        families[r["group"],r["family_effect"]].append(exact)
    return {"by_modality":{k:dict(v) for k,v in counts.items()},"by_marker":{k:dict(v) for k,v in markers.items()},
            "families":len(families),"all_variants_exact":sum(all(v) for v in families.values())}


def cli_checks(checkpoint,selected,backbone,contract,example):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(text,arity=2,*args,cp=checkpoint,bp=BACKBONE,ctp=CONTRACT):
        return subprocess.run([sys.executable,"-m","athenas_zero","interpret-modal-state","--contract",str(ctp),
            "--backbone",str(bp),"--checkpoint",str(cp),"--arity",str(arity),"--text",text,*args],
            cwd=ROOT,env=env,text=True,capture_output=True,timeout=10)
    out=[]
    def check(name,r,code,fn):
        try:ok=r.returncode==code and fn(json.loads(r.stdout) if r.stdout else None,r)
        except (KeyError,ValueError,TypeError):ok=False
        out.append({"case":name,"code":r.returncode,"expected":code,"passed":bool(ok)})
    check("alias",run("liberou o acesso"),0,lambda j,r:j["terminal"]["access"]=="active" and j["trace"][0]["recognition"]["source"]=="declared")
    check("negated_alias",run("não liberou o acesso"),0,lambda j,r:j["terminal"]["access"]=="unknown")
    check("unknown",run("liberou o acesso depois zzxzz"),4,lambda j,r:j["terminal"] is None and not j["trace"])
    text=example["text"];a=example["target"]["arity"];result=selected.interpret(backbone,contract,text,a)
    check("unseen_policy",run(text,a),0 if result["status"]=="interpreted" else 4,lambda j,r:all(j[k]==v for k,v in result.items()))
    check("no_execution",run("liberou o acesso"),0,lambda j,r:j["recognition_scope"]=="experimental_modality_review_only" and not {"execution","confirmation","selected_id"}&set(j))
    check("no_base",run("liberou o acesso",2,"--base","fake"),2,lambda j,r:j is None)
    check("no_confirm",run("liberou o acesso",2,"--confirm","fake"),2,lambda j,r:j is None)
    check("old_checkpoint",run("liberou o acesso",cp=BACKBONE),2,lambda j,r:j is None)
    check("different_backbone",run("liberou o acesso",bp=BACKBONE.with_name("flat_comparison_v1.json")),2,lambda j,r:j is None)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"contract.json";obj=contract.to_object();obj["aliases"][0]["effect"]="inactive";path.write_text(json.dumps(obj))
        check("changed_contract",run("liberou o acesso",ctp=path),2,lambda j,r:j is None)
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));backbone=ConditionalEvents.from_object(load(BACKBONE))
    if backbone.contract_sha256!=temporal_fingerprint(contract):raise ValueError("Frozen backbone mismatch")
    bsha=_digest(backbone.to_object());splits,seq,ids,markers=load_data(contract)
    cache={"event_calibration":score_cache(backbone.model,splits["event_calibration"])}
    ecal=splits["event_calibration"];seqcal=seq["sequence_calibration"];test=splits["test"];stress=splits["stress"]
    open_seq=SequencePolicy(0.);fixed=EventPolicy(0.,0.)
    (ep,em),grid=calibrate(ecal,cache["event_calibration"])
    control=method(backbone.model,contract,ep,open_seq);control_cal=[control(r) for r in seqcal]
    (sp,sm),sg=calibrate_sequence(seqcal,control_cal)
    selected={};hashes={};stats={"control":{"event_policy":ep.to_object(),"event_calibration":em,"event_grid":grid,
        "sequence_policy":sp.to_object(),"sequence_calibration":sm,"sequence_grid":sg,
        "sequence_calibration_before_gate":sequence_metrics(seqcal,control_cal)}}
    control_ep,control_sp=ep,sp
    for mode in ("word","subword"):
        models=[];runs=[]
        for seed in SEEDS:
            net,e,h=train_modality((ModalitySample(r["text"],r["modality"]) for r,_ in splits["train"]),
                (ModalitySample(r["text"],r["modality"]) for r,_ in splits["validation"]),mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            models.append(net);runs.append({"seed":seed,"epoch":e,"validation_ce":h[e]["validation_ce"],
                "features":len(net.features),"parameters":net.parameter_count,"history":h})
            print("validation",mode,seed,e,h[e]["validation_ce"],flush=True)
        idx=min(range(len(runs)),key=lambda i:(runs[i]["validation_ce"],runs[i]["seed"]));net=models[idx]
        mc=modality_cache(net,ecal)
        (ep,mp,em),grid=joint_calibrate(ecal,cache["event_calibration"],mc)
        c=ModalEvents(net,mp,ep,open_seq,bsha)
        before=[c.interpret(backbone,contract,r["text"],r["arity"],r["initial"]) for r in seqcal]
        (sp,sm),sg=calibrate_sequence(seqcal,before)
        chosen=replace(c,sequence_policy=sp);selected[mode]=chosen
        cp=OUT/(mode+"_modality_v1.json");hashes[mode]=write_or_verify(cp,chosen.to_object(),args.write_report)
        # Full calibration grid in report is compacted to feasible counts +
        # selected configuration and top 10 by coverage. Exact grid reproducible.
        top=sorted((g for g in grid if g["feasible"]),key=lambda g:(-g["metrics"]["supported_exact"],g["metrics"]["accepted_wrong"],
            -g["modality_policy"]["minimum_asserted"]))[:10]
        stats[mode]={"runs":runs,"selected_index":idx,"event_policy":ep.to_object(),"modality_policy":mp.to_object(),
            "event_calibration":em,"event_grid_count":len(grid),"event_grid_feasible":sum(g["feasible"] for g in grid),
            "event_grid_top_feasible":top,"sequence_policy":sp.to_object(),"sequence_calibration":sm,"sequence_grid":sg,
            "sequence_calibration_before_gate":sequence_metrics(seqcal,before)}
        print("selected",mode,ep,mp,em,sp,sm,flush=True)
    # All choices are fixed above. Only now score test, including suffix stress.
    cache.update({s:score_cache(backbone.model,splits[s]) for s in ("test","stress")})
    prediction={};mcs={};eventreport={};stressreport={}
    for s,rows in (("test",test),("stress",stress)):
        pred={"e018_event_policy":predict(cache[s],backbone.event_policy),"control":predict(cache[s],control_ep)}
        mcs[s]={}
        for mode,c in selected.items():
            mc=modality_cache(c.modality,rows);mcs[s][mode]=mc
            pred[mode]=gated(cache[s],mc,c.event_policy,c.modality_policy)
        prediction[s]=pred
        report={k:{"metrics":event_metrics(rows,v),"breakdown":breakdown(rows,v)} for k,v in pred.items()}
        for mode,mc in mcs[s].items():report[mode]["modality_classification"]=modal_stats(rows,mc)
        if s=="test":eventreport=report
        else:stressreport=report
    oracle={(r["target"]["arity"],norm(r["text"])):EventClass.from_object(r["target"]) for r in ids.values() if r["split"]=="test"}
    def resolve(words,a):
        t=oracle.get((a," ".join(words)))
        return EventAlias(t.predicate,a,words,t.effect) if t and t.supported else None
    methods={"oracle":lambda r:contract._interpret(r["text"],r["arity"],r["initial"],resolver=resolve),
        "e018_published":method(backbone.model,contract,backbone.event_policy,backbone.sequence_policy),
        "control_event_only":method(backbone.model,contract,control_ep,open_seq),
        "control":method(backbone.model,contract,control_ep,control_sp)}
    for mode,c in selected.items():
        methods[mode+"_event_only"]=lambda r,c=replace(c,sequence_policy=open_seq):c.interpret(backbone,contract,r["text"],r["arity"],r["initial"])
        methods[mode]=lambda r,c=c:c.interpret(backbone,contract,r["text"],r["arity"],r["initial"])
    seqtest=seq["test"];seq_results={k:[fn(r) for r in seqtest] for k,fn in methods.items()}
    seqreport={k:sequence_metrics(seqtest,v) for k,v in seq_results.items()}
    details=[]
    for s,rows in (("test",test),("stress",stress)):
        for i,(r,x) in enumerate(rows):
            details.append({"id":r["id"],"split":s,"gold":label(x.target),"modality":r["modality"],
                "decision":{k:label(v[i]) for k,v in prediction[s].items()},
                "modality_scores":{k:{"scores":v[i][0],"known":v[i][1]} for k,v in mcs[s].items()},
                "event_scores":[{"class":label(t),"score":p} for t,p in cache[s][i][0]]})
    seqdetails=[{"id":r["id"],"results":{k:compact_result(v[i]) for k,v in seq_results.items()}} for i,r in enumerate(seqtest)]
    case_hashes={CASES.name:write_or_verify(CASES,{"schema":1,"rows":details},args.write_report),
        SEQ_CASES.name:write_or_verify(SEQ_CASES,{"schema":1,"rows":seqdetails},args.write_report)}
    checks=cli_checks(OUT/"subword_modality_v1.json",selected["subword"],backbone,contract,test[0][0])
    report={"schema":1,"experiment":"E-019","version":"0.1.9","backbone_canonical_sha256":bsha,
        "data_sha256":{str(path.relative_to(ROOT)):sha(path) for path in (EVENTS,STRESS,SEQUENCES,CONTRACT,BACKBONE)},
        "checkpoint_sha256":hashes,"case_sha256":case_hashes,
        "protocol":{"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,"assertion_grid":list(GRID),
        "selection":"zero-init sparse softmax; best epoch and seed by validation CE; joint event calibration, separate sequence calibration; frozen E018 backbone; no test tuning",
        "criteria":{"minimum_supported_exact":.5,"maximum_risk":.1,"maximum_ood":.1},"scope":"controlled grammar; bare infinitives eligible; no claim of fact; suffix stress separate"},
        "splits":{s:{"cases":len(rows),"groups":len({r["group"] for r,_ in rows}),"supported":sum(x.target.supported for _,x in rows)} for s,rows in splits.items()},
        "marker_splits":markers,"sequence_splits":{s:{"cases":len(rows),"supported":sum(r["expected_terminal"] is not None for r in rows)} for s,rows in seq.items()},
        "calibration":stats,"event_test":eventreport,"suffix_stress":stressreport,"sequence_test":seqreport,
        "targets":{k:{"events":event_pass(eventreport[k]["metrics"]),"sequences":event_pass(seqreport[k])} for k in ("control","word","subword")},
        "cli_cases":checks,"release_status":"research_only_opt_in_no_execution"}
    write_or_verify(REPORT,report,args.write_report)
    for k,v in eventreport.items():print("event",k,v["metrics"])
    for k,v in stressreport.items():print("suffix",k,v["metrics"])
    for k,v in seqreport.items():print("sequence",k,v)
    print("targets",report["targets"],"CLI",sum(x["passed"] for x in checks),"/",len(checks))
    return 0 if all(x["passed"] for x in checks) else 1

if __name__=="__main__":raise SystemExit(main())
