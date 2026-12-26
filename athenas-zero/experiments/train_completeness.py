"""E-025: compare ordinary-only and counterfactual exact-set guard training."""
from __future__ import annotations
import argparse,json,os,subprocess,sys
from collections import Counter
from pathlib import Path
from athenas_zero import OperatorGrammar,TemporalContract,ContextProposer,StructuredProposer
from athenas_zero.implicit_scope import declared_roles
from athenas_zero.portuguese import _digest
from athenas_zero.structured_scope import subset_options,target_index
from athenas_zero.completeness import (GuardSample,GuardPolicy,CompletenessGuard,train_guard,guard_features,upstream,guarded_result)
from train_factored_events import write_or_verify
from train_structured_scope import plus_metrics,load,ROOT,GRAMMAR,CONTRACT,GENERATOR
from train_implicit_scope import feasible
import train_structured_scope as corpus_loader

DATA=ROOT/"data/completeness_pt_v1/sentences.json"
REVIEWER=ROOT/"models/structured_scope_pt_v1/additive_review_v1.json"
OUT=ROOT/"models/completeness_pt_v1";REPORT=ROOT/"experiments/results/completeness_v1.json";CASES=ROOT/"experiments/results/completeness_cases_v1.json"
SEEDS=(17,29);EPOCHS=40;RATE=.6
THRESHOLDS=(.3,.4,.5,.6,.7,.8,.85,.9,.95,.98,.99)


def load_rows():
    # Reuse precisely the E-024 independent chart and split validation, not its data.
    old=corpus_loader.DATA
    try:
        corpus_loader.DATA=DATA
        return corpus_loader.load_rows()
    finally:corpus_loader.DATA=old


def group_subset(env,groups):
    trees=tuple(t for t in env["trees"] if any(t.signature==z.signature for _,rs in groups for z in rs))
    return {**env,"trees":trees,"groups":tuple(groups)}


def variants(t,gold,env,opt,p,i,reviewer):
    """Offline interventions only, group closed, no intervention label in features."""
    if env is None or not env["groups"]:return []
    gset=set(gold);groups=env["groups"];seen=set();out=[]
    def add(kind,visible,o,pr,j):
        if not j:return
        key=(tuple(g[0] for g in visible["groups"]),o[j][0])
        if key in seen and kind!="ordinary":return
        if kind!="ordinary":seen.add(key)
        out.append({"kind":kind,"keys":guard_features(t,env,visible,o,pr,j,reviewer.policy),
             "candidate":o[j][0],"label":int(set(o[j][0])==gset),
             "upstream_would_accept":reviewer.policy.decide(pr)==j})
    def choose(env,o,p,gs):
        s={z.signature for _,ts in gs for z in ts}
        return target_index(o,s)
    if i:add("ordinary",env,opt,p,i)
    exact=target_index(opt,gold)
    if exact:
        wanted=[g for g in groups if all(z.signature in gset for z in g[1])]
        unwanted=[g for g in groups if g not in wanted]
        add("complete",env,opt,p,exact)
        for g in wanted:
            if len(wanted)>1:add("omitted",env,opt,p,choose(env,opt,p,[z for z in wanted if z!=g]))
            reduced=group_subset(env,[z for z in groups if z!=g])
            o=subset_options(t,reduced,reviewer.model.mode);pr=reviewer.model.scores(o)
            if len(o)>1:add("gold_removed",reduced,o,pr,max(range(1,len(o)),key=lambda j:pr[j]))
        for g in unwanted:
            add("added",env,opt,p,choose(env,opt,p,wanted+[g]))
            add("substituted",env,opt,p,choose(env,opt,p,[g]))
            reduced=group_subset(env,[z for z in groups if z!=g]);o=subset_options(t,reduced,reviewer.model.mode);pr=reviewer.model.scores(o)
            add("irrelevant_removed",reduced,o,pr,target_index(o,gold))
    else:
        add("unsupported" if gold else "ood_competing",env,opt,p,max(range(1,len(opt)),key=lambda j:p[j]))
    return out


def prepare(rows,decl,gen,reviewer):
    out=[]
    for r,t,g in rows:
        res,e,o,p,i=upstream(t,decl,gen,reviewer)
        out.append((res,e,o,p,i,variants(t,r["gold"],e,o,p,i,reviewer)))
    return out


def examples(prep,mode):
    out=[];counts=Counter()
    for *_,vs in prep:
        selected=[v for v in vs if v["kind"]=="ordinary" or mode=="competitive"]
        for v in selected:
            out.append(GuardSample(v["keys"],v["label"],1/len(selected)))
            counts[v["kind"]]+=1;counts["positive" if v["label"] else "negative"]+=1
        counts["source_sentences"]+=bool(selected)
    return out,dict(counts)


def evaluate(rows,prep,model,policy,reviewer):
    natural=[];stress=Counter();types={}
    for (_,t,_),(res,e,o,p,i,vs) in zip(rows,prep):
        natural.append(res if model is None else guarded_result(t,res,e,o,p,i,reviewer,model,policy))
        for v in vs:
            if v["kind"]=="ordinary":continue
            accept=(v["upstream_would_accept"] if model is None else policy.accepts(model.score(v["keys"])))
            for c in (stress,types.setdefault(v["kind"],Counter())):
                lab="positive" if v["label"] else "negative"
                c[lab]+=1;c[lab+"_accepted"]+=accept
    def summary(c):
        m={k:c[k] for k in ("positive","negative","positive_accepted","negative_accepted")}
        m["positive_rate"]=m["positive_accepted"]/m["positive"] if m["positive"] else None
        m["negative_rate"]=m["negative_accepted"]/m["negative"] if m["negative"] else None
        return m
    return {"natural":plus_metrics(rows,natural),"stress":summary(stress),"stress_types":{k:summary(v) for k,v in sorted(types.items())}},natural


