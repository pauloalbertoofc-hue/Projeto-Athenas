"""E-021: marker proposals and independent structural/semantic oracles."""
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

from athenas_zero import (OperatorGrammar, ScopeNode, ScopeError, parse_scope, evaluate_tree,
    interpret_operator_state, MarkerSample, MarkerPolicy, OperatorProposer, TreePolicy, train_marker,
    ConditionalEvents, ScopeEvents, EventClass, EventAlias, State, TemporalContract, temporal_fingerprint)
from athenas_zero.operator_scope import LABELS, OPS, tokenize_scope
from athenas_zero.portuguese import _digest
from train_event_learning import CONTRACT, SEEDS, CONFIDENCES, MARGINS, feasible, event_pass, load, sha
from train_factored_events import norm, write_or_verify, PRODUCT_GRID

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/"data/operator_pt_v1";GRAMMAR=ROOT/"examples/operators/grammar.json"
MARKERS=DATA/"markers.json";TREECAL=DATA/"tree_calibration_trees.json";TEST=DATA/"test_trees.json"
BACKBONE=ROOT/"models/event_pt_v2/factored_events_v1.json";OLD=ROOT/"models/event_pt_v4/relative_scope_v1.json"
OUT=ROOT/"models/operator_pt_v1";REPORT=ROOT/"experiments/results/operator_scope_v1.json"
CASES=ROOT/"experiments/results/operator_scope_cases_v1.json";EPOCHS=60;RATE=.3
SPLITS=("train","validation","marker_calibration","tree_calibration","test")


def load_data(grammar,contract):
    rows={s:[] for s in SPLITS};seen=set();ids=set()
    obj=load(MARKERS)
    if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid markers schema")
    for r in obj["rows"]:
        s=r["split"];x=MarkerSample(r["text"],r["label"]);k=norm(x.text)
        if s not in rows or k in seen or r["id"] in ids:raise ValueError("Marker leakage")
        rows[s].append(r);seen.add(k);ids.add(r["id"])
    if any({r["label"] for r in v}!=set(LABELS) for v in rows.values()):raise ValueError("Missing marker classes")
    declared={" ".join(w):k for w,k in grammar.aliases}
    if any(not any(r["text"]==m and r["label"]==k for r in rows["train"]) for m,k in declared.items()):raise ValueError("Declared marker outside train")
    trees={};seen_tree=set();groups={};leaf_splits={}
    for s,path in (("tree_calibration",TREECAL),("test",TEST)):
        obj=load(path)
        if type(obj.get("schema")) is not int or obj["schema"]!=1:raise ValueError("Invalid trees schema")
        allowed={r["text"]:r["label"] for r in rows[s]};allowed.update(declared)
        trees[s]=[]
        for r in obj["rows"]:
            k=(r["arity"],norm(r["text"]),tuple(sorted(r["initial"].items())))
            if (r["split"]!=s or k in seen_tree or r["id"] in ids or groups.setdefault(r["group"],s)!=s):raise ValueError("Tree split leakage")
            if r["expected_tree"] is not None:
                t=ScopeNode.from_object(r["expected_tree"])
                def check(n):
                    if n.kind in OPS and allowed.get(n.marker)!=n.kind:raise ValueError("Unknown/leaked gold marker")
                    for c in n.children:check(c)
                check(t)
                for l in r["leaves"]:
                    if l["predicate"] is None:continue
                    known=any(a.arity==r["arity"] and " ".join(a.words)==l["phrase"] for a in contract.aliases)
                    if not known and leaf_splits.setdefault((r["arity"],l["phrase"]),s)!=s:raise ValueError("Novel leaf leakage")
            elif r["leaves"] or r["expected_terminal"] is not None:raise ValueError("Malformed tree gold")
            ids.add(r["id"]);seen_tree.add(k);trees[s].append(r)
    return rows,trees,declared


def metrics(gold,pred,valid):
    c=Counter({k:0 for k in ("cases","supported","supported_exact","ood","ood_false_accept","accepted","accepted_wrong","exact")})
    for expected,actual,s in zip(gold,pred,valid):
        a=actual is not None;good=(actual==expected) if s else not a
        c["cases"]+=1;c["supported"]+=s;c["supported_exact"]+=s and good;c["ood"]+=not s
        c["ood_false_accept"]+=not s and a;c["accepted"]+=a;c["accepted_wrong"]+=a and not good;c["exact"]+=good
    m=dict(c);m["risk"]=c["accepted_wrong"]/c["accepted"] if c["accepted"] else None
    m["coverage"]=c["accepted"]/c["cases"];m["supported_coverage"]=c["supported_exact"]/c["supported"] if c["supported"] else None
    m["ood_rate"]=c["ood_false_accept"]/c["ood"] if c["ood"] else None
    return m


