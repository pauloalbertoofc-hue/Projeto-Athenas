"""E-027 local invariant spans, learned frame gate, held-out topology and lexical foils."""
from __future__ import annotations
import argparse,json,os,sys,subprocess
from collections import Counter
from dataclasses import replace
from random import Random
from athenas_zero import OperatorGrammar,TemporalContract,ContextProposer,RecoveryProposer,SetExample,SetPolicy,train_sets,flat_tokens
from athenas_zero.implicit_scope import ROLES,CONNECTORS,MAX_SPAN,chart_result,declared_roles,valid_role
from athenas_zero.structured_scope import review_envelope,declared_result,target_index,reviewed_result,result
from athenas_zero.completeness import GuardSample,GuardPolicy,train_guard
from athenas_zero.recovery import RoleExample,role_features,train_roles,independent_cache,envelope
from athenas_zero.factor_scope import (FrameGate,FactorScopeProposer,local_features,frame_features,build_support,factor_cache,
    factor_envelope,factor_options,factor_guard_features,factor_result)
from athenas_zero.portuguese import _digest
from train_structured_scope import ROOT,GRAMMAR,CONTRACT,GENERATOR,load,plus_metrics
from train_implicit_scope import feasible
from train_factored_events import write_or_verify

DATA=ROOT/"data/factor_scope_pt_v1/sentences.json"
OLD=ROOT/"models/recovery_pt_v1/recovery_v1.json"
OUT=ROOT/"models/factor_scope_pt_v1/factor_scope_v1.json";REPORT=ROOT/"experiments/results/factor_scope_v1.json";CASES=ROOT/"experiments/results/factor_scope_cases_v1.json"
SPLITS=("gen_train","review_train","guard_train","gen_validation","review_validation","guard_validation","calibration","test")
SEEDS=(17,29);ROLE_EPOCHS=18;ROLE_RATE=.65;REVIEW_EPOCHS=22;REVIEW_RATE=.35;GUARD_EPOCHS=32;GUARD_RATE=.6
def load_rows():
    out={s:[] for s in SPLITS};seen=set();ids=set();owners={};forms={}
    for r in load(DATA)["rows"]:
        s=r["split"];t=flat_tokens(r["text"])
        if t in seen or r["id"] in ids or owners.setdefault(r["group"],s)!=s:raise ValueError("Split leakage")
        seen.add(t);ids.add(r["id"]);g={}
        if (r["topology"]=="novel" and s!="test") or (r["topology"]=="challenge" and s!="calibration"):raise ValueError("Topology leakage")
        for i,j,k in r["roles"]:
            if not 0<=i<j<=len(t) or j-i>MAX_SPAN or any(w in CONNECTORS for w in t[i:j]) or not valid_role(t[i:j],k):raise ValueError("Invalid annotation")
            if not r["declared_control"] and forms.setdefault(t[i:j],s)!=s:raise ValueError("Role surface leakage")
            g.setdefault((i,j),set()).add(k)
        g={ij:tuple(k for k in ROLES if k in rs) for ij,rs in g.items()}
        if chart_result(t,g)["signatures"]!=r["gold"]:raise ValueError("Authored gold disagrees with chart "+r["id"])
        out[s].append((r,t,g))
    return out

def role_samples(rows,training,context):
    pos=[];hard=[];neg=[]
    for r,t,g in rows:
        if r["declared_control"]:continue
        for i in range(len(t)):
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                if t[j-1] in CONNECTORS:break
                s=RoleExample(role_features(t,i,j) if context else local_features(t,i,j),g.get((i,j),()))
                if s.labels:pos.append(s)
                elif (i==0 or t[i-1] in CONNECTORS) and (j==len(t) or t[j] in CONNECTORS):hard.append(s)
                else:neg.append(s)
    # Include every full segment negative and independently sample residual negatives.
    use=Random(17).sample(neg,min(len(neg),3*len(pos))) if training else neg
    return pos+hard+use,{"positive":len(pos),"hard_negative":len(hard),"other_negative_available":len(neg),"other_negative_used":len(use),
                         "multi_label":sum(len(p.labels)>1 for p in pos),"role_counts":dict(Counter(k for p in pos for k in p.labels))}

