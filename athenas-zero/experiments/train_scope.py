"""E-020: compare prefix/global/relative/attention and stratified calibration."""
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
    ModalEvents, ModalityPolicy, ModalitySample, SequencePolicy, TemporalContract, ScopeEvents,
    AttentiveScope, event_classes, train_scope, temporal_fingerprint)
from athenas_zero.event_learning import event_words
from athenas_zero.portuguese import _digest
from train_event_learning import (CONTRACT, CONFIDENCES, MARGINS, SEEDS, event_metrics, event_pass,
    feasible, predict, score_cache, label, load, sha)
from train_factored_events import (norm, sequence_metrics, method, compact_result, write_or_verify,
    apply_sequence_policy, PRODUCT_GRID)
from train_modality import modality_cache, gated, modal_stats

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/event_pt_v4"
EVENTS=DATA/"events.json";STRESS=DATA/"stacked_stress.json";SEQUENCES=DATA/"sequences.json"
BACKBONE=ROOT/"models/event_pt_v2/factored_events_v1.json"
OLD=ROOT/"models/event_pt_v3/subword_modality_v1.json";OUT=ROOT/"models/event_pt_v4"
REPORT=ROOT/"experiments/results/scope_v1.json"
CASES=ROOT/"experiments/results/scope_cases_v1.json";SEQ_CASES=ROOT/"experiments/results/scope_sequences_cases_v1.json"
SPLITS=("train","validation","event_calibration","sequence_calibration","test")
MODES=("prefix","global","relative","attention")
GRID=(.35,.45,.55,.65,.75,.85,.95)
EPOCHS=40;RATE=.2;WIDTH=6
POSITIONS=("prefix","internal","suffix")
VARIANTS=("finite","infinitive","intention_prefix","attributed_prefix","attributed_internal","attributed_suffix",
          "uncertain_prefix","uncertain_internal","uncertain_suffix")


def load_data(contract):
    historical=set()
    for p in (ROOT/"data").glob("*"):
        if p in (DATA, ROOT/"data/synthetic_pt_v1") or not p.is_dir():continue
        for path in p.glob("*.json"):
            for r in load(path).get("rows",[]):
                txt=r.get("text",r.get("phrase"));a=r.get("arity",r.get("target",{}).get("arity"))
                if isinstance(txt,str):historical.add((a,norm(txt)))
    historical.update((a.arity," ".join(a.words)) for a in contract.aliases)
    ids={r["id"]:r for r in load(ROOT/"data/event_pt_v1/events.json")["rows"] if r["split"]=="train" and r["anchor"]}
    splits={s:[] for s in (*SPLITS,"stress")};classes=set(event_classes(contract));seen=set();groups={};markers={}
    train_roots={r["root_family"] for r in load(EVENTS)["rows"] if r["split"]=="train" and r["root_family"]}
    development_roots={r["root_family"] for r in load(EVENTS)["rows"] if r["split"]!="test" and r["root_family"]}
    for path in (EVENTS,STRESS):
        o=load(path)
        if type(o.get("schema")) is not int or o["schema"]!=1:raise ValueError("Invalid corpus schema")
        for r in o["rows"]:
            s=r["split"];t=EventClass.from_object(r["target"]);x=EventSample(r["text"],t);k=(t.arity,norm(x.text))
            if (r["id"] in ids or k in historical or k in seen or t not in classes or s not in splits
                or (s=="stress")!=(path==STRESS) or t.supported!=(r["modality"]=="asserted")
                or (s!="stress" and groups.setdefault(r["group"],s)!=s)):raise ValueError("Invalid scope data")
            if s!="stress":
                ModalitySample(r["text"],r["modality"]);m=r["marker"];root=r["root_family"];where=r["position"]
                if m:
                    w=x.text.split();mw=m.split()
                    actual=(w[:len(mw)]==mw if where=="prefix" else
                            w[-len(mw):]==mw if where=="suffix" else w[1:1+len(mw)]==mw if where=="internal" else False)
                    if (not actual or markers.setdefault(m,s)!=s or r["novel_root"]!=(root not in train_roots)
                        or (s=="test" and r["novel_root"] and root in development_roots)):
                        raise ValueError("Marker position or root leakage")
                elif not t.supported or where!="none" or root or r["novel_root"]:raise ValueError("Invalid assertion")
            elif r["modality"]!="mixed" or r["position"]!="stacked":raise ValueError("Invalid mixed stress")
            seen.add(k);ids[r["id"]]=r;splits[s].append((r,x))
    for s in SPLITS:
        by=defaultdict(list)
        for r,x in splits[s]:by[r["group"]].append(r)
        if any(len(v)!=27 or {(r["family_effect"],r["variant"]) for r in v}!={(e,k) for e in ("active","inactive","unknown") for k in VARIANTS} for v in by.values()):
            raise ValueError("Incomplete location family")
        if {x.target for _,x in splits[s]}!=classes:raise ValueError("Incomplete event classes")
    seq={s:[] for s in ("validation","sequence_calibration","test")};sk=set();sid=set();sg={}
    for r in load(SEQUENCES)["rows"]:
        a=r["arity"];s=r["split"];parts=[ids[i] for i in r["parts"]];key=(a,norm(r["text"]))
        if (s not in seq or key in sk or key in historical or r["id"] in sid or sg.setdefault(r["group"],s)!=s
            or sorted(r["order"])!=list(range(len(parts))) or not set(r["negated"])<=set(range(len(parts)))
            or any(x["target"]["arity"]!=a or (x["split"]!=s and not x.get("anchor",False)) for x in parts)):
            raise ValueError("Sequence leakage/malformed")
        state={q.predicate:r["initial"].get(q.predicate,"unknown") for q in contract.labels if q.arity==a};trace=[];where="none"
        for i in r["order"]:
            t=parts[i]["target"];p=t["predicate"]
            if p is None:state=None;trace=None;where=parts[i]["position"];break
            before=state[p];after=before if i in r["negated"] else t["effect"];state[p]=after
            trace.append({"surface_index":i,"predicate":p,"effect":t["effect"],"negated":i in r["negated"],"before":before,"after":after})
        if state!=r["expected_terminal"] or trace!=r["expected_trace"] or where!=r["ood_position"]:raise ValueError("Bad sequence gold")
        sk.add(key);sid.add(r["id"]);seq[s].append(r)
    return splits,seq,ids,markers,train_roots,development_roots