def passes(m):
    s=m["stress"]
    return feasible(m["natural"]) and s["negative"]>0 and s["negative_rate"]<=.1


def cli_checks(path,rows,results):
    env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));picks={}
    for (r,t,_),o in zip(rows,results):picks.setdefault((o["status"],o["source"],o["reason"]), (r,o))
    ans=[]
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","guard-scope-set","--grammar",str(GRAMMAR),"--contract",str(CONTRACT),
            "--generator",str(GENERATOR),"--reviewer",str(REVIEWER),"--checkpoint",str(path),"--text",r["text"]],env=env,capture_output=True,text=True)
        actual=json.loads(p.stdout) if p.stdout else {}
        ans.append({"id":r["id"],"pass":p.returncode==(0 if o["status"]=="proposed" else 4) and
            all(actual.get(k)==v for k,v in o.items()) and not {"state","initial","terminal","trace"}&set(actual)})
    return ans


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");a=ap.parse_args()
    gram=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(gram,contract)
    gen=ContextProposer.from_object(load(GENERATOR));rev=StructuredProposer.from_object(load(REVIEWER));gh,rh,grh=map(_digest,(gen.to_object(),rev.to_object(),gram.to_object()))
    if rev.generator_sha256!=gh or rev.grammar_sha256!=grh or rev.model.mode!="additive" or rev.policy.declared_only:raise ValueError("Expected frozen E-024 additive reviewer")
    data=load_rows();dev={s:prepare(data[s],decl,gen,rev) for s in ("train","validation","calibration")}
    report={"schema":1,"experiment":"E-025","corpus_sha256":_digest(load(DATA)),"generator_sha256":gh,"reviewer_sha256":rh,
        "splits":{s:len(v) for s,v in data.items()},"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,
        "target":{"natural_risk_max":.1,"natural_ood_max":.1,"false_unique_max":.1,"stress_negative_accept_max":.1,
                  "natural_coverage_min":.5,"stress_positive_accept_min":.5},"models":{}}
    chosen={}
    for mode in ("natural","competitive"):
        tr,tc=examples(dev["train"],mode);va,vc=examples(dev["validation"],mode)
        print(mode,tc,vc,flush=True);trials=[];choices=[]
        for seed in SEEDS:
            m,ep,h=train_guard(tr,va,mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            ce=h[ep]["validation_bce"];choices.append((ce,seed,m,ep));trials.append({"seed":seed,"epoch":ep,"history":list(h)})
        ce,seed,m,ep=min(choices,key=lambda x:x[:2]);grid=[]
        for policy in [GuardPolicy(x) for x in THRESHOLDS]+[GuardPolicy(1.,True)]:
            met,_=evaluate(data["calibration"],dev["calibration"],m,policy,rev)
            grid.append((policy,met))
        policy,met=max((q for q in grid if passes(q[1])),key=lambda q:(q[1]["natural"]["supported_exact"],q[1]["stress"]["positive_accepted"],-q[1]["stress"]["negative_accepted"],q[0].threshold))
        ck=CompletenessGuard(m,policy,gh,rh,grh);path=OUT/(mode+"_guard_v1.json");sha=write_or_verify(path,ck.to_object(),a.write_report)
        diag=max(grid,key=lambda q:(q[1]["natural"]["supported_exact"],-q[1]["natural"]["wrong_set"],q[1]["stress"]["positive_accepted"]))
        chosen[mode]=(ck,path,diag[0])
        report["models"][mode]={"seed":seed,"epoch":ep,"parameters":len(m.w)+1,"trials":trials,"train":tc,"validation":vc,"policy":policy.to_object(),
            "calibration":met,"grid":[{"policy":x.to_object(),"metrics":y,"feasible":passes(y)} for x,y in grid],"sha256":sha,
            "coverage_diagnostic":{"policy":diag[0].to_object(),"calibration":diag[1]}}
        print(mode,"calibration selected",policy,met["natural"],met["stress"],flush=True)
    # Test accessed only after model and threshold selection.
    test=data["test"];tp=prepare(test,decl,gen,rev)
    report["baseline"],base=evaluate(test,tp,None,None,rev)
    outputs={"E024":base}
    for mode,(ck,path,diag) in chosen.items():
        met,res=evaluate(test,tp,ck.model,ck.policy,rev);outputs[mode]=res;checks=cli_checks(path,test,res)
        if not all(q["pass"] for q in checks):raise ValueError("CLI mismatch")
        entry=report["models"][mode];entry.update(test=met,cli=checks,target_pass=passes(met) and met["natural"]["supported_coverage"]>=.5
            and (met["stress"]["positive_rate"] or 0)>=.5)
        entry["coverage_diagnostic"]["test"]=evaluate(test,tp,ck.model,diag,rev)[0]
        print(mode,"test",met["natural"],met["stress"],"target",entry["target_pass"],"CLI",len(checks),flush=True)
    cases={"schema":1,"experiment":"E-025","rows":[]}
    for j,((r,t,g),(*_,vs)) in enumerate(zip(test,tp)):
        cases["rows"].append({"id":r["id"],"text":r["text"],"gold":r["gold"],"topology":r["topology"],
            "natural":{k:{x:v[j].get(x) for x in ("status","reason","signatures","guard_score")} for k,v in outputs.items()},
            "stress":[{"kind":v["kind"],"candidate":list(v["candidate"]),"label":v["label"],"upstream_would_accept":v["upstream_would_accept"],
                "scores":{k:ck.model.score(v["keys"]) for k,(ck,path,d) in chosen.items()}} for v in vs if v["kind"]!="ordinary"]})
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print("baseline",report["baseline"],flush=True)
if __name__=="__main__":main()
