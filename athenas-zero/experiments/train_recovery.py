"""E-026: independent generators, component-disjoint supervision, blind loss stress."""
from __future__ import annotations
import argparse,json,os,sys,subprocess
from collections import Counter
from random import Random
from athenas_zero import OperatorGrammar,TemporalContract,ContextProposer,StructuredProposer,SetExample,SetPolicy,train_sets,flat_tokens
from athenas_zero.implicit_scope import ROLES,CONNECTORS,MAX_SPAN,chart_result,declared_roles,valid_role
from athenas_zero.structured_scope import review_envelope,declared_result,target_index,reviewed_result,result
from athenas_zero.completeness import CompletenessGuard,GuardSample,GuardPolicy,train_guard
from athenas_zero.recovery import (RoleExample,RecoveryProposer,role_features,train_roles,independent_cache,envelope,
    recovery_options,recovery_guard_features,recovery_result,provenance)
from athenas_zero.portuguese import _digest
from train_structured_scope import ROOT,GRAMMAR,CONTRACT,GENERATOR,load,plus_metrics
from train_implicit_scope import feasible
from train_factored_events import write_or_verify

DATA=ROOT/"data/recovery_pt_v1/sentences.json";OLD_REVIEW=ROOT/"models/structured_scope_pt_v1/additive_review_v1.json"
OLD_GUARD=ROOT/"models/completeness_pt_v1/competitive_guard_v1.json"
OUT=ROOT/"models/recovery_pt_v1/recovery_v1.json";REPORT=ROOT/"experiments/results/recovery_v1.json";CASES=ROOT/"experiments/results/recovery_cases_v1.json"
SPLITS=("gen_train","review_train","guard_train","gen_validation","review_validation","guard_validation","calibration","test")
SEEDS=(17,29);ROLE_EPOCHS=20;ROLE_RATE=.65;REVIEW_EPOCHS=25;REVIEW_RATE=.35;GUARD_EPOCHS=35;GUARD_RATE=.6

def load_rows():
    out={s:[] for s in SPLITS};seen=set();ids=set();owners={};forms={}
    for r in load(DATA)["rows"]:
        s=r["split"];t=flat_tokens(r["text"])
        if t in seen or r["id"] in ids or owners.setdefault(r["group"],s)!=s:raise ValueError("Split leakage")
        seen.add(t);ids.add(r["id"]);g={}
        if r["topology"]=="novel" and s!="test":raise ValueError("Topology leakage")
        for i,j,k in r["roles"]:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or any(w in CONNECTORS for w in t[i:j]) or not valid_role(t[i:j],k):raise ValueError("Invalid annotation")
            if not r["declared_control"] and forms.setdefault(t[i:j],s)!=s:raise ValueError("Role surface leakage")
            g.setdefault((i,j),set()).add(k)
        g={ij:tuple(k for k in ROLES if k in rs) for ij,rs in g.items()}
        if chart_result(t,g)["signatures"]!=r["gold"]:raise ValueError("Authored gold disagrees with chart "+r["id"])
        out[s].append((r,t,g))
    return out

def role_samples(rows,training):
    pos=[];hard=[];neg=[]
    for r,t,g in rows:
        if r["declared_control"]:continue
        for i in range(len(t)):
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                if t[j-1] in CONNECTORS:break
                s=RoleExample(role_features(t,i,j),g.get((i,j),()))
                if s.labels:pos.append(s)
                elif (i==0 or t[i-1] in CONNECTORS) and (j==len(t) or t[j] in CONNECTORS):hard.append(s)
                else:neg.append(s)
    # Include every full segment negative and independently sample residual negatives.
    use=Random(17).sample(neg,min(len(neg),3*len(pos))) if training else neg
    return pos+hard+use,{"positive":len(pos),"hard_negative":len(hard),"other_negative_available":len(neg),"other_negative_used":len(use),
                         "multi_label":sum(len(p.labels)>1 for p in pos),"role_counts":dict(Counter(k for p in pos for k in p.labels))}

def prepare(rows,decl,gen,model):
    ans=[]
    for r,t,g in rows:
        known=declared_result(t,decl)
        if known["signatures"] or known["reason"]!="no_complete_parse":ans.append((known,None,None));continue
        ans.append((known,review_envelope(t,decl,gen),independent_cache(t,decl,model)))
    return ans

def make_env(rows,prepared,th,mode):
    return [None if old is None else envelope(t,old,ac,th,mode) for (_,t,_),(_,old,ac) in zip(rows,prepared)]