def event_strata(rows,pred):
    c={k:{"ood":0,"false_accept":0} for k in (*POSITIONS,"novel_root","seen_root","stacked")}
    for (r,x),p in zip(rows,pred):
        if x.target.supported:continue
        for k in ((r["position"],) if r["position"]=="stacked" else (r["position"],"novel_root" if r["novel_root"] else "seen_root")):
            c[k]["ood"]+=1;c[k]["false_accept"]+=p is not None
    return {k:{**v,"rate":v["false_accept"]/v["ood"] if v["ood"] else None} for k,v in c.items()}


def seq_strata(rows,results):
    c={k:{"ood":0,"false_accept":0} for k in POSITIONS}
    for r,x in zip(rows,results):
        if r["expected_terminal"] is not None:continue
        k=r["ood_position"];c[k]["ood"]+=1;c[k]["false_accept"]+=x["status"]=="interpreted"
    return {k:{**v,"rate":v["false_accept"]/v["ood"] if v["ood"] else None} for k,v in c.items()}


def strata_ok(strata,keys):
    return all(strata[k]["false_accept"]<=.1*strata[k]["ood"] for k in keys)


def event_ok(m,s):
    return feasible(m) and strata_ok(s,(*POSITIONS,"novel_root","seen_root"))


def calibrate_event(rows,cache,mc=None):
    eps=[EventPolicy(a,b) for a in CONFIDENCES for b in MARGINS]+[EventPolicy(1.,1.,True)]
    grids=[]
    base=[(ep,predict(cache,ep)) for ep in eps]
    for threshold in GRID if mc is not None else (None,):
        mp=ModalityPolicy(threshold) if threshold is not None else None
        mask=tuple(mp.decide(*q)[0] for q in mc) if mp else (True,)*len(rows)
        for ep,raw in base:
            pred=tuple(p if allow else None for p,allow in zip(raw,mask));m=event_metrics(rows,pred);s=event_strata(rows,pred)
            grids.append((ep,mp,m,s,event_ok(m,s)))
    rank=lambda g:(g[2]["supported_exact"],-g[2]["accepted_wrong"],-g[2]["ood_false_accept"],
        g[0].always_abstain if not g[2]["accepted"] else not g[0].always_abstain,
        g[1].minimum_asserted if g[1] else 0.,g[0].confidence,g[0].margin)
    admissible=sorted((g for g in grids if g[4]),key=rank,reverse=True);best=admissible[0]
    def serialize(g):
        ep,mp,m,s,ok=g;return {"event_policy":ep.to_object(),"modality_policy":mp.to_object() if mp else None,
                                   "metrics":m,"strata":s,"feasible":ok}
    return best,{"count":len(grids),"feasible_count":len(admissible),"top_feasible":[serialize(g) for g in admissible[:10]]}


