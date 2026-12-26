"""E-024: group-closed forest review, new split, frozen proposal generator."""
from __future__ import annotations
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import sys
from athenas_zero import (OperatorGrammar,TemporalContract,ContextProposer,SetExample,SetPolicy,StructuredProposer,train_sets,flat_tokens)
from athenas_zero.implicit_scope import (ROLES,CONNECTORS,MAX_SPAN,chart_result,declared_roles,valid_role)
from athenas_zero.context_scope import context_cache,lattice_roles
from athenas_zero.structured_scope import (CORE,EXPANDED,review_envelope,subset_options,target_index,
    declared_result,reviewed_result,result)
from athenas_zero.portuguese import _digest
from train_factored_events import write_or_verify
from train_implicit_scope import metrics,feasible

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/structured_scope_pt_v1/sentences.json"
GRAMMAR=ROOT/"examples/operators/grammar.json";CONTRACT=ROOT/"examples/temporal/contract.json"
GENERATOR=ROOT/"models/context_scope_pt_v1/context_multi_v1.json"
OUT=ROOT/"models/structured_scope_pt_v1";REPORT=ROOT/"experiments/results/structured_scope_v1.json";CASES=ROOT/"experiments/results/structured_scope_cases_v1.json"
SEEDS=(17,29);EPOCHS=18;RATE=.3


def load(p):return json.loads(p.read_text(encoding="utf-8"))
def load_rows():
    groups={k:[] for k in ("train","validation","calibration","test")};seen=set();ids=set();owners={};lex={}
    for r in load(DATA)["rows"]:
        t=flat_tokens(r["text"]);s=r["split"]
        if t in seen or r["id"] in ids or owners.setdefault(r["group"],s)!=s:raise ValueError("Corpus leakage")
        if r["topology"]=="novel" and s!="test":raise ValueError("Topology leakage")
        seen.add(t);ids.add(r["id"]);g={}
        for i,j,k in r["roles"]:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or any(w in CONNECTORS for w in t[i:j]) or not valid_role(t[i:j],k):raise ValueError("Invalid gold roles")
            g.setdefault((i,j),set()).add(k)
            if not r["declared_control"] and lex.setdefault(t[i:j],s)!=s:raise ValueError("Lexical leakage")
        gold={ij:tuple(k for k in ROLES if k in rs) for ij,rs in g.items()}
        if chart_result(t,gold)["signatures"]!=r["gold"]:raise ValueError("Authored set != chart")
        groups[s].append((r,t,gold))
    return groups


def prepare(rows,decl,generator):
    out=[]
    for r,t,g in rows:
        known=declared_result(t,decl)
        if known["signatures"] or known["reason"]!="no_complete_parse":out.append((known,None));continue
        env=review_envelope(t,decl,generator);out.append((known,env))
    return out


def opts_for(rows,prep,mode):
    return [None if env is None else subset_options(t,env,mode) for (r,t,g),(known,env) in zip(rows,prep)]


def samples(rows,opts):
    out=[];counts=Counter()
    for (r,t,g),o in zip(rows,opts):
        if o is None:counts["declared_route"]+=1;continue
        target=target_index(o,r["gold"])
        counts["envelope_options_max"]=max(counts["envelope_options_max"],len(o))
        if len(o)==1:counts["no_competing_options"]+=1;continue
        counts["reject_targets"]+=target==0;counts["exact_targets"]+=target!=0
        out.append(SetExample.from_options(o,r["gold"]))
    counts["trainable_sentences"]=len(out)
    return out,dict(counts)


def envelope_stats(rows,prep,opts):
    c=Counter({"valid":0,"contains_gold":0,"representable_gold":0,"declared_valid":0,"chart_refusals":0,"group_refusals":0,"zero_envelope":0,"fusion_added_spans":0,"envelope_trees_max":0,"groups_max":0})
    for (r,t,g),(known,env),o in zip(rows,prep,opts):
        gold=set(r["gold"]);c["valid"]+=bool(gold)
        if env is None:
            if gold:
                c["declared_valid"]+=1;c["contains_gold"]+=gold<=set(known["signatures"]);c["representable_gold"]+=known["signatures"]==r["gold"]
            continue
        c["fusion_added_spans"]+=len(env["fusion_added"]);c["zero_envelope"]+=not env["trees"]
        c["chart_refusals"]+=str(env["reason"]).startswith("chart_");c["group_refusals"]+=env["reason"]=="review_group_limit"
        c["envelope_trees_max"]=max(c["envelope_trees_max"],len(env["trees"]));c["groups_max"]=max(c["groups_max"],len(env["groups"]))
        if gold:
            c["contains_gold"]+=gold<=set(t.signature for t in env["trees"])
            c["representable_gold"]+=target_index(o,r["gold"])!=0
    return dict(c)