def envelope_metrics(rows,prepared,envs):
    c=Counter({k:0 for k in ("valid","ood","included","representable","empty_valid","ood_nonempty","limit","groups_total","max_groups","max_trees","operations_total")})
    for (r,t,g),(known,_,_),e in zip(rows,prepared,envs):
        gold=set(r["gold"]);c["valid"]+=bool(gold);c["ood"]+=not gold
        if e is None:
            sigs=set(known["signatures"]);c["included"]+=bool(gold) and gold<=sigs;c["representable"]+=bool(gold) and gold==sigs
            c["empty_valid"]+=bool(gold) and not sigs;c["ood_nonempty"]+=not gold and bool(sigs)
            continue
        sigs={z.signature for z in e["trees"]};groups=e["groups"];c["included"]+=bool(gold) and gold<=sigs
        c["representable"]+=bool(gold) and bool(target_index(recovery_options(t,e),gold))
        c["empty_valid"]+=bool(gold) and not sigs;c["ood_nonempty"]+=not gold and bool(sigs)
        c["limit"]+=e["reason"] not in (None,"no_complete_parse");c["groups_total"]+=len(groups)
        c["max_groups"]=max(c["max_groups"],len(groups));c["max_trees"]=max(c["max_trees"],len(sigs));c["operations_total"]+=e["operations"] or 0
    return dict(c)

def set_samples(rows,envs):
    xs=[];c=Counter()
    for (r,t,g),e in zip(rows,envs):
        if e is None or not e["groups"]:c["no_competing_options"]+=1;continue
        opt=recovery_options(t,e);s=SetExample.from_options(opt,r["gold"]);xs.append(s);c["exact_target" if s.target else "reject_target"]+=1
    return xs,dict(c)

def cache_options(rows,envs,reviewer):
    return [None if e is None else (o,reviewer.scores(o)) for (_,t,_),e in zip(rows,envs) for o in [None if e is None else recovery_options(t,e)]]

def review_predict(rows,prep,envs,options,policy):
    return [known if e is None else reviewed_result(t,e,op[0],op[1],policy) for (_,t,_),(known,_,_),e,op in zip(rows,prep,envs,options)]

def reduce_env(env,groups):
    groups=tuple(groups);sigs={t.signature for _,ts in groups for t in ts}
    # Remove absent groups from BOTH forest arguments. Preserve only visible
    # groups for downstream features; no reference list of removed parses.
    return {**env,"groups":groups,"trees":tuple(t for t in env["trees"] if t.signature in sigs)}

def variants(t,gold,env,opt,p,reviewer,review_policy):
    if env is None or not env["groups"]:return []
    gold=set(gold);out=[];seen=set();groups=env["groups"]
    def add(kind,e,o,pr,j):
        if not j:return
        key=(tuple(g[0] for g in e["groups"]),o[j][0])
        if kind!="ordinary":
            if key in seen:return
            seen.add(key)
        out.append({"kind":kind,"keys":recovery_guard_features(t,e,o,pr,j,review_policy),
            "candidate":o[j][0],"label":int(set(o[j][0])==gold),"review_accept":review_policy.decide(pr)==j})
    def choose(gs):return target_index(opt,{x.signature for _,ts in gs for x in ts})
    add("ordinary",env,opt,p,review_policy.decide(p));idx=target_index(opt,gold)
    if idx:
        wanted=[g for g in groups if all(z.signature in gold for z in g[1])];spurious=[g for g in groups if g not in wanted]
        add("complete",env,opt,p,idx)
        for g in wanted:
            if len(wanted)>1:add("omitted",env,opt,p,choose([z for z in wanted if z!=g]))
            e=reduce_env(env,[z for z in groups if z!=g]);o=recovery_options(t,e);pr=reviewer.scores(o)
            if len(o)>1:add("blind_gold_removed",e,o,pr,max(range(1,len(o)),key=lambda i:pr[i]))
        for g in spurious:
            add("added",env,opt,p,choose(wanted+[g]));add("substitute",env,opt,p,choose([g]))
            e=reduce_env(env,[z for z in groups if z!=g]);o=recovery_options(t,e);pr=reviewer.scores(o)
            add("blind_irrelevant_removed",e,o,pr,target_index(o,gold))
    else:add("unsupported" if gold else "ood_competing",env,opt,p,max(range(1,len(opt)),key=lambda i:p[i]))
    return out