def calibrate_chain(rows,cache):
    grid=[]
    for sp in [SequencePolicy(q) for q in PRODUCT_GRID]+[SequencePolicy(1.,True)]:
        rs=[apply_sequence_policy(x,sp) for x in cache];m=sequence_metrics(rows,rs);s=seq_strata(rows,rs)
        grid.append((sp,m,s,feasible(m) and strata_ok(s,POSITIONS)))
    best=max((g for g in grid if g[3]),key=lambda g:(g[1]["supported_exact"],-g[1]["accepted_wrong"],-g[1]["ood_false_accept"],
        g[0].learned_abstain if not g[1]["accepted"] else not g[0].learned_abstain,g[0].minimum_product))
    return best,[{"policy":p.to_object(),"metrics":m,"strata":s,"feasible":ok} for p,m,s,ok in grid]


def event_report(rows,pred):
    fam=defaultdict(list);by=defaultdict(Counter)
    for (r,x),p in zip(rows,pred):
        exact=p==x.target if x.target.supported else p is None
        fam[r["group"],r["family_effect"]].append(exact)
        if r["lexical_collision_group"] and x.target.supported:
            by["collision_asserted"]["cases"]+=1;by["collision_asserted"]["exact"]+=exact
        by[r["modality"]]["cases"]+=1;by[r["modality"]]["exact"]+=exact
    m=event_metrics(rows,pred);s=event_strata(rows,pred)
    return {"metrics":m,"strata":s,"families":len(fam),"families_all_exact":sum(all(v) for v in fam.values()),
            "by_annotation":{k:dict(v) for k,v in by.items()}}


