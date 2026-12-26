"""E-023: contextual spans, lexical lattice, fixed-calibration comparisons."""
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
    ContextSample, LatticePolicy, ContextProposer, train_context, flat_tokens)
from athenas_zero.implicit_scope import (ROLES, CONNECTORS, MAX_SPAN, chart_result, declared_roles, span_cache, select_roles, valid_role)
from athenas_zero.context_scope import context_cache, lattice_roles, lattice_result
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
from train_implicit_scope import metrics, feasible

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/context_scope_pt_v1/sentences.json"
GRAMMAR=ROOT/"examples/operators/grammar.json";CONTRACT=ROOT/"examples/temporal/contract.json"
FROZEN=ROOT/"models/implicit_pt_v1/subword_spans_v1.json"
OUT=ROOT/"models/context_scope_pt_v1";REPORT=ROOT/"experiments/results/context_scope_v1.json";CASES=ROOT/"experiments/results/context_scope_cases_v1.json"
SEEDS=(17,29);EPOCHS=12;RATE=.2


def load(path):return json.loads(path.read_text(encoding="utf-8"))


def load_rows():
    groups={k:[] for k in ("train","validation","calibration","test")};seen=set();ids=set();owners={};lex={}
    for r in load(DATA)["rows"]:
        s=r["split"];t=flat_tokens(r["text"])
        if t in seen or r["id"] in ids or owners.setdefault(r["group"],s)!=s:raise ValueError("Sentence/group leakage")
        if r["topology"]=="novel" and s!="test":raise ValueError("Topology leakage")
        seen.add(t);ids.add(r["id"]);roles={}
        for i,j,k in r["roles"]:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or any(w in CONNECTORS for w in t[i:j]) or not valid_role(t[i:j],k):raise ValueError("Invalid gold role")
            roles.setdefault((i,j),set()).add(k)
            if not r["declared_control"] and lex.setdefault(t[i:j],s)!=s:raise ValueError("Lexical form leakage")
        gold={ij:tuple(k for k in ROLES if k in rs) for ij,rs in roles.items()}
        if chart_result(t,gold)["signatures"]!=r["gold"]:raise ValueError("Chart disagrees with authored sets "+r["id"])
        groups[s].append((r,t,gold))
    return groups


def samples(rows,*,train=False):
    positive=[];negative=[]
    for _,t,g in rows:
        for i in range(len(t)):
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                if t[j-1] in CONNECTORS:break
                roles=g.get((i,j),("reject",));s=ContextSample(t,i,j,roles)
                (negative if roles==("reject",) else positive).append(s)
    # Fixed random sample of reject OCCURRENCES, not test-tuned, and all
    # positive occurrences. Multi-role target is uniform over annotated roles.
    use=Random(17).sample(negative,min(len(negative),2*len(positive))) if train else negative
    counts=Counter(k for s in positive for k in s.roles)
    return positive+use,{"positive_occurrences":len(positive),"reject_occurrences":len(negative),
        "used_reject":len(use),"positive_role_counts":dict(sorted(counts.items())),"multi_target_occurrences":sum(len(s.roles)>1 for s in positive)}


def cache(rows,decl,model=None):return [context_cache(t,decl,model) for _,t,_ in rows]
def infer(rows,c,p):return [lattice_result(t,lattice_roles(t,q,p)) for (_,t,_),q in zip(rows,c)]


def extra_metrics(rows,results):
    m=metrics(rows,results)
    valid=[(r,o) for (r,t,g),o in zip(rows,results) if r["gold"]]
    m.update(gold_included=sum(set(r["gold"])<=set(o["signatures"]) for r,o in valid),
             any_multi_role=sum(bool(o.get("multi_role_spans")) for o in results),
             multi_role_span_total=sum(len(o.get("multi_role_spans",[])) for o in results))
    return m