def prepare(rows,decl,model,gate,context=False):
    ans=[]
    for r,t,g in rows:
        known=declared_result(t,decl)
        if known["signatures"] or known["reason"]!="no_complete_parse":ans.append((known,None,None));continue
        ans.append((known,factor_cache(t,decl,model,gate,context=context),None))
    return ans

def make_env(rows,prepared,th,gate_th,mode):
    return [None if c is None else factor_envelope(t,c,th,gate_th,mode) for (_,t,_),(_,c,_) in zip(rows,prepared)]

def envelope_metrics(rows,prepared,envs):
    c=Counter({k:0 for k in ("valid","ood","included","representable","empty_valid","ood_nonempty","limit","groups_total","max_groups","max_trees","operations_total")})
    for (r,t,g),(known,_,_),e in zip(rows,prepared,envs):
        gold=set(r["gold"]);c["valid"]+=bool(gold);c["ood"]+=not gold
        if e is None:
            sigs=set(known["signatures"]);c["included"]+=bool(gold) and gold<=sigs;c["representable"]+=bool(gold) and gold==sigs
            c["empty_valid"]+=bool(gold) and not sigs;c["ood_nonempty"]+=not gold and bool(sigs)
            continue
        sigs={z.signature for z in e["trees"]};groups=e["groups"];c["included"]+=bool(gold) and gold<=sigs
        c["representable"]+=bool(gold) and bool(target_index(factor_options(t,e),gold))
        c["empty_valid"]+=bool(gold) and not sigs;c["ood_nonempty"]+=not gold and bool(sigs)
        c["limit"]+=e["reason"] not in (None,"no_complete_parse");c["groups_total"]+=len(groups)
        c["max_groups"]=max(c["max_groups"],len(groups));c["max_trees"]=max(c["max_trees"],len(sigs));c["operations_total"]+=e["operations"] or 0
    return dict(c)

def set_samples(rows,envs):
    xs=[];c=Counter()
    for (r,t,g),e in zip(rows,envs):
        if e is None or not e["groups"]:c["no_competing_options"]+=1;continue
        opt=factor_options(t,e);s=SetExample.from_options(opt,r["gold"]);xs.append(s);c["exact_target" if s.target else "reject_target"]+=1
    return xs,dict(c)

def cache_options(rows,envs,reviewer):
    return [None if e is None else (o,reviewer.scores(o)) for (_,t,_),e in zip(rows,envs) for o in [None if e is None else factor_options(t,e)]]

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
        out.append({"kind":kind,"keys":factor_guard_features(t,e,o,pr,j,review_policy),
            "candidate":o[j][0],"label":int(set(o[j][0])==gold),"review_accept":review_policy.decide(pr)==j})
    def choose(gs):return target_index(opt,{x.signature for _,ts in gs for x in ts})
    add("ordinary",env,opt,p,review_policy.decide(p));idx=target_index(opt,gold)
    if idx:
        wanted=[g for g in groups if all(z.signature in gold for z in g[1])];spurious=[g for g in groups if g not in wanted]
        add("complete",env,opt,p,idx)
        for g in wanted:
            if len(wanted)>1:add("omitted",env,opt,p,choose([z for z in wanted if z!=g]))
            e=reduce_env(env,[z for z in groups if z!=g]);o=factor_options(t,e);pr=reviewer.scores(o)
            if len(o)>1:add("blind_gold_removed",e,o,pr,max(range(1,len(o)),key=lambda i:pr[i]))
        for g in spurious:
            add("added",env,opt,p,choose(wanted+[g]));add("substitute",env,opt,p,choose([g]))
            e=reduce_env(env,[z for z in groups if z!=g]);o=factor_options(t,e);pr=reviewer.scores(o)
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
        if e is None:out.append({**known,"upstream_status":known["status"],"guard_score":None,"lexical_role_count":None,"frame_supported_spans":None})
        else:out.append(factor_result(t,e,*op,review_policy,model,guard))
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

def check_policy(m,s,strata):
    # Do not let an aggregate average hide blind completeness failures or
    # known-verb/incompatible-object errors.
    blind=s["types"].get("blind_gold_removed")
    return (feasible(m) and s["negative"]>0 and s["negative_rate"]<=.10
        and (blind is None or blind["negative_rate"]<=.10)
        and all(feasible(strata[k]) for k in ("foil_pair","foil_object") if k in strata))