def all_variants(rows,envs,opts,reviewer,policy):
    return [variants(t,r["gold"],e,*op,reviewer,policy) if op is not None else [] for (r,t,g),e,op in zip(rows,envs,opts)]

def guard_samples(vs):
    out=[];c=Counter()
    for rows in vs:
        for v in rows:
            out.append(GuardSample(v["keys"],v["label"],1/len(rows)));c[v["kind"]]+=1;c["positive" if v["label"] else "negative"]+=1
        c["sentences"]+=bool(rows)
    return out,dict(c)

def natural(rows,prep,envs,opts,review_policy,model,guard):
    out=[]
    for (_,t,_),(known,_,_),e,op in zip(rows,prep,envs,opts):
        if e is None:out.append({**known,"upstream_status":known["status"],"guard_score":None,"envelope_sources":None,"old_role_count":None,"independent_role_count":None})
        else:out.append(recovery_result(t,e,*op,review_policy,model,guard))
    return out

def stress(vs,guard=None,policy=None):
    c=Counter();by={}
    for rows in vs:
        for v in rows:
            if v["kind"]=="ordinary":continue
            accepted=v["review_accept"] if guard is None else policy.accepts(guard.score(v["keys"]))
            k="positive" if v["label"] else "negative"
            for ct in (c,by.setdefault(v["kind"],Counter())):ct[k]+=1;ct[k+"_accepted"]+=accepted
    def obj(x):
        d={k:x[k] for k in ("positive","negative","positive_accepted","negative_accepted")}
        for k in ("positive","negative"):d[k+"_rate"]=d[k+"_accepted"]/d[k] if d[k] else None
        return d
    return {**obj(c),"types":{k:obj(v) for k,v in sorted(by.items())}}

def check_policy(m,s):
    return feasible(m) and s["negative"]>0 and s["negative_rate"]<=.10