def calibrate(rows,c,multiple):
    policies=[LatticePolicy(p,g,r,multiple) for p in (.12,.2,.3,.4,.5,.65,.8)
              for g in ((.05,.2,.4,.65) if multiple else (0.,)) for r in (0.,.1)]
    policies.append(LatticePolicy(1.,0.,1.,multiple,True))
    grid=[]
    for p in policies:
        met=extra_metrics(rows,infer(rows,c,p));grid.append((p,met))
    best=max((x for x in grid if feasible(x[1])),key=lambda x:(x[1]["supported_exact"],-x[1]["wrong_set"],
        -x[1]["ambiguous_to_unique"],-x[1]["ood_accept"],x[0].declared_only,x[0].minimum,-x[0].relative_gap,x[0].reject_margin))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def lexical(rows,c,p):
    counts={k:Counter({"gold":0,"predicted":0,"matched":0}) for k in ROLES[:-1]}
    spans=Counter({"gold":0,"predicted":0,"matched":0,"multi_gold":0,"multi_gold_complete":0})
    for (r,t,g),q in zip(rows,c):
        pred=lattice_roles(t,q,p)
        spans["gold"]+=len(g);spans["predicted"]+=len(pred);spans["matched"]+=len(set(g)&set(pred))
        for ij,rs in g.items():
            if len(rs)>1:
                spans["multi_gold"]+=1;spans["multi_gold_complete"]+=set(rs)<=set(pred.get(ij,()))
        for k,ct in counts.items():
            gs={ij for ij,rs in g.items() if k in rs};ps={ij for ij,rs in pred.items() if k in rs}
            ct["gold"]+=len(gs);ct["predicted"]+=len(ps);ct["matched"]+=len(gs&ps)
    return {"roles":{k:dict(ct) for k,ct in counts.items()},"spans":dict(spans)}


def subgroup(rows,results):
    out={}
    for key in ("shared","lexical","dual_role","novel","control"):
        ii=[i for i,(r,t,g) in enumerate(rows) if r["topology"]==key]
        if ii:out[key]=extra_metrics([rows[i] for i in ii],[results[i] for i in ii])
    return out


def diagnostics(rows,c,p):
    boundary=[];role=[]
    for (r,t,g),q in zip(rows,c):
        pred=lattice_roles(t,q,p)
        # Optimistic interventions only: removing extra boundaries or
        # replacing roles on the predicted/annotated boundary intersection.
        boundary.append(lattice_result(t,{ij:rs for ij,rs in pred.items() if ij in g}))
        role.append(lattice_result(t,{ij:g[ij] for ij in pred if ij in g}))
    return {"remove_non_gold_boundaries":extra_metrics(rows,boundary),
            "oracle_roles_on_recovered_gold_boundaries":extra_metrics(rows,role)}


