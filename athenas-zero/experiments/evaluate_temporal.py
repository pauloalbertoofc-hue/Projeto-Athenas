"""E-016: frozen event grammar, held-out compositions, neural diagnostics."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from athenas_zero import (SelectiveSemanticModel, SemanticReview, TemporalContract,
    proposer_fingerprint, review_labels, temporal_agreement)
from athenas_zero.portuguese import _norm
from athenas_zero.protocol import parse_json
from athenas_zero.semantic import phrase_words

ROOT=Path(__file__).resolve().parents[1]
CONTRACT=ROOT/"examples/temporal/contract.json"
INITIAL=ROOT/"examples/temporal/initial.json"
CORPUS=ROOT/"data/temporal_pt_v1/corpus.json"
PROPOSER=ROOT/"models/semantic_pt_v2/selective_relation_v2.json"
CRITIC=ROOT/"models/semantic_pt_v3/recurrent_critic_v3.json"
REPORT=ROOT/"experiments/results/temporal_v1.json"
HISTORICAL=tuple(ROOT/"data"/f"semantic_pt_v{i}"/"corpus.json" for i in (1,2,3))
STATES={"active","inactive","unknown"}
MIN_SUPPORTED=.5;MAX_RISK=.1;MAX_OOD=.1


def load(p):
    return parse_json(p.read_text(encoding="utf-8"))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def norm(text):
    return " ".join(_norm(text).split())


def load_rows(contract):
    obj=load(CORPUS)
    if not isinstance(obj,dict) or type(obj.get("schema")) is not int or obj["schema"]!=1:
        raise ValueError("Invalid corpus")
    historical={(norm(r["phrase"]),r["arity"]) for p in HISTORICAL for r in load(p)["rows"]}
    ids=set();keys=set();groups={};texts={};splits=defaultdict(list)
    for row in obj["rows"]:
        split=row["split"];arity=row["arity"];text=norm(row["text"]);initial=row["initial"]
        key=(text,arity,tuple(sorted(initial.items())))
        labelset={x.predicate for x in contract.labels if x.arity==arity}
        if (split not in ("development","test") or row["id"] in ids or key in keys
                or (text,arity) in historical or texts.setdefault((text,arity),split)!=split
                or groups.setdefault(row["group"],split)!=split
                or not set(initial)<=labelset or any(v not in STATES for v in initial.values())
                or not set(row["semantic_labels"])<=labelset
                or len(set(row["semantic_labels"]))!=len(row["semantic_labels"])):
            raise ValueError("Invalid or leaking scenario: "+row["id"])
        gold=row["expected_terminal"];order=row["expected_order"]
        if gold is None:
            if order is not None:raise ValueError("Unexpected order target")
        else:
            if (set(gold)!=labelset or any(v not in STATES for v in gold.values())
                    or sorted(k for k,v in gold.items() if v=="active")!=row["semantic_labels"]
                    or not isinstance(order,list) or not order or sorted(order)!=list(range(len(order)))):
                raise ValueError("Inconsistent structured target")
        ids.add(row["id"]);keys.add(key);splits[split].append(row)
    return dict(splits)


def surface_order_ablation(result):
    """Same recognized aliases/effects, ignoring chronological permutation."""
    if result["status"]!="interpreted":return None, frozenset()
    states=dict(result["initial"])
    for step in sorted(result["trace"],key=lambda x:x["surface_index"]):
        if not step["negated_event"]:states[step["predicate"]]=step["declared_effect"]
    return states, frozenset(k for k,v in states.items() if v=="active")


def semantic_metrics(rows, key):
    c=Counter({x:0 for x in ("cases","semantic_supported","supported_exact","empty_gold","empty_gold_false_accept",
       "ood","ood_false_accept","accepted","accepted_wrong","exact","paired_groups","paired_both_exact",
       "same_bag_contrast_pairs","same_bag_both_exact")})
    groups=defaultdict(list)
    for r in rows:
        gold=frozenset(r["semantic_labels"]);p=frozenset(r[key]);exact=p==gold
        ood=r["expected_terminal"] is None and not gold
        c["cases"]+=1;c["semantic_supported"]+=bool(gold);c["supported_exact"]+=bool(gold) and exact
        c["empty_gold"]+=not gold;c["empty_gold_false_accept"]+=not gold and bool(p)
        c["ood"]+=ood;c["ood_false_accept"]+=ood and bool(p)
        c["accepted"]+=bool(p);c["accepted_wrong"]+=bool(p) and not exact;c["exact"]+=exact
        groups[r["group"]].append((r,exact))
    for g in groups.values():
        if len(g)!=2:continue
        c["paired_groups"]+=1;both=all(x[1] for x in g);c["paired_both_exact"]+=both
        a,b=(x[0] for x in g)
        contrast=(a["semantic_labels"]!=b["semantic_labels"] and a["initial"]==b["initial"]
                  and sorted(norm(a["text"]).split())==sorted(norm(b["text"]).split()))
        c["same_bag_contrast_pairs"]+=contrast;c["same_bag_both_exact"]+=contrast and both
    out=dict(c)
    for name,n,d in (("risk","accepted_wrong","accepted"),("coverage","accepted","cases"),
                     ("supported_exact_coverage","supported_exact","semantic_supported"),("ood_rate","ood_false_accept","ood")):
        out[name]=c[n]/c[d] if c[d] else None
    return out


def state_metrics(rows,key):
    valid=[r for r in rows if r["expected_terminal"] is not None]
    invalid=[r for r in rows if r["expected_terminal"] is None]
    correct=sum(r[key]==r["expected_terminal"] for r in valid)
    rejected=sum(r[key] is None for r in invalid)
    return {"valid":len(valid),"valid_terminal_exact":correct,"invalid":len(invalid),"invalid_rejected":rejected,
            "state_or_abstention_exact":correct+rejected,"chronological_order_exact":sum(
                r["actual_order"]==r["expected_order"] for r in valid) if key=="terminal" else None}


def evaluate(rows,contract,proposer,critic):
    out=[]
    for r in rows:
        t=contract.interpret(r["text"],r["arity"],r["initial"])
        surface_terminal,surface=surface_order_ablation(t)
        # Old models have no initial state, reject negation within phrases and
        # enforce a 16-word/160-char interface. No truncation or polarity tricks.
        reason=None;v2=frozenset();v3=frozenset()
        if r["initial"]:
            reason="initial_state_not_supported"
        else:
            try:phrase_words(r["text"])
            except ValueError:reason="legacy_phrase_contract"
        if reason is None:
            v2=proposer.predict(r["text"],r["arity"])
            v3,_=review_labels(v2,*critic.critic.scores(r["text"],r["arity"]),critic.policy)
        gate,gate_reason=temporal_agreement(v2,t)
        out.append({**r,"terminal":t["terminal"],"status":t["status"],"reason":t["reason"],
            "actual_order":[s["surface_index"] for s in t["trace"]] if t["status"]=="interpreted" else None,
            "trace":t["trace"],"symbolic":t["active_predicates"],"surface_terminal":surface_terminal,
            "surface":sorted(surface),"legacy_incompatible":reason,"v2":sorted(v2),"v3_gate":sorted(v3),
            "v2_temporal_gate":sorted(gate),"temporal_gate_reason":gate_reason})
    methods=("symbolic","surface","v2","v3_gate","v2_temporal_gate")
    common=[r for r in out if r["legacy_incompatible"] is None]
    by_family={f:semantic_metrics([r for r in out if r["family"]==f],"symbolic") for f in sorted({r["family"] for r in out})}
    return {"state":state_metrics(out,"terminal"),"surface_state":state_metrics(out,"surface_terminal"),
        "semantic":{m:semantic_metrics(out,m) for m in methods},
        "legacy_compatible":len(common),"legacy_interface_rejected":dict(Counter(r["legacy_incompatible"] for r in out if r["legacy_incompatible"])),
        "shared_input_subset":{m:semantic_metrics(common,m) for m in methods},
        "families":by_family,"rows":out}


def cli_checks():
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(*args):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
            capture_output=True,text=True,encoding="utf-8",timeout=10)
    def invoke(text,*args,arity=2):
        return run("interpret-state","--contract",CONTRACT,"--arity",arity,"--text",text,*args)
    checks=[]
    def check(name,r,code,expected):
        try:
            o=json.loads(r.stdout) if r.stdout else None
            passed=r.returncode==code and expected(o,r)
        except (ValueError,KeyError,TypeError):passed=False
        checks.append({"case":name,"code":r.returncode,"expected":code,"passed":bool(passed)})
    check("retrospection",invoke("liberou o acesso depois de bloquear o acesso"),0,
          lambda o,r:o["terminal"]["access"]=="active" and [x["surface_index"] for x in o["trace"]]==[1,0])
    check("chronological",invoke("liberou o acesso depois bloqueou o acesso"),0,lambda o,r:o["terminal"]["access"]=="inactive")
    check("negated_event_initial",invoke("não bloqueou o acesso","--initial",INITIAL),0,
          lambda o,r:o["terminal"]["access"]=="active" and o["trace"][0]["negated_event"])
    check("no_initial_unknown",invoke("não bloqueou o acesso"),0,lambda o,r:o["terminal"]["access"]=="unknown")
    check("unary",invoke("concluiu o treinamento",arity=1),0,lambda o,r:o["active_predicates"]==["trained"])
    check("partial_parse_never_returned",invoke("liberou o acesso depois talvez bloqueou o acesso"),4,
          lambda o,r:o["terminal"] is None and not o["trace"] and not o["active_predicates"])
    check("scope_no_execution",invoke("liberou o acesso"),0,
          lambda o,r:o["scope"]=="hypothetical_temporal_description_only" and not ({"execution","selected_id","confirmation","candidates"}&set(o)))
    check("wrong_arity",invoke("liberou o acesso",arity=1),4,lambda o,r:o["terminal"] is None)
    check("no_base_option",invoke("liberou o acesso","--base","nonexistent.json"),2,lambda o,r:o is None and bool(r.stderr))
    check("no_confirmation_option",invoke("liberou o acesso","--confirm","token"),2,lambda o,r:o is None and bool(r.stderr))
    check("bad_initial",invoke("concluiu o treinamento","--initial",INITIAL,arity=1),2,lambda o,r:o is None and bool(r.stderr))
    check("not_checkpoint",run("propose","--lexicon",ROOT/"examples/semantic/lexicon.json","--checkpoint",CONTRACT,
                                "--subject","Ana Lúcia","--phrase","liberou o acesso"),2,lambda o,r:o is None and bool(r.stderr))
    return checks


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));splits=load_rows(contract)
    proposer=SelectiveSemanticModel.from_object(load(PROPOSER));critic=SemanticReview.from_object(load(CRITIC))
    if proposer_fingerprint(proposer)!=critic.proposer_sha256:raise ValueError("Frozen checkpoint mismatch")
    if set(contract.labels)!=set(proposer.model.labels) or set(contract.labels)!=set(critic.critic.labels):
        raise ValueError("Label contract mismatch")
    stats={s:evaluate(rows,contract,proposer,critic) for s,rows in splits.items()}
    t=stats["test"]["semantic"]["symbolic"];state=stats["test"]["state"]
    limits=(t["supported_exact_coverage"]>=MIN_SUPPORTED and t["accepted"]>0 and t["risk"]<=MAX_RISK and t["ood_rate"]<=MAX_OOD
            and t["empty_gold_false_accept"]<=MAX_OOD*t["empty_gold"])
    checks=cli_checks()
    paths=(CONTRACT,INITIAL,CORPUS,PROPOSER,CRITIC,*HISTORICAL)
    report={"schema":1,"experiment":"E-016","version":"0.1.6","artifact_sha256":{str(x.relative_to(ROOT)):sha(x) for x in paths},
       "protocol":{"model":"fixed declared event grammar; no new neural training","selection":"no learned parameters or thresholds; frozen contract before corpus",
                   "targets":{"minimum_supported_exact_coverage":MIN_SUPPORTED,"maximum_accepted_risk":MAX_RISK,"maximum_ood_false_accept":MAX_OOD,"maximum_empty_gold_false_accept":MAX_OOD},
                   "legacy_incompatible":"old phrase/arity interface without initial state; count as abstention and report shared subset",
                   "gold":"separate grammar state/chronology target and semantic-positive target (lexical gaps included)"},
       "splits":stats,"test_empirical_targets_passed":limits,
       "release_status":"controlled_hypothetical_interpretation_only","cli_cases":checks}
    data=json.dumps(report,ensure_ascii=False,separators=(",",":"),allow_nan=False)+"\n"
    if args.write_report:REPORT.write_text(data,encoding="utf-8")
    elif REPORT.read_text(encoding="utf-8")!=data:raise ValueError("Report reproduction mismatch")
    for s,v in stats.items():
        print(s,"state",v["state"],"surface",v["surface_state"],"shared",v["legacy_compatible"])
        for m,vv in v["semantic"].items():print(" ",m, {k:vv[k] for k in ("cases","exact","semantic_supported","supported_exact","ood_false_accept","ood","empty_gold_false_accept","empty_gold","accepted","accepted_wrong","same_bag_both_exact","same_bag_contrast_pairs","paired_both_exact","paired_groups")})
    print("LIMITS",limits,"CLI",sum(x["passed"] for x in checks),"/",len(checks))
    # Reproduction/engineering success distinct from empirical target.
    return 0 if all(x["passed"] for x in checks) else 1

if __name__=="__main__":raise SystemExit(main())