def score_cache(model,opts):return [None if o is None else model.scores(o) for o in opts]


def predict(rows,prep,opts,probs,policy):
    out=[]
    for (_,t,_),(known,env),o,p in zip(rows,prep,opts,probs):
        if env is None or policy.declared_only:out.append(known)
        else:out.append(reviewed_result(t,env,o,p,policy))
    return out


def plus_metrics(rows,results):
    q=metrics(rows,results)
    q["gold_included"]=sum(bool(r["gold"]) and set(r["gold"])<=set(o["signatures"]) for (r,t,g),o in zip(rows,results))
    q["review_group_refusals"]=sum(o.get("reason")=="review_group_limit" for o in results)
    return q


def subgroup(rows,results):
    out={}
    for k in ("shared","record","report","dual_role","novel","control"):
        ids=[i for i,(r,t,g) in enumerate(rows) if r["topology"]==k]
        if ids:out[k]=plus_metrics([rows[i] for i in ids],[results[i] for i in ids])
    return out


def calibrate(rows,prepared,opts,probs):
    grid=[]
    for p in [SetPolicy(c,m) for c in (.25,.35,.45,.55,.65,.75,.85,.9,.95) for m in (0.,.05,.15)]+[SetPolicy(1.,1.,True)]:
        met=plus_metrics(rows,predict(rows,prepared,opts,probs,p));grid.append((p,met))
    best=max((x for x in grid if feasible(x[1])),key=lambda x:(x[1]["supported_exact"],-x[1]["wrong_set"],-x[1]["ambiguous_to_unique"],-x[1]["ood_accept"],x[0].declared_only,x[0].confidence,x[0].margin))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def baselines(rows,prepared,decl,generator,opts):
    out={k:[] for k in ("oracle_spans_roles","declared","frozen_E023_published","core_diagnostic","expanded_no_fusion","envelope","oracle_group_selection")}
    for (r,t,g),(known,env),o in zip(rows,prepared,opts):
        out["oracle_spans_roles"].append(chart_result(t,g));out["declared"].append(known)
        c=context_cache(t,decl,generator.model) if env is None else env["cache"]
        out["frozen_E023_published"].append(chart_result(t,lattice_roles(t,c,generator.policy)))
        out["core_diagnostic"].append(chart_result(t,lattice_roles(t,c,CORE)))
        out["expanded_no_fusion"].append(chart_result(t,lattice_roles(t,c,EXPANDED)))
        if env is None:
            out["envelope"].append(known);out["oracle_group_selection"].append(known);continue
        out["envelope"].append(result(t,env["trees"],env["reason"],envelope_count=len(env["trees"]),group_count=len(env["groups"])))
        i=target_index(o,r["gold"])
        if i:
            # Oracle selects only an actually present complete lexical-group subset.
            sig=set(o[i][0]);trees=tuple(x for x in env["trees"] if x.signature in sig)
        else:trees=()
        out["oracle_group_selection"].append(result(t,trees,"unrepresentable_or_ood",envelope_count=len(env["trees"]),group_count=len(env["groups"])))
    return out


def cli_checks(path,rows,expected):
    env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));picks={}
    for (r,t,_),o in zip(rows,expected):
        picks.setdefault((o["status"],o["source"]), (r,o))
    checks=[]
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","review-scope-set","--grammar",str(GRAMMAR),
            "--contract",str(CONTRACT),"--generator",str(GENERATOR),"--checkpoint",str(path),"--text",r["text"]],env=env,capture_output=True,text=True)
        actual=json.loads(p.stdout) if p.stdout else {}
        checks.append({"id":r["id"],"pass":p.returncode==(0 if o["status"]=="proposed" else 4) and
            all(actual.get(k)==v for k,v in o.items()) and not ({"state","initial","terminal","trace"}&set(actual))})
    return checks