def cli_checks(path,rows,expected):
    env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));picks={}
    for (r,t,_),o in zip(rows,expected):
        picks.setdefault((o["status"],bool(o["multi_role_spans"]),r["declared_control"]),(r,o))
    out=[]
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","propose-context-tree","--grammar",str(GRAMMAR),
            "--contract",str(CONTRACT),"--checkpoint",str(path),"--text",r["text"]],env=env,capture_output=True,text=True)
        j=json.loads(p.stdout) if p.stdout else {}
        ok=p.returncode==(0 if o["status"]=="proposed" else 4) and all(j.get(k)==v for k,v in o.items()) and not ({"initial","state","terminal","trace"}&set(j))
        out.append({"id":r["id"],"pass":ok})
    return out


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");args=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract)
    data=load_rows();train,ts=samples(data["train"],train=True);val,vs=samples(data["validation"])
    print("samples",ts,vs,flush=True)
    test=data["test"];cal=data["calibration"];frozen=ImplicitProposer.from_object(load(FROZEN))
    if frozen.grammar_sha256!=_digest(grammar.to_object()):raise ValueError("Frozen mismatch")
    results={"oracle":[lattice_result(t,g) for _,t,g in test],
             "declared":[lattice_result(t,select_roles(t,span_cache(t,decl),SpanPolicy(1.,1.,True))) for _,t,_ in test],
             "frozen_E022":[lattice_result(t,select_roles(t,span_cache(t,decl,frozen.model),frozen.policy)) for _,t,_ in test]}
    report={"schema":1,"experiment":"E-023","corpus_sha256":_digest(load(DATA)),"frozen_E022_sha256":_digest(load(FROZEN)),
            "splits":{s:len(rs) for s,rs in data.items()},"seed_candidates":list(SEEDS),"epochs":EPOCHS,"rate":RATE,
            "training_spans":ts,"validation_spans":vs,"targets":{"set_risk_max":.1,"ood_max":.1,"false_unique_max":.1,"coverage_min":.5},
            "baselines":{k:{"test":extra_metrics(test,v),"subgroups":subgroup(test,v)} for k,v in results.items()},
            "models":{}}
    for mode in ("local","context"):
        trials=[];choices=[]
        for seed in SEEDS:
            m,epoch,hist=train_context(train,val,mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            ce=hist[epoch]["validation_ce"];trials.append({"seed":seed,"epoch":epoch,"validation_ce":ce,"history":list(hist)})
            choices.append((ce,seed,m,epoch));print(mode,seed,epoch,ce,flush=True)
        ce,seed,m,epoch=min(choices,key=lambda x:x[:2]);cc=cache(cal,decl,m);tc=cache(test,decl,m)
        entry={"seed":seed,"epoch":epoch,"parameters":m.parameter_count,"features":len(m.features),"trials":trials,"policies":{}}
        for multiple in (False,True):
            name=mode+("_multi" if multiple else "_single")
            (policy,cm),grid=calibrate(cal,cc,multiple)
            ck=ContextProposer(m,policy,_digest(grammar.to_object()))
            path=OUT/(name+"_v1.json");sha=write_or_verify(path,ck.to_object(),args.write_report)
            res=infer(test,tc,policy);results[name]=res;met=extra_metrics(test,res)
            cli=cli_checks(path,test,res)
            if not all(x["pass"] for x in cli):raise ValueError("CLI failure")
            entry["policies"]["multi" if multiple else "single"]={"policy":policy.to_object(),"calibration":cm,"grid":grid,
                "test":met,"subgroups":subgroup(test,res),"lexical":lexical(test,tc,policy),"diagnostics":diagnostics(test,tc,policy),
                "target_pass":feasible(met) and met["supported_coverage"]>=.5,"sha256":sha,"cli":cli}
            # Retrospective, NON-PROMOTED analysis: maximize exact valid sets on
            # calibration regardless of risks, using the already evaluated
            # grid. No weight or production-policy change; test is diagnostic.
            dg=max(grid,key=lambda x:(x["metrics"]["supported_exact"],-x["metrics"]["wrong_set"],
                -x["metrics"]["ambiguous_to_unique"],-x["metrics"]["ood_accept"]))
            dp=LatticePolicy.from_object(dg["policy"])
            dr=infer(test,tc,dp);results[name+"_diagnostic"]=dr
            entry["policies"]["multi" if multiple else "single"]["posthoc_coverage_diagnostic"]={
                "note":"retrospective analysis only, winner chosen on calibration without risk constraints; not published as a policy",
                "policy":dg["policy"],"calibration":dg["metrics"],"test":extra_metrics(test,dr),
                "subgroups":subgroup(test,dr),"lexical":lexical(test,tc,dp),"diagnostics":diagnostics(test,tc,dp)}
            print(name,policy,"cal",cm,"test",met,"CLI",len(cli),flush=True)
            print(name,"coverage-only diagnostic",dp,"test",extra_metrics(test,dr),flush=True)
        report["models"][mode]=entry
    cases={"schema":1,"experiment":"E-023","rows":[{"id":r["id"],"text":r["text"],"topology":r["topology"],"gold":r["gold"],
        "predictions":{k:{x:v[i][x] for x in ("status","reason","signatures","multi_role_spans")} for k,v in results.items()}} for i,(r,t,g) in enumerate(test)]}
    write_or_verify(REPORT,report,args.write_report);write_or_verify(CASES,cases,args.write_report)
    print("baselines",{k:v["test"] for k,v in report["baselines"].items()},flush=True)

if __name__=="__main__":main()