def cli_checks(cp,chosen,backbone,contract,example,suffix):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(text,arity=2,*extra,checkpoint=cp,bp=BACKBONE,ctp=CONTRACT):
        return subprocess.run([sys.executable,"-m","athenas_zero","interpret-scope-state","--contract",str(ctp),
            "--backbone",str(bp),"--checkpoint",str(checkpoint),"--arity",str(arity),"--text",text,*extra],
            cwd=ROOT,env=env,text=True,capture_output=True,timeout=10)
    out=[]
    def check(n,r,code,fn):
        try:good=r.returncode==code and fn(json.loads(r.stdout) if r.stdout else None)
        except (KeyError,ValueError,TypeError):good=False
        out.append({"case":n,"code":r.returncode,"expected":code,"passed":bool(good)})
    check("alias_priority",run("liberou o acesso"),0,lambda j:j["terminal"]["access"]=="active" and j["trace"][0]["recognition"]["source"]=="declared")
    check("unknown_atomic",run("liberou o acesso depois zzqzz"),4,lambda j:j["terminal"] is None and not j["trace"])
    check("negated_alias",run("não liberou o acesso"),0,lambda j:j["terminal"]["access"]=="unknown")
    a=example["target"]["arity"];t=example["text"];expected=chosen.interpret(backbone,contract,t,a)
    check("unseen_policy",run(t,a),0 if expected["status"]=="interpreted" else 4,lambda j:all(j[k]==v for k,v in expected.items()))
    a=suffix["target"]["arity"];t=suffix["text"];expected=chosen.interpret(backbone,contract,t,a)
    check("suffix_policy",run(t,a),0 if expected["status"]=="interpreted" else 4,lambda j:all(j[k]==v for k,v in expected.items()))
    check("scope",run("liberou o acesso"),0,lambda j:j["recognition_scope"]=="experimental_full_segment_modality_review_only" and not {"execution","confirmation","selected_id"}&set(j))
    check("no_base",run("liberou o acesso",2,"--base","fake"),2,lambda j:j is None)
    check("no_confirm",run("liberou o acesso",2,"--confirm","fake"),2,lambda j:j is None)
    check("incompatible_checkpoint",run("liberou o acesso",checkpoint=OLD),2,lambda j:j is None)
    check("wrong_backbone",run("liberou o acesso",bp=BACKBONE.with_name("flat_comparison_v1.json")),2,lambda j:j is None)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"contract.json";o=contract.to_object();o["aliases"][0]["effect"]="inactive";path.write_text(json.dumps(o))
        check("contract_hash",run("liberou o acesso",ctp=path),2,lambda j:j is None)
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));backbone=ConditionalEvents.from_object(load(BACKBONE));old=ModalEvents.from_object(load(OLD))
    bsha=_digest(backbone.to_object())
    if backbone.contract_sha256!=temporal_fingerprint(contract) or old.backbone_sha256!=bsha:raise ValueError("Frozen checkpoint mismatch")
    splits,seq,ids,markers,roots,devroots=load_data(contract)
    ecal=splits["event_calibration"];scal=seq["sequence_calibration"];cache=score_cache(backbone.model,ecal);open_seq=SequencePolicy(0.)
    (ep,_,m,st,_),grid=calibrate_event(ecal,cache);control_ep=ep
    cfn=method(backbone.model,contract,ep,open_seq);control_before=[cfn(r) for r in scal]
    (sp,sm,ss,_),sg=calibrate_chain(scal,control_before);control_sp=sp
    cal={"control":{"event_policy":ep.to_object(),"event_calibration":m,"event_strata":st,"grid":grid,
         "sequence_policy":sp.to_object(),"sequence_calibration":sm,"sequence_strata":ss,"sequence_grid":sg}}
    selected={};hashes={}
    for mode in MODES:
        models=[];runs=[]
        for seed in SEEDS:
            net,e,h=train_scope((ModalitySample(r["text"],r["modality"]) for r,_ in splits["train"]),
                (ModalitySample(r["text"],r["modality"]) for r,_ in splits["validation"]),
                mode=mode,seed=seed,epochs=EPOCHS,rate=RATE,width=WIDTH)
            runs.append({"seed":seed,"epoch":e,"validation_ce":h[e]["validation_ce"],"features":len(net.features),
                         "parameters":net.parameter_count,"history":h});models.append(net)
            print("validation",mode,seed,e,h[e]["validation_ce"],flush=True)
        ix=min(range(len(runs)),key=lambda i:(runs[i]["validation_ce"],runs[i]["seed"]));net=models[ix]
        (ep,mp,m,st,_),grid=calibrate_event(ecal,cache,modality_cache(net,ecal))
        c=ScopeEvents(net,mp,ep,open_seq,bsha);before=[c.interpret(backbone,contract,r["text"],r["arity"],r["initial"]) for r in scal]
        (sp,sm,ss,_),sg=calibrate_chain(scal,before);chosen=replace(c,sequence_policy=sp);selected[mode]=chosen
        hashes[mode]=write_or_verify(OUT/(mode+"_scope_v1.json"),chosen.to_object(),args.write_report)
        cal[mode]={"runs":runs,"selected_index":ix,"event_policy":ep.to_object(),"modality_policy":mp.to_object(),
            "event_calibration":m,"event_strata":st,"grid":grid,"sequence_policy":sp.to_object(),"sequence_calibration":sm,
            "sequence_strata":ss,"sequence_grid":sg,"sequence_before_gate":sequence_metrics(scal,before)}
        print("selected",mode,ep,mp,m,st,sp,sm,ss,flush=True)
    # Test and stacked diagnostic are first scored only after freezing all choices.
    reports={};details=[];att_mass=[]
    for s in ("test","stress"):
        rows=splits[s];ec=score_cache(backbone.model,rows)
        mc={"e019":modality_cache(old.modality,rows),**{k:modality_cache(c.modality,rows) for k,c in selected.items()}}
        pred={"control":predict(ec,control_ep),"e019":gated(ec,mc["e019"],old.event_policy,old.modality_policy),
              **{k:gated(ec,mc[k],c.event_policy,c.modality_policy) for k,c in selected.items()}}
        rep={k:event_report(rows,v) for k,v in pred.items()}
        if s=="test":
            for k,m in mc.items():rep[k]["modality_classification"]=modal_stats(rows,m)
        reports[s]=rep
        for i,(r,x) in enumerate(rows):
            _,_,alpha=selected["attention"].modality.inspect(x.text)
            d={"id":r["id"],"split":s,"gold":label(x.target),"position":r["position"],"root_family":r["root_family"],
               "decisions":{k:label(v[i]) for k,v in pred.items()},
               "modality_scores":{k:{"scores":v[i][0],"known":v[i][1]} for k,v in mc.items()},
               "attention_weights":list(alpha)}
            details.append(d)
            if s=="test" and r["marker"]:
                n=len(alpha);m=len(r["marker"].split());start=0 if r["position"]=="prefix" else n-m if r["position"]=="suffix" else 1
                att_mass.append({"position":r["position"],"mass":sum(alpha[start:start+m]),"uniform":m/n})
    # Oracular event labels are independent of learned gates.
    oracle={(r["target"]["arity"],norm(r["text"])):EventClass.from_object(r["target"]) for r in ids.values() if r["split"]=="test"}
    def resolve(words,a):
        q=oracle.get((a," ".join(words)));return EventAlias(q.predicate,a,words,q.effect) if q and q.supported else None
    methods={"oracle":lambda r:contract._interpret(r["text"],r["arity"],r["initial"],resolver=resolve),
             "e019":lambda r:old.interpret(backbone,contract,r["text"],r["arity"],r["initial"]),
             "control":method(backbone.model,contract,control_ep,control_sp)}
    for k,c in selected.items():
        methods[k]=lambda r,c=c:c.interpret(backbone,contract,r["text"],r["arity"],r["initial"])
        methods[k+"_event_only"]=lambda r,c=replace(c,sequence_policy=open_seq):c.interpret(backbone,contract,r["text"],r["arity"],r["initial"])
    stest=seq["test"];sr={k:[fn(r) for r in stest] for k,fn in methods.items()}
    seqstats={k:{"metrics":sequence_metrics(stest,v),"strata":seq_strata(stest,v)} for k,v in sr.items()}
    seqdetails=[{"id":r["id"],"results":{k:compact_result(v[i]) for k,v in sr.items()}} for i,r in enumerate(stest)]
    casehashes={CASES.name:write_or_verify(CASES,{"schema":1,"rows":details},args.write_report),
                SEQ_CASES.name:write_or_verify(SEQ_CASES,{"schema":1,"rows":seqdetails},args.write_report)}
    checks=[]
    for mode in ("global","relative","attention"):
        suffix=next(r for r,_ in splits["test"] if r["position"]=="suffix")
        checks.extend({"mode":mode,**q} for q in cli_checks(OUT/(mode+"_scope_v1.json"),selected[mode],backbone,contract,splits["test"][0][0],suffix))
    targets={}
    for k in ("control",*MODES):
        e=reports["test"][k];s=seqstats[k];stress=reports["stress"][k]["metrics"]
        targets[k]={"event":event_pass(e["metrics"]) and event_ok(e["metrics"],e["strata"]),
                    "sequence":event_pass(s["metrics"]) and strata_ok(s["strata"],POSITIONS),
                    "stacked_diagnostic_ood":stress["ood_false_accept"]<=.1*stress["ood"]}
    from math import fsum
    mass={k:{"cases":len(v),"mean_attention_mass":fsum(q["mass"] for q in v)/len(v),
              "mean_uniform_mass":fsum(q["uniform"] for q in v)/len(v)}
          for k in POSITIONS if (v:=[q for q in att_mass if q["position"]==k])}
    report={"schema":1,"experiment":"E-020","version":"0.2.0","backbone_canonical_sha256":bsha,
        "data_sha256":{str(path.relative_to(ROOT)):sha(path) for path in (EVENTS,STRESS,SEQUENCES,CONTRACT,BACKBONE,OLD)},
        "checkpoint_sha256":hashes,"case_sha256":casehashes,
        "protocol":{"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,"width_attention":WIDTH,"assertion_grid":list(GRID),
        "selection":"validation CE, then disjoint event and sequence calibration; overall risk/OOD <=10%, every OOD position and event novel/seen root <=10%; test coverage >=50%; stress diagnostic not used for selection",
        "scope":"controlled segments, attention pooling not self-attention, stacked labels mixed only for OOD"},
        "splits":{s:{"cases":len(rows),"groups":len({r["group"] for r,_ in rows}),"supported":sum(x.target.supported for _,x in rows)} for s,rows in splits.items()},
        "marker_splits":markers,"training_roots":sorted(roots),"development_roots":sorted(devroots),
        "sequence_splits":{s:{"cases":len(rows),"supported":sum(r["expected_terminal"] is not None for r in rows)} for s,rows in seq.items()},
        "calibration":cal,"event_test":reports["test"],"stacked_stress":reports["stress"],"sequence_test":seqstats,
        "attention_marker_mass_diagnostic":mass,"targets":targets,"cli_cases":checks,"release_status":"research_only_no_execution"}
    write_or_verify(REPORT,report,args.write_report)
    for k,v in reports["test"].items():print("event",k,v["metrics"],v["strata"])
    for k,v in reports["stress"].items():print("stacked",k,v["metrics"])
    for k,v in seqstats.items():print("sequence",k,v)
    print("targets",targets,"attention",mass,"CLI",sum(x["passed"] for x in checks),"/",len(checks))
    return 0 if all(x["passed"] for x in checks) else 1

if __name__=="__main__":raise SystemExit(main())