def cli_checks(rows,res):
    picks={};env=dict(os.environ,PYTHONPATH=str(ROOT/"src"));out=[]
    for (r,t,g),o in zip(rows,res):picks.setdefault((o["status"],o["source"],o["reason"]),(r,o))
    for r,o in picks.values():
        p=subprocess.run([sys.executable,"-m","athenas_zero","factor-scope-set","--grammar",str(GRAMMAR),
            "--contract",str(CONTRACT),"--checkpoint",str(OUT),"--text",r["text"]],env=env,capture_output=True,text=True)
        actual=json.loads(p.stdout) if p.stdout else {}
        out.append({"id":r["id"],"pass":p.returncode==(0 if o["status"]=="proposed" else 4)
            and all(actual.get(k)==v for k,v in o.items()) and not {"state","initial","terminal","trace"}&set(actual)})
    return out


def frame_samples(rows):
    by={}
    positives=[]
    for r,t,g in rows:
        if r["declared_control"]:continue
        for i in range(len(t)):
            for j in range(i+1,min(len(t),i+MAX_SPAN)+1):
                w=t[i:j]
                if w[-1] in CONNECTORS:break
                f=frame_features(w)
                if f is None:continue
                y=int("event" in g.get((i,j),()))
                if w in by and by[w][1]!=y:raise ValueError("Nonlocal event label "+str(w))
                by[w]=(f,y)
                if y:positives.append(w)
    xs=[GuardSample(f,y) for f,y in by.values()]
    return xs,build_support(positives),{"surfaces":len(xs),"positive":sum(x.label for x in xs),"negative":sum(not x.label for x in xs)}

def strata_metrics(rows,results):
    labels=sorted({r["topology"] for r,_,_ in rows});out={}
    for k in labels:
        ix=[i for i,(r,_,_) in enumerate(rows) if r["topology"]==k]
        out[k]=plus_metrics([rows[i] for i in ix],[results[i] for i in ix])
    return out

def envelope_strata(rows,prepared,envs):
    out={}
    for k in sorted({r["topology"] for r,_,_ in rows}):
        ix=[i for i,(r,_,_) in enumerate(rows) if r["topology"]==k]
        out[k]=envelope_metrics([rows[i] for i in ix],[prepared[i] for i in ix],[envs[i] for i in ix])
    return out