def cli_checks(rows,res):
    picks={};env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));out=[]
    for (r,t,g),o in zip(rows,res):picks.setdefault((o["status"],o["source"],o["reason"]),(r,o))
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","recover-scope-set","--grammar",str(GRAMMAR),
            "--contract",str(CONTRACT),"--generator",str(GENERATOR),"--checkpoint",str(OUT),"--text",r["text"]],env=env,capture_output=True,text=True)
        actual=json.loads(p.stdout) if p.stdout else {}
        out.append({"id":r["id"],"pass":p.returncode==(0 if o["status"]=="proposed" else 4)
            and all(actual.get(k)==v for k,v in o.items()) and not {"state","initial","terminal","trace"}&set(actual)})
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");a=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract)
    gen=ContextProposer.from_object(load(GENERATOR));rev=StructuredProposer.from_object(load(OLD_REVIEW));oldguard=CompletenessGuard.from_object(load(OLD_GUARD))
    gh,grh=_digest(gen.to_object()),_digest(grammar.to_object())
    if gen.grammar_sha256!=grh or rev.generator_sha256!=gh or oldguard.reviewer_sha256!=_digest(rev.to_object()):raise ValueError("Frozen chain mismatch")
    rows=load_rows();report={"schema":1,"experiment":"E-026","corpus_sha256":_digest(load(DATA)),"generator_sha256":gh,
        "frozen_review_sha256":_digest(rev.to_object()),"frozen_guard_sha256":_digest(oldguard.to_object()),
        "splits":{s:len(q) for s,q in rows.items()},"seeds":list(SEEDS),"targets":{"risk_max":.1,"ood_max":.1,"false_unique_max":.1,
            "stress_negative_rate_max":.1,"stress_positive_rate_min":.5,"coverage_min":.5,"union_oracle_gain_min":1}}
    tr,tc=role_samples(rows["gen_train"],True);va,vc=role_samples(rows["gen_validation"],False)
    trials=[];select=[]
    print("roles",tc,vc,flush=True)
    for seed in SEEDS:
        model,ep,h,w=train_roles(tr,va,seed=seed,epochs=ROLE_EPOCHS,rate=ROLE_RATE);ce=h[ep]["validation_bce"]
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});select.append((ce,seed,model,ep,w))
        print("role trial",seed,ep,ce,flush=True)
    _,seed,model,ep,weights=min(select,key=lambda x:x[:2])
    gv=rows["gen_validation"];gp=prepare(gv,decl,gen,model);grid=[]
    for th in (.35,.45,.55,.65,.75,.85,.9,.95):
        e=make_env(gv,gp,th,"union");m=envelope_metrics(gv,gp,e);grid.append((th,m))
    # First recover gold sets; among ties penalize overflow, OOD envelopes and size.
    th,mc=max(grid,key=lambda x:(x[1]["representable"],-x[1]["limit"],-x[1]["ood_nonempty"],-x[1]["groups_total"],x[0]))
    report["independent"]={"train":tc,"validation":vc,"seed":seed,"epoch":ep,"parameters":model.parameter_count,"weights":list(weights),
        "epochs":ROLE_EPOCHS,"rate":ROLE_RATE,"trials":trials,"threshold":th,"threshold_grid":[{"threshold":t,"union":m} for t,m in grid]}
    print("threshold",th,mc,flush=True)
    # Each component's fit/validation rows are disjoint from the others.
    prep={};envs={}
    for s in ("review_train","review_validation","guard_train","guard_validation","calibration"):
        prep[s]=prepare(rows[s],decl,gen,model);envs[s]=make_env(rows[s],prep[s],th,"union")
    tr,tc=set_samples(rows["review_train"],envs["review_train"]);va,vc=set_samples(rows["review_validation"],envs["review_validation"])
    trials=[];select=[];print("review",tc,vc,flush=True)
    for seed in SEEDS:
        m,ep,h=train_sets(tr,va,mode="structured",seed=seed,epochs=REVIEW_EPOCHS,rate=REVIEW_RATE);ce=h[ep]["validation_ce"]
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});select.append((ce,seed,m,ep))
    _,seed,reviewer,ep=min(select,key=lambda x:x[:2])
    ro={s:cache_options(rows[s],envs[s],reviewer) for s in prep}
    grid=[]
    for pol in (SetPolicy(c,m) for c in (.2,.3,.4,.5,.6,.7,.8,.9) for m in (0.,.05)):
        m=plus_metrics(rows["review_validation"],review_predict(rows["review_validation"],prep["review_validation"],envs["review_validation"],ro["review_validation"],pol));grid.append((pol,m))
    pol,rm=max(grid,key=lambda x:(x[1]["supported_exact"],-x[1]["wrong_set"],-x[1]["ambiguous_to_unique"],x[0].confidence,x[0].margin))
    report["reviewer"]={"train":tc,"validation":vc,"seed":seed,"epoch":ep,"parameters":reviewer.parameter_count,"epochs":REVIEW_EPOCHS,"rate":REVIEW_RATE,
        "trials":trials,"policy":pol.to_object(),"policy_grid":[{"policy":p.to_object(),"metrics":m} for p,m in grid]}
    print("review policy",pol,rm,flush=True)
    vs={s:all_variants(rows[s],envs[s],ro[s],reviewer,pol) for s in ("guard_train","guard_validation","calibration")}
    tr,tc=guard_samples(vs["guard_train"]);va,vc=guard_samples(vs["guard_validation"]);trials=[];select=[]
    print("guard",tc,vc,flush=True)
    for seed in SEEDS:
        m,ep,h=train_guard(tr,va,mode="competitive",seed=seed,epochs=GUARD_EPOCHS,rate=GUARD_RATE);ce=h[ep]["validation_bce"]
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});select.append((ce,seed,m,ep))
    _,seed,guard,ep=min(select,key=lambda x:x[:2]);grid=[]
    for gp in [GuardPolicy(t) for t in (.3,.4,.5,.6,.7,.8,.85,.9,.95,.98,.99)]+[GuardPolicy(1.,True)]:
        m=plus_metrics(rows["calibration"],natural(rows["calibration"],prep["calibration"],envs["calibration"],ro["calibration"],pol,guard,gp));s=stress(vs["calibration"],guard,gp);grid.append((gp,m,s))
    valid=[x for x in grid if check_policy(x[1],x[2])]
    if not valid:raise ValueError("No feasible guard policy even with abstention")
    gp,cm,cs=max(valid,key=lambda x:(x[1]["supported_exact"],x[2]["positive_accepted"],-x[2]["negative_accepted"],x[0].threshold))
    ck=RecoveryProposer(model,th,reviewer,pol,guard,gp,gh,grh);sha=write_or_verify(OUT,ck.to_object(),a.write_report)
    report["guard"]={"train":tc,"validation":vc,"seed":seed,"epoch":ep,"parameters":len(guard.w)+1,
        "epochs":GUARD_EPOCHS,"rate":GUARD_RATE,"trials":trials,"policy":gp.to_object(),"calibration":cm,"calibration_stress":cs,
        "grid":[{"policy":p.to_object(),"metrics":m,"stress":s,"feasible":check_policy(m,s)} for p,m,s in grid],"checkpoint_sha256":sha}
    print("guard policy",gp,cm,cs,flush=True)
    # All learned choices finalized before test inference.
    test=rows["test"];tp=prepare(test,decl,gen,model);te={m:make_env(test,tp,th,m) for m in ("old","independent","union")}
    report["envelopes"]={m:envelope_metrics(test,tp,e) for m,e in te.items()}
    oracle={m:[] for m in te};raw={m:[] for m in te};gain=Counter()
    for j,((r,t,g),(known,_,_)) in enumerate(zip(test,tp)):
        ok={}
        for mode,e in te.items():
            en=e[j]
            if en is None:oracle[mode].append(known);raw[mode].append(known);ok[mode]=bool(r["gold"]) and known["signatures"]==r["gold"];continue
            o=recovery_options(t,en);i=target_index(o,r["gold"]);sig=set(o[i][0]);trees=tuple(z for z in en["trees"] if z.signature in sig)
            oracle[mode].append(result(t,trees,"oracle_unrepresentable"));raw[mode].append(result(t,en["trees"],en["reason"]));ok[mode]=bool(i)
        if r["gold"]:
            gain["union_gain_over_old"]+=ok["union"] and not ok["old"];gain["union_loss_from_old"]+=ok["old"] and not ok["union"]
            gain["neither_individually_but_union"]+=ok["union"] and not ok["old"] and not ok["independent"]
            gain["neither_individually_nor_union"]+=not ok["union"] and not ok["old"] and not ok["independent"]
    report["oracle_comparison"]=dict(gain);report["oracle"]={m:plus_metrics(test,res) for m,res in oracle.items()}
    report["raw_envelope"]={m:plus_metrics(test,res) for m,res in raw.items()}
    old25=[oldguard.propose(grammar,contract,gen,rev,r["text"]) for r,t,g in test]
    old24=[rev.propose(grammar,contract,gen,r["text"]) for r,t,g in test]
    top=cache_options(test,te["union"],reviewer);no_guard=review_predict(test,tp,te["union"],top,pol)
    final=natural(test,tp,te["union"],top,pol,guard,gp);tvs=all_variants(test,te["union"],top,reviewer,pol)
    m=plus_metrics(test,final);s=stress(tvs,guard,gp);checks=cli_checks(test,final)
    if not all(x["pass"] for x in checks):raise ValueError("CLI mismatch")
    report["test"]={"E024":plus_metrics(test,old24),"E025":plus_metrics(test,old25),"union_review_only":plus_metrics(test,no_guard),
        "union_guard":m,"review_stress":stress(tvs),"guard_stress":s,"cli":checks}
    report["target_pass"]=check_policy(m,s) and m["supported_coverage"]>=.5 and (s["positive_rate"] or 0)>=.5 and report["envelopes"]["union"]["representable"]>report["envelopes"]["old"]["representable"]
    report["new_exact_over_E025"]=sum(bool(r["gold"]) and fn["signatures"]==r["gold"] and old["signatures"]!=r["gold"] for (r,_,_),fn,old in zip(test,final,old25))
    report["lost_exact_from_E025"]=sum(bool(r["gold"]) and old["signatures"]==r["gold"] and fn["signatures"]!=r["gold"] for (r,_,_),fn,old in zip(test,final,old25))
    cases={"schema":1,"experiment":"E-026","rows":[]}
    def short(res):return {k:res.get(k) for k in ("status","reason","signatures","guard_score","envelope_sources")}
    for j,(r,t,g) in enumerate(test):
        cases["rows"].append({"id":r["id"],"text":r["text"],"gold":r["gold"],"topology":r["topology"],
            "oracle":{k:oracle[k][j]["signatures"] for k in te},"envelopes":{k:raw[k][j]["signatures"] for k in te},
            "predictions":{"E024":short(old24[j]),"E025":short(old25[j]),"review_only":short(no_guard[j]),"guard":short(final[j])},
            "stress":[{"kind":v["kind"],"candidate":list(v["candidate"]),"label":v["label"],"review_accept":v["review_accept"],"guard_score":guard.score(v["keys"])} for v in tvs[j] if v["kind"]!="ordinary"]})
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print("envelopes",report["envelopes"],"gain",report["oracle_comparison"],flush=True)
    print("test",report["test"],"target",report["target_pass"],"net exact",report["new_exact_over_E025"],report["lost_exact_from_E025"],flush=True)
if __name__=="__main__":main()