def marker_metrics(rows,pred):
    return metrics([r["label"] if r["label"] in OPS else None for r in rows],pred,[r["label"] in OPS for r in rows])


def tree_metrics(rows,pred):
    m=metrics([r["expected_tree"] for r in rows],pred,[r["expected_tree"] is not None for r in rows])
    by=defaultdict(list)
    for r,p in zip(rows,pred):
        if r["pair"] is not None:by[r["pair"]].append(p==r["expected_tree"])
    m.update(pairs=len(by),pairs_both_exact=sum(len(v)==2 and all(v) for v in by.values()))
    return m


def marker_cache(model,rows):return tuple(model.scores(r["text"]) for r in rows)

def marker_preds(cache,policy):return tuple(policy.decide(*x)[0] for x in cache)

def calibrate_marker(rows,cache):
    grid=[]
    for p in [MarkerPolicy(a,b) for a in CONFIDENCES for b in MARGINS]+[MarkerPolicy(1.,1.,True)]:
        m=marker_metrics(rows,marker_preds(cache,p));grid.append((p,m))
    best=max((q for q in grid if feasible(q[1])),key=lambda q:(q[1]["supported_exact"],-q[1]["accepted_wrong"],
        -q[1]["ood_false_accept"],q[0].always_abstain if not q[1]["accepted"] else not q[0].always_abstain,q[0].confidence,q[0].margin))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def parse_as(grammar,r,resolver=None):
    try:return parse_scope(grammar,r["text"],resolver=resolver).to_object()
    except ScopeError:return None


def tree_gate(result,policy):
    if result["tree"] is None:return None
    allow,_=policy.decide(d["confidence"] for d in result["learned_markers"])
    return result["tree"] if allow else None


def calibrate_tree(rows,cache):
    grid=[]
    for p in [TreePolicy(q) for q in PRODUCT_GRID]+[TreePolicy(1.,True)]:
        m=tree_metrics(rows,[tree_gate(x,p) for x in cache]);grid.append((p,m))
    best=max((q for q in grid if feasible(q[1])),key=lambda q:(q[1]["supported_exact"],-q[1]["accepted_wrong"],-q[1]["ood_false_accept"],
        q[0].learned_abstain if not q[1]["accepted"] else not q[0].learned_abstain,q[0].minimum_product))
    return best,[{"policy":p.to_object(),"metrics":m,"feasible":feasible(m)} for p,m in grid]


def modal_baseline(old,words):
    # Frozen E-020 lacks a negate class and was trained on complete event
    # phrases, not markers. Raw argmax mapping is explicitly diagnostic.
    try:p,known=old.modality.scores(" ".join(words))
    except ValueError:return None
    if not known:return None
    return {"attributed":"report","intention":"intend","uncertain":"possible"}.get(max(p,key=p.get))


def semantic_oracle(row):
    by={(row["arity"],l["phrase"]):(l["predicate"],l["effect"]) for l in row["leaves"]}
    def resolve(words,a):
        t=by.get((a," ".join(words)))
        return EventAlias(t[0],a,words,State(t[1])) if t and t[0] is not None else None
    return resolve


def learned_leaf(backbone,old,words,a):
    phrase=" ".join(words)
    try:
        score,known=old.modality.scores(phrase)
        if not old.modality_policy.decide(score,known)[0]:return None
        p,lexical=backbone.model.scores(phrase,a)
        k,_,_,_=old.event_policy.decide(p,lexical)
    except ValueError:return None
    return EventAlias(k.predicate,a,words,k.effect) if k else None


def sem_eval(grammar,contract,row,tree,resolver):
    if tree is None:return None
    try:
        o=evaluate_tree(grammar,contract,ScopeNode.from_object(tree),row["arity"],row["initial"],resolver=resolver)
        return {"tree":o["tree"],"terminal":o["terminal"],"trace":o["trace"]}
    except ScopeError:return None


