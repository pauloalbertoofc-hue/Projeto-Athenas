"""E-010: new rule families, proof certificates and real CLI acceptance."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
from itertools import product
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

from athenas_zero import (__version__, AthenasEngine, Fact, InferenceLimits, KnowledgeBase, Literal, ProofStep, QueryRequest, Rule,
                          RunStatus, TruthStatus, Variable, Draft, grounded_draft, review_draft,
                          verify_certificate)
from athenas_zero.protocol import request_to_object,draft_to_object

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiments"/"results"/"prototype_v1.json"
CHECKPOINT=ROOT/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json"
DOMAINS=("lab","records","inventory")


def status(p,n):
    return TruthStatus.CONFLICT if p and n else TruthStatus.SUPPORTED if p else TruthStatus.REFUTED if n else TruthStatus.UNKNOWN


def fixture(domain,index,bits):
    """Independent closed-form oracle. Three synthetic rule families, no graphs."""
    p,q,r,n=bits
    a=f"{domain}_{index}_a";b=f"{domain}_{index}_b";l=f"{domain}_{index}_l"
    x,y,z=map(Variable,("x","y","z"))
    def L(name,*terms,negative=False):return Literal(name,tuple(terms),negative)
    def R(name,premises,conclusion):return Rule(name,tuple(premises),conclusion)
    facts=[]
    def add(literal):
        facts.append(Fact(literal,f"{domain}-{index}-f{len(facts)}"))
    qualifier=index%3!=0
    if domain=="lab":
        first=L("training",a);second=L("booking",a,l);alt=L("invite",a,l);neg=L("block",a,l)
        target=L("access",a,l);down=L("use",a,l);other=L("access",b,l);qual=L("equipped",l)
        P1=L("training",x);P2=L("booking",x,y);ALT=L("invite",x,y);NEG=L("block",x,y)
        T=L("access",x,y);U=L("use",x,y);QUAL=L("equipped",y)
        add(L("booking",b,l));add(L("invite",a,"other_lab"))
    elif domain=="records":
        first=L("measurement",a,"same","same");second=L("signed",a);alt=L("audit",a,"ok");neg=L("audit",a,"error")
        target=L("reconciled",a);down=L("ready",a);other=L("reconciled",b);qual=L("checked",a)
        P1=L("measurement",x,z,z);P2=L("signed",x);ALT=L("audit",x,"ok");NEG=L("audit",x,"error")
        T=L("reconciled",x);U=L("ready",x);QUAL=L("checked",x)
        add(L("measurement",a,"left","right"));add(L("audit",a,"pending"));add(L("signed",b))
    elif domain=="inventory":
        first=L("stock",a,l);second=L("demand",a,l);alt=L("reserve",a,l,"confirmed");neg=L("restriction",a,l)
        target=L("separable",a,l);down=L("dispatchable",a,l);other=L("separable",b,l);qual=L("packing",l)
        P1=L("stock",x,y);P2=L("demand",x,y);ALT=L("reserve",x,y,"confirmed");NEG=L("restriction",x,y)
        T=L("separable",x,y);U=L("dispatchable",x,y);QUAL=L("packing",y)
        add(L("stock",a,"other_site"));add(L("demand",b,l));add(L("reserve",a,l,"pending"))
    else:raise ValueError("Unknown domain")
    for exists,lit in ((p,first),(q,second),(r,alt),(n,neg),(qualifier,qual)):
        if exists:add(lit)
    rules=(R("primary",(P1,P2),T),R("alternative",(ALT,),T),R("negative",(NEG,),T.opposite()),
           R("downstream",(T,QUAL),U),R("downstream_negative",(T.opposite(),),U.opposite()))
    positive=(p and q) or r
    expected=(status(positive,n),status(n,positive),status(positive and qualifier,n),
              TruthStatus.UNKNOWN,status(p,False))
    return KnowledgeBase(facts,rules),QueryRequest((target,target.opposite(),down,other,first)),expected


def evaluate():
    total=Counter()
    domain_counts={}
    cases=[]
    for domain in DOMAINS:
        dc=Counter()
        for index,bits in enumerate(product((False,True),repeat=4)):
            kb,request,expected=fixture(domain,index,bits)
            engine=AthenasEngine(kb)
            result=engine.solve(request)
            answers=result.answer.answers if result.answer else ()
            observed=tuple(a.status for a in answers)
            dc["tasks"]+=1;dc["queries"]+=len(expected)
            dc["correct_statuses"]+=sum(a is b for a,b in zip(observed,expected))
            dc["complete_correct"]+=observed==expected and result.final_review is not None and result.final_review.approved
            dc["abstentions"]+=result.status is RunStatus.ABSTAINED
            for answer in answers:
                for root,proof in ((answer.query,answer.support),(answer.query.opposite(),answer.refutation)):
                    if proof:
                        dc["certificates"]+=1
                        dc["accepted_certificates"]+=verify_certificate(kb,root,proof).valid
            closure=kb.infer();clean=grounded_draft(request,closure)
            target=clean.answers[0]
            # Corrupt source if one is available, otherwise invent a proof for an absent polarity.
            if target.support:
                proof=list(target.support);i=next(i for i,s in enumerate(proof) if s.rule is None)
                proof[i]=replace(proof[i],sources=("forged-source",))
            else:
                proof=[ProofStep(target.query,("forged-source",),None,(),0)]
            bad=Draft((replace(target,support=tuple(proof)),*clean.answers[1:]))
            rejected=engine.solve(request,candidate=bad,repair=False)
            repaired=engine.solve(request,candidate=bad)
            dc["corrupted_candidates"]+=1
            dc["corrupt_rejected"]+=rejected.status is RunStatus.ABSTAINED and rejected.answer is None
            dc["corrupt_repaired"]+=repaired.answer==clean and repaired.revised
            alternative=None
            if bits[0] and bits[1] and bits[2]:
                # Exclude whichever proof of target was chosen, then derive the other.
                canonical_rule=target.support[-1].rule
                reduced=KnowledgeBase(kb.facts,tuple(rule for rule in kb.rules if rule.name!=canonical_rule))
                alternative_proof=reduced.infer().query(target.query).support
                alt=Draft((replace(target,support=alternative_proof),*clean.answers[1:]))
                legacy=review_draft(request,alt,closure)
                general=engine.solve(request,candidate=alt,repair=False)
                dc["alternative_candidates"]+=1
                dc["legacy_alternative_alerts"]+=not legacy.approved
                accepted=general.status is RunStatus.VERIFIED and not general.revised and general.answer==alt
                dc["general_alternative_accepted"]+=accepted
                alternative={"canonical_rule":canonical_rule,"alternate_rule":alternative_proof[-1].rule,
                             "legacy_alert":not legacy.approved,"general_accepted_unchanged":accepted}
            blocked=AthenasEngine(kb,limits=InferenceLimits(max_facts=1)).solve(request)
            dc["budget_abstentions"]+=blocked.status is RunStatus.ABSTAINED and blocked.answer is None
            cases.append({"domain":domain,"case":index,"bits":list(bits),"expected":[s.value for s in expected],
                          "observed":[s.value for s in observed],"alternative":alternative,
                          "corrupt_rejected":rejected.status is RunStatus.ABSTAINED,
                          "corrupt_repaired":repaired.answer==clean})
        domain_counts[domain]=dict(dc);total.update(dc)
    return {"counts":dict(total),"domains":domain_counts,"cases":cases}


def cli_acceptance():
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    example=ROOT/"examples"/"diamond"
    def run(*args):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
                              capture_output=True,text=True,encoding="utf-8",timeout=15)
    base=["query","--base",example/"base.json","--request",example/"request.json"]
    out=[]
    def check(name,r,expected,condition):
        out.append({"case":name,"exit_code":r.returncode,"expected_exit_code":expected,
                    "passed":r.returncode==expected and bool(condition)})
    r=run("--version"); check("version",r,0,r.stdout.strip()==__version__)
    r=run("demo","--alternative","--no-repair","--format","json")
    j=json.loads(r.stdout);check("demo_alternate",r,0,j["status"]=="verified" and not j["revised"] and j["initial_review"]["approved"])
    r=run(*base,"--candidate",example/"candidate.json","--no-repair")
    j=json.loads(r.stdout);check("file_query_alternate",r,0,[a["status"] for a in j["verified_answer"]["answers"]]==["conflict","supported","unknown"] and not j["revised"])
    r=run(*base,"--max-facts","1")
    j=json.loads(r.stdout);check("budget_abstention",r,3,j["verified_answer"] is None and j["status"]=="abstained")
    r=run("verify-proof","--base",example/"base.json","--certificate",example/"certificate.json")
    j=json.loads(r.stdout);check("certificate",r,0,j["valid"] and j["scope"]=="certificate_only_not_truth_status")
    r=run(*base,"--checkpoint",CHECKPOINT)
    j=json.loads(r.stdout);check("own_checkpoint",r,0,all(p["neural"] for p in j["phrases"]))
    with tempfile.TemporaryDirectory() as d:
        bad=Path(d)/"bad.json";bad.write_text('{"schema":1,"schema":1,"queries":[]}',encoding="utf-8")
        r=run("query","--base",example/"base.json","--request",bad)
        check("duplicate_json_key",r,2,not r.stdout and bool(r.stderr))
        forged=json.loads((example/"certificate.json").read_text());forged["proof"][0]["sources"]=["made-up"]
        bad.write_text(json.dumps(forged),encoding="utf-8")
        r=run("verify-proof","--base",example/"base.json","--certificate",bad)
        j=json.loads(r.stdout);check("forged_certificate",r,3,not j["valid"])
        candidate=json.loads((example/"candidate.json").read_text());candidate["answers"][0]["support"][0]["sources"]=["made-up"]
        bad.write_text(json.dumps(candidate),encoding="utf-8")
        r=run(*base,"--candidate",bad,"--no-repair")
        j=json.loads(r.stdout);check("reject_bad_draft",r,3,j["verified_answer"] is None)
        r=run(*base,"--candidate",bad)
        j=json.loads(r.stdout);check("repair_bad_draft",r,0,j["revised"] and j["final_review"]["approved"])
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    results=evaluate();cli=cli_acceptance()
    report={"schema":1,"experiment":"E-010","version":"0.1.0",
            "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
            "checkpoint_sha256":hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest(),
            **results,"cli_cases":cli}
    print(results["counts"]);print("CLI:",sum(x["passed"] for x in cli),"/",len(cli))
    if args.write_report:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    c=results["counts"]
    return 0 if (c["correct_statuses"]==c["queries"] and c["complete_correct"]==c["tasks"]
                 and c["accepted_certificates"]==c["certificates"] and c["corrupt_rejected"]==c["corrupted_candidates"]
                 and c["corrupt_repaired"]==c["corrupted_candidates"] and c["general_alternative_accepted"]==c["alternative_candidates"]
                 and c["budget_abstentions"]==c["tasks"] and all(x["passed"] for x in cli)) else 1


if __name__=="__main__":raise SystemExit(main())