def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");a=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract)
    gen=ContextProposer.from_object(load(GENERATOR));gh=_digest(gen.to_object());hashg=_digest(grammar.to_object())
    if gen.grammar_sha256!=hashg or not gen.policy.declared_only:raise ValueError("Expected frozen E-023 checkpoint")
    data=load_rows()
    report={"schema":1,"experiment":"E-024","corpus_sha256":_digest(load(DATA)),"generator_sha256":gh,"seed_candidates":list(SEEDS),
            "epochs":EPOCHS,"rate":RATE,"splits":{k:len(v) for k,v in data.items()},"core_diagnostic":CORE.to_object(),
            "expanded":EXPANDED.to_object(),"targets":{"set_risk_max":.1,"ood_max":.1,"false_unique_max":.1,"coverage_min":.5},
            "models":{}}
    # Prepare only development partitions until policies have been selected.
    prepared={s:prepare(data[s],decl,gen) for s in ("train","validation","calibration")}
    chosen={}
    for mode in ("additive","structured"):
        opts={s:opts_for(data[s],prepared[s],mode) for s in prepared}
        train,ts=samples(data["train"],opts["train"]);val,vs=samples(data["validation"],opts["validation"])
        print(mode,"samples",ts,vs,flush=True)
        trials=[];choices=[]
        for seed in SEEDS:
            m,epoch,hist=train_sets(train,val,mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            ce=hist[epoch]["validation_ce"];trials.append({"seed":seed,"epoch":epoch,"validation_ce":ce,"history":list(hist)})
            choices.append((ce,seed,m,epoch));print(mode,seed,epoch,ce,flush=True)
        ce,seed,m,epoch=min(choices,key=lambda x:x[:2])
        probs=score_cache(m,opts["calibration"])
        (policy,cm),grid=calibrate(data["calibration"],prepared["calibration"],opts["calibration"],probs)
        ck=StructuredProposer(m,policy,gh,hashg)
        path=OUT/(mode+"_review_v1.json");sha=write_or_verify(path,ck.to_object(),a.write_report)
        # Diagnostic maximum coverage policy chosen on calibration only,
        # deliberately documented even when not feasible, never promoted.
        diagnostic=max(grid,key=lambda x:(x["metrics"]["supported_exact"],-x["metrics"]["wrong_set"],-x["metrics"]["ambiguous_to_unique"],-x["metrics"]["ood_accept"]))
        chosen[mode]=(ck,path,diagnostic)
        report["models"][mode]={"seed":seed,"epoch":epoch,"parameters":m.parameter_count,"trials":trials,"training":ts,"validation":vs,
            "policy":policy.to_object(),"calibration":cm,"grid":grid,"sha256":sha,
            "envelopes":{s:envelope_stats(data[s],prepared[s],opts[s]) for s in prepared},
            "coverage_only_diagnostic":{"policy":diagnostic["policy"],"calibration":diagnostic["metrics"]}}
        print(mode,"selected",policy,"cal",cm,flush=True)
    test=data["test"];tp=prepare(test,decl,gen)
    results=baselines(test,tp,decl,gen,opts_for(test,tp,"additive"))
    report["baselines"]={k:{"test":plus_metrics(test,v),"subgroups":subgroup(test,v)} for k,v in results.items()}
    report["test_envelope"]=envelope_stats(test,tp,opts_for(test,tp,"additive"))
    for mode,(ck,path,diag) in chosen.items():
        o=opts_for(test,tp,mode);p=score_cache(ck.model,o);res=predict(test,tp,o,p,ck.policy)
        results[mode]=res;met=plus_metrics(test,res);cli=cli_checks(path,test,res)
        if not all(q["pass"] for q in cli):raise ValueError("CLI failure")
        dm=predict(test,tp,o,p,SetPolicy.from_object(diag["policy"]));results[mode+"_diagnostic"]=dm
        entry=report["models"][mode];entry.update(test=met,subgroups=subgroup(test,res),cli=cli,
           target_pass=feasible(met) and met["supported_coverage"]>=.5)
        entry["coverage_only_diagnostic"].update(test=plus_metrics(test,dm),subgroups=subgroup(test,dm))
        print(mode,"test",met,"diagnostic",entry["coverage_only_diagnostic"]["test"],"CLI",len(cli),flush=True)
    cases={"schema":1,"experiment":"E-024","rows":[{"id":r["id"],"text":r["text"],"topology":r["topology"],"gold":r["gold"],
        "predictions":{k:{"status":v[i]["status"],"reason":v[i]["reason"],"signatures":v[i]["signatures"]} for k,v in results.items()}} for i,(r,t,g) in enumerate(test)]}
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print("baseline",{k:v["test"] for k,v in report["baselines"].items()},"envelope",report["test_envelope"],flush=True)

if __name__=="__main__":main()