def sem_metrics(rows,outputs):
    gold=[{"tree":r["expected_tree"],"terminal":r["expected_terminal"],"trace":r["expected_trace"]}
          if r["expected_terminal"] is not None else None for r in rows]
    m=metrics(gold,outputs,[x is not None for x in gold])
    m["terminal_only_correct"]=sum(e is not None and p is not None and e["terminal"]==p["terminal"] for e,p in zip(gold,outputs))
    novel=[i for i,r in enumerate(rows) if r["novel_leaves"] and gold[i] is not None]
    m["novel_leaf_valid"]=len(novel);m["novel_leaf_exact"]=sum(outputs[i]==gold[i] for i in novel)
    return m


def cli_checks(grammar,contract,checkpoint,proposer):
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    def run(command,*params):
        return subprocess.run([sys.executable,"-m","athenas_zero",command,*map(str,params)],cwd=ROOT,env=env,text=True,capture_output=True,timeout=10)
    def interpret(t,*extra,g=GRAMMAR):
        return run("interpret-operator-state","--grammar",g,"--contract",CONTRACT,"--arity",2,"--text",t,*extra)
    def propose(t,*extra,g=GRAMMAR,cp=checkpoint):
        return run("propose-operator-tree","--grammar",g,"--checkpoint",cp,"--text",t,*extra)
    checks=[]
    def check(name,r,code,fn):
        try:ok=r.returncode==code and fn(json.loads(r.stdout) if r.stdout else None)
        except (KeyError,ValueError,TypeError):ok=False
        checks.append({"case":name,"code":r.returncode,"expected":code,"passed":bool(ok)})
    a="[ liberou o acesso ]";b="[ bloqueou o acesso ]";t=f"( relatou que ( {a} ) ) depois ( {b} )"
    check("declared_sibling",interpret(t),0,lambda j:j["terminal"]["access"]=="inactive" and [q["applied"] for q in j["trace"]]==[False,True])
    check("negate_report",interpret(f"não ( relatou que ( {a} ) )"),0,lambda j:[x["operator"] for x in j["trace"][0]["blocked_by"]]==["negate","report"])
    check("report_negate",interpret(f"relatou que ( não ( {a} ) )"),0,lambda j:[x["operator"] for x in j["trace"][0]["blocked_by"]]==["report","negate"])
    check("condition",interpret(f"se ( {a} ) então ( {b} )"),0,lambda j:not any(q["applied"] for q in j["trace"]))
    check("unknown_withheld_atomic",interpret(f"( {a} ) depois ( não ( [ zzqzx ] ) )"),4,lambda j:j["terminal"] is None and not j["trace"] and j["tree"] is None)
    check("ambiguous_missing_group",interpret("relatou que liberou o acesso depois bloqueou o acesso"),4,lambda j:j["tree"] is None)
    check("malformed",interpret(f"relatou que ( {a}"),4,lambda j:j["tree"] is None)
    check("no_base",interpret(a,"--base","fake"),2,lambda j:j is None)
    check("no_confirm",interpret(a,"--confirm","fake"),2,lambda j:j is None)
    check("proposal_no_state",propose(t),0,lambda j:j["status"]=="proposed" and j["tree"]["kind"]=="then" and not {"terminal","trace","initial","execution","confirmation"}&set(j))
    t=f"informavam que ( {a} )";expected=proposer.propose(grammar,t)
    check("novel_policy",propose(t),0 if expected["status"]=="proposed" else 4,lambda j:all(j[k]==v for k,v in expected.items()))
    check("proposal_invalid",propose("qual foi ( [ liberou o acesso ]"),4,lambda j:j["tree"] is None and "terminal" not in j)
    check("wrong_checkpoint",propose(a,cp=OLD),2,lambda j:j is None)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"grammar.json";o=grammar.to_object();o["aliases"][0]["phrase"]="jamais";path.write_text(json.dumps(o))
        check("grammar_hash",propose(a,g=path),2,lambda j:j is None)
    return checks


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    contract=TemporalContract.from_object(load(CONTRACT));grammar=OperatorGrammar.from_object(load(GRAMMAR))
    backbone=ConditionalEvents.from_object(load(BACKBONE));old=ScopeEvents.from_object(load(OLD))
    gsha=_digest(grammar.to_object())
    if grammar.contract_sha256!=temporal_fingerprint(contract) or old.backbone_sha256!=_digest(backbone.to_object()):
        raise ValueError("Frozen contract mismatch")
    marker,trees,declared=load_data(grammar,contract);mcal=marker["marker_calibration"];tcal=trees["tree_calibration"]
    selected={};cal={};hashes={}
    for mode in ("word","subword"):
        runs=[];models=[]
        for seed in SEEDS:
            net,e,h=train_marker((MarkerSample(r["text"],r["label"]) for r in marker["train"]),
                (MarkerSample(r["text"],r["label"]) for r in marker["validation"]),mode=mode,seed=seed,epochs=EPOCHS,rate=RATE)
            runs.append({"seed":seed,"epoch":e,"validation_ce":h[e]["validation_ce"],"features":len(net.features),
                         "parameters":net.parameter_count,"history":h});models.append(net)
            print("validation",mode,seed,e,h[e]["validation_ce"],flush=True)
        ix=min(range(len(runs)),key=lambda i:(runs[i]["validation_ce"],runs[i]["seed"]));m=models[ix]
        (mp,mm),mg=calibrate_marker(mcal,marker_cache(m,mcal));open_p=OperatorProposer(m,mp,TreePolicy(0.),gsha)
        tc=[open_p.propose(grammar,r["text"]) for r in tcal];(tp,tm),tg=calibrate_tree(tcal,tc)
        chosen=replace(open_p,tree_policy=tp);selected[mode]=chosen
        hashes[mode]=write_or_verify(OUT/(mode+"_operators_v1.json"),chosen.to_object(),args.write_report)
        cal[mode]={"runs":runs,"selected_index":ix,"marker_policy":mp.to_object(),"marker_calibration":mm,
            "marker_grid":mg,"tree_policy":tp.to_object(),"tree_calibration":tm,"tree_grid":tg}
        print("selected",mode,mp,mm,tp,tm,flush=True)
    # Only after all choices are frozen: test markers and test tree topology.
    mt=marker["test"];tt=trees["test"];mr={};marker_pred={"declared":[declared.get(r["text"]) for r in mt],
        "frozen_scope_argmax":[modal_baseline(old,tuple(r["text"].split())) for r in mt]}
    for k,c in selected.items():
        cache=marker_cache(c.model,mt);marker_pred[k]=marker_preds(cache,c.marker_policy)
        mr[k]={"raw_argmax_correct":sum(max(s,key=s.get)==r["label"] for r,(s,_) in zip(mt,cache))}
    for k,v in marker_pred.items():mr.setdefault(k,{})["metrics"]=marker_metrics(mt,v)
    oracle_map={r["text"]:r["label"] for r in mt};oracle_map.update(declared)
    def oracle(words):
        q=oracle_map.get(" ".join(words));return q if q in OPS else None
    pred={"oracle":[parse_as(grammar,r,oracle) for r in tt],"declared":[parse_as(grammar,r) for r in tt],
          "frozen_scope_argmax":[parse_as(grammar,r,lambda w:modal_baseline(old,w)) for r in tt]}
    proposals={}
    for k,c in selected.items():
        proposals[k]=[c.propose(grammar,r["text"]) for r in tt];pred[k]=[q["tree"] for q in proposals[k]]
        pred[k+"_marker_only"]=[replace(c,tree_policy=TreePolicy(0.)).propose(grammar,r["text"])["tree"] for r in tt]
    tr={k:tree_metrics(tt,v) for k,v in pred.items()}
    if tr["oracle"]["exact"]!=len(tt):raise ValueError("Structural oracle mismatch")
    sem={"oracle_tree_oracle_leaves":[],"oracle_tree_frozen_leaves":[],"declared_interpretation":[]}
    for k in selected:
        sem[k+"_tree_oracle_leaves"]=[];sem[k+"_tree_frozen_leaves_diagnostic"]=[]
    for i,r in enumerate(tt):
        resolver=semantic_oracle(r);gold=r["expected_tree"]
        sem["oracle_tree_oracle_leaves"].append(sem_eval(grammar,contract,r,gold,resolver))
        sem["oracle_tree_frozen_leaves"].append(sem_eval(grammar,contract,r,gold,lambda w,a:learned_leaf(backbone,old,w,a)))
        actual=interpret_operator_state(grammar,contract,r["text"],r["arity"],r["initial"])
        sem["declared_interpretation"].append({k:actual[k] for k in ("tree","terminal","trace")} if actual["status"]=="interpreted" else None)
        for k in selected:
            sem[k+"_tree_oracle_leaves"].append(sem_eval(grammar,contract,r,pred[k][i],resolver))
            sem[k+"_tree_frozen_leaves_diagnostic"].append(sem_eval(grammar,contract,r,pred[k][i],lambda w,a:learned_leaf(backbone,old,w,a)))
    sm={k:sem_metrics(tt,v) for k,v in sem.items()}
    if sm["oracle_tree_oracle_leaves"]["exact"]!=len(tt):raise ValueError("Semantic oracle mismatch")
    details=[]
    for i,r in enumerate(tt):
        details.append({"id":r["id"],"tree_exact":{k:v[i]==r["expected_tree"] for k,v in pred.items()},
            "tree_status":{k:"proposed" if v[i] is not None else "abstained" for k,v in pred.items()},
            "proposals":{k:{"tree":v[i]["tree"],"learned_markers":v[i]["learned_markers"],"reason":v[i]["reason"]} for k,v in proposals.items()},
            "semantic":{k:{"accepted":v[i] is not None,"terminal":v[i]["terminal"] if v[i] is not None else None,
                "trace_exact":v[i] is not None and v[i]["trace"]==r["expected_trace"]} for k,v in sem.items()}})
    mdetails=[{"id":r["id"],"gold":r["label"],"decisions":{k:v[i] for k,v in marker_pred.items()},
               "scores":{k:c.model.scores(r["text"])[0] for k,c in selected.items()}} for i,r in enumerate(mt)]
    pairs=defaultdict(list)
    for r in tt:
        if r["pair"]:pairs[r["pair"]].append(r)
    collision=Counter({"pairs":len(pairs),"same_bag":0,"same_word_order_without_delimiters":0,
                       "different_tree":0,"different_terminal":0})
    for a,b in pairs.values():
        wa=tuple(x for x in tokenize_scope(a["text"]) if x not in ("(",")","[","]"))
        wb=tuple(x for x in tokenize_scope(b["text"]) if x not in ("(",")","[","]"))
        collision["same_bag"]+=Counter(wa)==Counter(wb)
        collision["same_word_order_without_delimiters"]+=wa==wb
        collision["different_tree"]+=a["expected_tree"]!=b["expected_tree"]
        collision["different_terminal"]+=a["expected_terminal"]!=b["expected_terminal"]
    casehash=write_or_verify(CASES,{"schema":1,"markers":mdetails,"rows":details},args.write_report)
    checks=[]
    for k,c in selected.items():
        checks.extend({"mode":k,**q} for q in cli_checks(grammar,contract,OUT/(k+"_operators_v1.json"),c))
    report={"schema":1,"version":"0.2.1","experiment":"E-021","grammar_sha256":gsha,
        "data_sha256":{str(p.relative_to(ROOT)):sha(p) for p in (MARKERS,TREECAL,TEST,GRAMMAR,CONTRACT,BACKBONE,OLD)},
        "checkpoint_sha256":hashes,"case_sha256":casehash,
        "protocol":{"seeds":list(SEEDS),"epochs":EPOCHS,"rate":RATE,"criteria":{"minimum_supported_exact":.5,"maximum_risk":.1,"maximum_ood":.1},
         "selection":"marker validation CE; separate marker calibration and whole-tree calibration; test held out; learned proposals never state evaluation in CLI"},
        "marker_splits":{k:len(v) for k,v in marker.items()},
        "tree_splits":{k:{"cases":len(v),"tree_supported":sum(r["expected_tree"] is not None for r in v),"semantic_supported":sum(r["expected_terminal"] is not None for r in v)} for k,v in trees.items()},
        "calibration":cal,"marker_test":mr,"tree_test":tr,"semantic_test":sm,"structural_collision_diagnostic":dict(collision),
        "targets":{k:{"marker":event_pass(mr[k]["metrics"]),"tree":event_pass(tr[k])} for k in selected},
        "cli_cases":checks,"release_status":"explicit_declared_interpretation_and_experimental_tree_proposals_only"}
    write_or_verify(REPORT,report,args.write_report)
    for k,v in mr.items():print("marker",k,v)
    for k,v in tr.items():print("tree",k,v)
    for k,v in sm.items():print("semantic",k,v)
    print("targets",report["targets"],"CLI",sum(q["passed"] for q in checks),"/",len(checks))
    return 0 if all(q["passed"] for q in checks) else 1

if __name__=="__main__":raise SystemExit(main())