def cli_checks_factor(rows,res):
    return cli_checks(rows,res)

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--write-report",action="store_true");a=ap.parse_args()
    grammar=OperatorGrammar.from_object(load(GRAMMAR));contract=TemporalContract.from_object(load(CONTRACT));decl=declared_roles(grammar,contract)
    gen=ContextProposer.from_object(load(GENERATOR));old=RecoveryProposer.from_object(load(OLD));gh,grh=_digest(gen.to_object()),_digest(grammar.to_object())
    if old.generator_sha256!=gh or old.grammar_sha256!=grh:raise ValueError("Frozen chain mismatch")
    rows=load_rows()
    report={"schema":1,"experiment":"E-027","corpus_sha256":_digest(load(DATA)),"frozen_recovery_sha256":_digest(old.to_object()),
        "splits":{s:len(q) for s,q in rows.items()},"seeds":list(SEEDS),
        "targets":{"risk_max":.1,"ood_max":.1,"false_unique_max":.1,"foil_pair_ood_max":.1,"foil_object_ood_max":.1,
            "stress_negative_max":.1,"blind_gold_removed_max":.1,"stress_positive_min":.5,"coverage_min":.5,"novel_coverage_min":.5}}
    ft,support,tm=frame_samples(rows["gen_train"]);fv,_,vm=frame_samples(rows["gen_validation"])
    choices=[];trials=[];print("frame",tm,vm,"support",len(support),flush=True)
    for seed in SEEDS:
        m,ep,h=train_guard(ft,fv,mode="competitive",seed=seed,epochs=25,rate=.5)
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});choices.append((h[ep]["validation_bce"],seed,m,ep))
    _,sd,fmodel,epoch=min(choices,key=lambda x:x[:2]);gate=FrameGate(fmodel,support,.5)
    report["frame"]={"train":tm,"validation":vm,"support":len(support),"parameters":len(fmodel.w)+1,"seed":sd,"epoch":epoch,"trials":trials}
    models={};report["roles"]={}
    for mode in ("context","local"):
        tr,tc=role_samples(rows["gen_train"],True,mode=="context");va,vc=role_samples(rows["gen_validation"],False,mode=="context")
        choices=[];trials=[];print("roles",mode,tc,vc,flush=True)
        for seed in SEEDS:
            m,ep,h,w=train_roles(tr,va,seed=seed,epochs=ROLE_EPOCHS,rate=ROLE_RATE)
            trials.append({"seed":seed,"epoch":ep,"history":list(h)});choices.append((h[ep]["validation_bce"],seed,m,ep,w))
            print("role trial",mode,seed,ep,h[ep]["validation_bce"],flush=True)
        _,sd,m,ep,w=min(choices,key=lambda x:x[:2]);models[mode]=m
        report["roles"][mode]={"train":tc,"validation":vc,"seed":sd,"epoch":ep,"weights":list(w),"parameters":m.parameter_count,
            "epochs":ROLE_EPOCHS,"rate":ROLE_RATE,"trials":trials}
    gv=rows["gen_validation"];prepared={m:prepare(gv,decl,role,gate,m=="context") for m,role in models.items()}
    role_policies={};report["generation_grid"]={}
    for mode in ("context","local","score","factor"):
        p=prepared["context" if mode=="context" else "local"];grid=[]
        for th in (.35,.45,.55,.65,.75,.85,.9,.95):
            for gth in ((0.,) if mode in ("context","local") else (.3,.5,.7,.85,.95)):
                e=make_env(gv,p,th,gth,mode);met=envelope_metrics(gv,p,e);grid.append((th,gth,met))
        th,gth,met=max(grid,key=lambda x:(x[2]["representable"],-x[2]["limit"],-x[2]["ood_nonempty"],-x[2]["groups_total"],x[0],x[1]))
        role_policies[mode]=(th,gth);report["generation_grid"][mode]={"role_threshold":th,"frame_threshold":gth,
            "validation":met,"grid":[{"role_threshold":a,"frame_threshold":b,"metrics":c} for a,b,c in grid]}
        print("generator policy",mode,th,gth,met,flush=True)
    th,gth=role_policies["factor"];gate=replace(gate,threshold=gth);model=models["local"]
    prep={};envs={}
    for s in ("review_train","review_validation","guard_train","guard_validation","calibration"):
        prep[s]=prepare(rows[s],decl,model,gate);envs[s]=make_env(rows[s],prep[s],th,gth,"factor")
    tr,tc=set_samples(rows["review_train"],envs["review_train"]);va,vc=set_samples(rows["review_validation"],envs["review_validation"])
    choices=[];trials=[];print("review",tc,vc,flush=True)
    for seed in SEEDS:
        m,ep,h=train_sets(tr,va,mode="structured",seed=seed,epochs=REVIEW_EPOCHS,rate=REVIEW_RATE)
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});choices.append((h[ep]["validation_ce"],seed,m,ep))
    _,sd,reviewer,ep=min(choices,key=lambda x:x[:2]);ro={s:cache_options(rows[s],envs[s],reviewer) for s in prep}
    grid=[]
    for pol in (SetPolicy(c,m) for c in (.2,.3,.4,.5,.6,.7,.8,.9) for m in (0.,.05)):
        m=plus_metrics(rows["review_validation"],review_predict(rows["review_validation"],prep["review_validation"],envs["review_validation"],ro["review_validation"],pol));grid.append((pol,m))
    pol,rm=max(grid,key=lambda x:(x[1]["supported_exact"],-x[1]["wrong_set"],-x[1]["ambiguous_to_unique"],x[0].confidence,x[0].margin))
    report["reviewer"]={"train":tc,"validation":vc,"seed":sd,"epoch":ep,"parameters":reviewer.parameter_count,"trials":trials,
        "policy":pol.to_object(),"policy_grid":[{"policy":p.to_object(),"metrics":m} for p,m in grid]}
    print("review policy",pol,rm,flush=True)
    vs={s:all_variants(rows[s],envs[s],ro[s],reviewer,pol) for s in ("guard_train","guard_validation","calibration")}
    tr,tc=guard_samples(vs["guard_train"]);va,vc=guard_samples(vs["guard_validation"])
    choices=[];trials=[];print("guard",tc,vc,flush=True)
    for seed in SEEDS:
        m,ep,h=train_guard(tr,va,mode="competitive",seed=seed,epochs=GUARD_EPOCHS,rate=GUARD_RATE)
        trials.append({"seed":seed,"epoch":ep,"history":list(h)});choices.append((h[ep]["validation_bce"],seed,m,ep))
    _,sd,guard,ep=min(choices,key=lambda x:x[:2]);grid=[]
    for gp in [GuardPolicy(t) for t in (.3,.4,.5,.6,.7,.8,.85,.9,.95,.98,.99)]+[GuardPolicy(1.,True)]:
        pred=natural(rows["calibration"],prep["calibration"],envs["calibration"],ro["calibration"],pol,guard,gp)
        m=plus_metrics(rows["calibration"],pred);s=stress(vs["calibration"],guard,gp);st=strata_metrics(rows["calibration"],pred)
        grid.append((gp,m,s,st))
    valid=[x for x in grid if check_policy(x[1],x[2],x[3])]
    if not valid:raise ValueError("No feasible policy including abstain")
    gp,cm,cs,cst=max(valid,key=lambda x:(x[1]["supported_exact"],x[3]["challenge"]["supported_exact"],x[2]["positive_accepted"],-x[2]["negative_accepted"],x[0].threshold))
    ck=FactorScopeProposer(model,th,gate,reviewer,pol,guard,gp,grh);sha=write_or_verify(OUT,ck.to_object(),a.write_report)
    report["guard"]={"train":tc,"validation":vc,"seed":sd,"epoch":ep,"parameters":len(guard.w)+1,"trials":trials,
        "policy":gp.to_object(),"calibration":cm,"calibration_stress":cs,"calibration_strata":cst,
        "grid":[{"policy":p.to_object(),"metrics":m,"stress":s,"strata":st,"feasible":check_policy(m,s,st)} for p,m,s,st in grid],
        "checkpoint_sha256":sha}
    print("guard policy",gp,cm,cs,flush=True)
    # All choices finalized before preparing test predictions.
    test=rows["test"];tp={m:prepare(test,decl,role,gate,m=="context") for m,role in models.items()}
    te={m:make_env(test,tp["context" if m=="context" else "local"],*role_policies[m],m) for m in role_policies}
    # Frozen E-026 generation comparison using the same test, without altering its weights or policy.
    oldprep=[];olde=[]
    for r,t,g in test:
        known=declared_result(t,decl)
        if known["signatures"] or known["reason"]!="no_complete_parse":oldprep.append((known,None,None));olde.append(None)
        else:
            env=review_envelope(t,decl,gen);ac=independent_cache(t,decl,old.independent)
            oldprep.append((known,env,ac));olde.append(envelope(t,env,ac,old.threshold,"union"))
    te["E026"]=olde
    def prepared_for(k):return oldprep if k=="E026" else tp["context" if k=="context" else "local"]
    def options_for(t,en,mode):
        if mode=="E026":
            from athenas_zero.recovery import recovery_options
            return recovery_options(t,en)
        return factor_options(t,en)
    # Generic envelope metric: exact representability is whether gold is a
    # union of full groups. Independent of the chosen option features.
    def env_metrics_for(rows,p,es):
        c=Counter({"valid":0,"ood":0,"included":0,"representable":0,"empty_valid":0,"ood_nonempty":0,"limit":0,"groups_total":0,"max_groups":0,"max_trees":0,"operations_total":0})
        for (r,t,g),(known,_,_),en in zip(rows,p,es):
            gold=set(r["gold"]);c["valid"]+=bool(gold);c["ood"]+=not gold
            if en is None:sigs=set(known["signatures"]);representable=gold==sigs
            else:
                sigs={z.signature for z in en["trees"]};union={z.signature for _,ts in en["groups"] if all(z.signature in gold for z in ts) for z in ts}
                representable=gold==union;c["groups_total"]+=len(en["groups"]);c["max_groups"]=max(c["max_groups"],len(en["groups"]))
                c["max_trees"]=max(c["max_trees"],len(sigs));c["operations_total"]+=en["operations"] or 0
                c["limit"]+=en["reason"] not in (None,"no_complete_parse")
            c["included"]+=bool(gold) and gold<=sigs;c["representable"]+=bool(gold) and representable
            c["empty_valid"]+=bool(gold) and not sigs;c["ood_nonempty"]+=not gold and bool(sigs)
        return dict(c)
    report["envelopes"]={m:env_metrics_for(test,prepared_for(m),e) for m,e in te.items()}
    report["envelope_strata"]={}
    for m in te:
        d={}
        for k in sorted({r["topology"] for r,_,_ in test}):
            ix=[i for i,(r,_,_) in enumerate(test) if r["topology"]==k]
            d[k]=env_metrics_for([test[i] for i in ix],[prepared_for(m)[i] for i in ix],[te[m][i] for i in ix])
        report["envelope_strata"][m]=d
    prior=[old.propose(grammar,contract,gen,r["text"]) for r,_,_ in test]
    e=te["factor"];p=tp["local"];o=cache_options(test,e,reviewer)
    rev=review_predict(test,p,e,o,pol);fn=natural(test,p,e,o,pol,guard,gp);tvs=all_variants(test,e,o,reviewer,pol)
    m=plus_metrics(test,fn);s=stress(tvs,guard,gp);st=strata_metrics(test,fn);checks=cli_checks_factor(test,fn)
    if not all(x["pass"] for x in checks):raise ValueError("CLI mismatch")
    report["test"]={"E026":plus_metrics(test,prior),"review_only":plus_metrics(test,rev),"factor":m,
        "strata":{"E026":strata_metrics(test,prior),"review_only":strata_metrics(test,rev),"factor":st},
        "review_stress":stress(tvs),"guard_stress":s,"cli":checks}
    report["target_pass"]=check_policy(m,s,st) and m["supported_coverage"]>=.5 and st["novel"]["supported_coverage"]>=.5 and (s["positive_rate"] or 0)>=.5
    report["new_exact_over_E026"]=sum(bool(r["gold"]) and f["signatures"]==r["gold"] and prev["signatures"]!=r["gold"] for (r,_,_),f,prev in zip(test,fn,prior))
    report["lost_exact_from_E026"]=sum(bool(r["gold"]) and prev["signatures"]==r["gold"] and f["signatures"]!=r["gold"] for (r,_,_),f,prev in zip(test,fn,prior))
    cases={"schema":1,"experiment":"E-027","rows":[]}
    def short(res):return {k:res.get(k) for k in ("status","reason","signatures","guard_score")}
    for j,(r,t,g) in enumerate(test):
        envs_out={};oracle={}
        for mode,es in te.items():
            en=es[j]
            if en is None:
                sig=prepared_for(mode)[j][0]["signatures"];envs_out[mode]=sig;oracle[mode]=bool(r["gold"]) and sig==r["gold"];continue
            envs_out[mode]=[z.signature for z in en["trees"]];oracle[mode]=bool(target_index(options_for(t,en,mode),r["gold"]))
        cases["rows"].append({"id":r["id"],"text":r["text"],"gold":r["gold"],"topology":r["topology"],"oracle_representable":oracle,
            "envelopes":envs_out,"predictions":{"E026":short(prior[j]),"review_only":short(rev[j]),"factor":short(fn[j])},
            "stress":[{"kind":v["kind"],"candidate":list(v["candidate"]),"label":v["label"],"review_accept":v["review_accept"],
                       "guard_score":guard.score(v["keys"])} for v in tvs[j] if v["kind"]!="ordinary"]})
    write_or_verify(REPORT,report,a.write_report);write_or_verify(CASES,cases,a.write_report)
    print("envelopes",report["envelopes"],flush=True)
    print("test",report["test"]["E026"],report["test"]["factor"],"novel",st["novel"],"stress",s,"target",report["target_pass"],flush=True)
if __name__=="__main__":main()
