"""E-012: ordered query plans, explicit reference bindings and atomic confirmation."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import unicodedata

from athenas_zero import (AthenasEngine, BatchReason, Entity, Fact, InterpretationStatus,
    KnowledgeBase, Literal, PortugueseComposition, PortugueseLexicon, ReferenceContext,
    Relation, Rule, RunStatus, TruthStatus, Variable)
from athenas_zero.protocol import literal_to_object

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiments"/"results"/"composition_v1.json"
DOMAINS={
    "biblioteca":("Leitora Íris","Leitor Luís","Livro Âmbar","Livro Azul","leitor","livro",
                  "reservou","consultou","tem relação com","está cadastrada"),
    "oficina":("Técnica Lúcia","Técnico André","Máquina Ágata","Máquina Verde","técnico","máquina",
               "inspecionou","reparou","trabalhou em","está habilitada"),
    "catalogo":("Ficha Épsilon","Ficha Âmbar","Pasta Índigo","Pasta Rubi","ficha","pasta",
                "consta em","foi enviada a","está vinculada a","está validada")
}


def fixture(domain):
    a,b,x,y,sa,oa,r,w,shared,u=DOMAINS[domain]
    A,B,X,Y=(domain+"_"+v for v in ("a","b","x","y"))
    lex=PortugueseLexicon((
        Entity(A,("subject",),(a,sa,"central")),
        Entity(B,("subject",),(b,sa)),
        Entity(X,("object",),(x,oa,"central")),
        Entity(Y,("object",),(y,oa))),
        (Relation("p",2,(r,shared),"subject","object"),
         Relation("q",2,(w,shared),"subject","object"),
         Relation("u",1,(u,),"subject")))
    context=ReferenceContext((("s",A),("other",B),("o",X),("destino",Y)))
    def P(s,o,negative=False):return Literal("p",(s,o),negative)
    def Q(s,o,negative=False):return Literal("q",(s,o),negative)
    def U(s,negative=False):return Literal("u",(s,),negative)
    px,py,bx,by=P(A,X),P(A,Y),P(B,X),P(B,Y)
    qx,qy=Q(A,X),Q(A,Y);ua,ub=U(A),U(B)
    neg=px.opposite()
    facts=(px,py.opposite(),neg,qy,ub.opposite())
    # Rule derives u(A) from p(A,X), and no other positive ground u.
    v=Variable("v");kb=KnowledgeBase(tuple(Fact(f,f"{domain}-{i}") for i,f in enumerate(facts)),
        (Rule("validated",(Literal("p",(v,X)),),Literal("u",(v,))),))
    evidence=set(facts)|{ua}
    def oracle(q):
        positive=q in evidence;negative=q.opposite() in evidence
        return TruthStatus.CONFLICT if positive and negative else TruthStatus.SUPPORTED if positive else TruthStatus.REFUTED if negative else TruthStatus.UNKNOWN
    # Independent, ordered plan labels; a repeated literal remains a repeated
    # clause, not a distinct query to the engine.
    one=lambda *qs:{tuple(qs)}
    ambiguous_four=(px,py,bx,by)
    aa=f"{sa} {r} {oa}?"
    p=f"{a} {r} {x}?";pn=f"{a} não {r} {x}?";un=f"{b} {u}?"
    cases=[
       ("single",p,one(px),None),
       ("two_distinct",f"{p}; {un}",one(px,ub),None),
       ("references",f"@s {r} @o?; @other {u}?",one(px,ub),None),
       ("repeated",f"{p}; @s {r} @o?; {p}",one(px,px,px),None),
       ("opposite_polarities",f"{p}; {pn}",one(px,neg),None),
       ("interleaved_repeats",f"{un}; {p}; {un}; {pn}",one(ub,px,ub,neg),None),
       ("typed_homonyms",f"central {r} central?; @s {r} @destino?",one(px,py),None),
       ("exact_reference_bypasses_alias",f"@other {r} @destino?; @s {w} @o?",one(by,qx),None),
       ("unknown_not_unsupported",f"@other {r} @o?; @other {w} @destino?",one(bx,Q(B,Y)),None),
       ("prefixes",f"É verdade que @s {r} @o?; Verifique se @s {u}.",one(px,ua),None),
       ("unicode_and_case",unicodedata.normalize("NFD",f"  {a.upper()} {r.upper()} {x.upper()} ? ; @S {u.upper()} ? "),one(px,ua),None),
       ("eight_clauses","; ".join([p]*8),one(*([px]*8)),None),
       ("ambiguous_subject",f"{sa} {r} @o?; @s {u}?",{(px,ua),(bx,ua)},None),
       ("ambiguous_relation",f"@s {shared} @o?; {un}",{(px,ub),(qx,ub)},None),
       ("ambiguous_object_negative",f"@s não {r} {oa}?; @s {u}?",{(neg,ua),(py.opposite(),ua)},None),
       ("two_independent_ambiguities",f"@s {r} {oa}?; @s {r} {oa}?",{(px,px),(px,py),(py,px),(py,py)},None),
       ("same_request_distinct_clause_mapping",f"{p}; @s {r} @destino?; @s {r} {oa}?",{(px,py,px),(px,py,py)},None),
       ("product_at_limit",f"{aa}; {aa}",{(i,j) for i in ambiguous_four for j in ambiguous_four},None),
       ("product_over_limit",f"{aa}; {aa}; @s {r} {oa}?",set(),BatchReason.LIMIT),
       ("unknown_reference",f"{p}; @unbound {r} @o?",set(),BatchReason.CLAUSE),
       ("wrong_reference_type",f"@o {r} @s?; {p}",set(),BatchReason.CLAUSE),
       ("unknown_relation",f"{p}; @s inventou @o?",set(),BatchReason.CLAUSE),
       ("reference_in_relation",f"@s @o @destino?; {p}",set(),BatchReason.CLAUSE),
       ("unmarked_pronoun",f"{p}; ele {r} @o?",set(),BatchReason.CLAUSE),
       ("unsupported_conjunction",f"@s {r} @o e @destino?",set(),BatchReason.CLAUSE),
       ("empty_middle",f"{p};;{p}",set(),BatchReason.SYNTAX),
       ("trailing_separator",f"{p}; ",set(),BatchReason.SYNTAX),
       ("missing_punctuation",f"{p}; @s {u}",set(),BatchReason.CLAUSE),
       ("too_many_clauses",";".join([p]*9),set(),BatchReason.LIMIT),
       ("too_long","a"*2049,set(),BatchReason.LIMIT),
    ]
    return lex,context,kb,oracle,cases


def evaluate():
    counts=Counter();domains={};rows=[]
    for domain in DOMAINS:
        lex,context,kb,oracle,cases=fixture(domain)
        parser=PortugueseComposition(lex,context);local=Counter()
        for name,text,expected,reason in cases:
            result=parser.interpret(text)
            expected_status=InterpretationStatus.UNIQUE if len(expected)==1 else InterpretationStatus.AMBIGUOUS if expected else InterpretationStatus.UNSUPPORTED
            expected_reason=reason or (BatchReason.MATCHED if len(expected)==1 else BatchReason.MULTIPLE)
            observed={p.clause_queries for p in result.candidates}
            local["cases"]+=1;local[f"expected_{expected_status.value}"]+=1
            local["exact_plan_sets"]+=observed==expected
            local["status_reason_correct"]+=result.status is expected_status and result.reason is expected_reason
            local["unsafe_plan_on_rejected"]+=not expected and bool(result.candidates)
            local["forced_choice_would_commit_ambiguity"]+=len(expected)>1
            if reason is BatchReason.LIMIT:local["limit_rejections"]+=not result.candidates and result.reason is reason
            confirmed=[]
            for plan in result.candidates:
                # Derive first-occurrence request and mapping independently.
                expected_request=[];expected_mapping=[]
                for q in plan.clause_queries:
                    if q not in expected_request:expected_request.append(q)
                    expected_mapping.append(expected_request.index(q))
                request=result.confirm(plan.id);run=AthenasEngine(kb).solve(request)
                matching=(plan.clause_queries in expected and request.queries==tuple(expected_request)
                          and plan.clause_to_query==tuple(expected_mapping))
                answers=run.answer.answers if run.answer else ()
                answer_ok=(run.status is RunStatus.VERIFIED and len(answers)==len(expected_request)
                           and all(a.query==q and a.status is oracle(q) for a,q in zip(answers,expected_request)))
                local["confirmed_plans"]+=1;local["confirmed_plans_correct"]+=matching and answer_ok
                local["clause_positions"]+=len(plan.clause_queries)
                local["distinct_queries"]+=len(request.queries)
                local["clause_positions_correct"]+=sum(1 for i,q in enumerate(plan.clause_queries)
                    if matching and answer_ok and answers[plan.clause_to_query[i]].query==q
                    and answers[plan.clause_to_query[i]].status is oracle(q))
                confirmed.append({"id":plan.id,"clause_queries":[literal_to_object(q) for q in plan.clause_queries],
                    "clause_to_query":list(plan.clause_to_query),
                    "verified_statuses":[a.status.value for a in answers],"correct":matching and answer_ok})
            rows.append({"domain":domain,"case":name,"text":text,
                         "expected_status":expected_status.value,"expected_reason":expected_reason.value,
                         "expected_plans":[[literal_to_object(q) for q in seq] for seq in sorted(expected,key=lambda seq:tuple(map(str,seq)))],
                         "actual_status":result.status.value,"actual_reason":result.reason.value,
                         "exact":observed==expected,"confirmed":confirmed})
        counts.update(local);domains[domain]=dict(local)
    return {"counts":dict(counts),"domains":domains,"cases":rows}


def cli_acceptance():
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    d=ROOT/"examples"/"diamond";lex=d/"lexicon.json";ctx=d/"context.json";base=d/"base.json";absent=d/"not-present.json"
    text="@origem alcança @destino?; @origem não alcança nó central?; @origem alcança @destino?"
    def run(*args):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,
            capture_output=True,text=True,encoding="utf-8",timeout=15)
    def interp(t,context=ctx):
        return run("interpret-many","--lexicon",lex,"--context",context,"--text",t,"--format","json")
    def ask(t,*opts,context=ctx,kb=base):
        return run("ask-many","--base",kb,"--lexicon",lex,"--context",context,"--text",t,"--format","json",*opts)
    cases=[]
    def check(name,r,code,condition):
        cases.append({"case":name,"exit_code":r.returncode,"expected_exit_code":code,
                      "passed":r.returncode==code and bool(condition)})
    def obj(r):return json.loads(r.stdout)
    def candidates(j):return j["interpretation"]["candidates"]
    r=interp(text);j=obj(r);options=candidates(j);identifier=options[0]["id"]
    check("ambiguous_preview",r,4,len(options)==2 and j["execution"] is None and options[0]["clause_to_query"]==[0,1,0])
    r=ask(text,kb=absent);j=obj(r)
    check("preview_no_base_read",r,4,j["confirmation"]=="clarification_required" and j["execution"] is None)
    unique="@origem alcança @destino?; @origem alcança @central?"
    r=ask(unique,kb=absent);j=obj(r)
    uid=candidates(j)[0]["id"]
    check("unique_requires_confirm",r,4,j["confirmation"]=="confirmation_required" and j["execution"] is None)
    r=ask(text,"--confirm",identifier);j=obj(r);ans=j["execution"]["verified_answer"]["answers"]
    check("order_duplicates_and_sign",r,0,j["selected_id"]==identifier and len(ans)==2
        and [a["status"] for a in ans]==["conflict","refuted"]
        and ans[1]["query"]["negative"] is True)
    r=ask(unique,"--confirm",uid,"--max-facts","1");j=obj(r)
    check("atomic_budget_abstention",r,3,j["execution"]["status"]=="abstained"
        and j["execution"]["verified_answer"] is None)
    r=ask(unique,"--confirm",uid,"--no-repair");j=obj(r)
    check("atomic_no_repair_abstention",r,3,j["execution"]["verified_answer"] is None)
    r=ask(text+"; A alcança B?","--confirm",identifier,kb=absent);j=obj(r)
    check("changed_plan_rejects_confirmation",r,4,j["confirmation"]=="confirmation_mismatch" and j["execution"] is None)
    r=ask("A alcança D?; @missing alcança B?","--confirm",identifier,kb=absent);j=obj(r)
    check("one_invalid_clause_rejects_whole",r,4,j["confirmation"]=="unavailable" and not candidates(j))
    r=ask("; ".join(["nó central se conecta a nó central?"]*2),kb=absent);j=obj(r)
    check("cartesian_limit_no_partial",r,4,j["interpretation"]["reason"]=="batch_limit" and not candidates(j))
    r=ask("A alcança D?; A não alcança D?",kb=absent);j=obj(r);pid=candidates(j)[0]["id"]
    r=ask("A alcança D?; A não alcança D?","--confirm",pid);j=obj(r);ans=j["execution"]["verified_answer"]["answers"]
    check("opposite_polarities_not_deduplicated",r,0,len(ans)==2 and [x["query"]["negative"] for x in ans]==[False,True])
    single=run("interpret","--lexicon",lex,"--text","A alcança D?","--format","json")
    sid=candidates(obj(single))[0]["id"]
    r=ask("A alcança D?","--confirm",sid,kb=absent);j=obj(r)
    check("single_id_not_batch_id",r,4,j["confirmation"]=="confirmation_mismatch")
    r=run("ask","--base",absent,"--lexicon",lex,"--text","A alcança D?","--confirm",pid,"--format","json");j=obj(r)
    check("batch_id_not_single_id",r,4,j["confirmation"]=="confirmation_mismatch")
    r=run("interpret-many","--lexicon",lex,"--text","A alcança D?; A alcança B?","--format","json");j=obj(r)
    check("no_context_needed_for_plain_clauses",r,0,len(candidates(j))==1)
    with tempfile.TemporaryDirectory() as tmp:
        file=Path(tmp)/"context.json";context=json.loads(ctx.read_text(encoding="utf-8"))
        context["bindings"].reverse();file.write_text(json.dumps(context),encoding="utf-8")
        r=interp(text,file);j=obj(r)
        check("canonical_context_order",r,4,candidates(j)[0]["id"]==identifier)
        next(x for x in context["bindings"] if x["name"]=="central")["constant"]="C"
        file.write_text(json.dumps(context),encoding="utf-8")
        r=ask(text,"--confirm",identifier,context=file,kb=absent);j=obj(r)
        check("even_unused_binding_change_rejects_id",r,4,j["confirmation"]=="confirmation_mismatch")
        context["bindings"][0]["constant"]="unknown";file.write_text(json.dumps(context),encoding="utf-8")
        r=interp(text,file);check("invalid_context_constant",r,2,not r.stdout and r.stderr)
        file.write_text('{"schema":1,"bindings":[],"bindings":[]}',encoding="utf-8")
        r=interp(text,file);check("duplicate_context_json_key",r,2,not r.stdout and r.stderr)
    return cases


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    results=evaluate();cli=cli_acceptance();counts=results["counts"]
    report={"schema":1,"experiment":"E-012","version":"0.1.2",
            "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
            "example_context_sha256":hashlib.sha256((ROOT/"examples"/"diamond"/"context.json").read_bytes()).hexdigest(),
            **results,"cli_cases":cli}
    print(counts);print("CLI:",sum(c["passed"] for c in cli),"/",len(cli))
    if args.write_report:OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    return 0 if (counts["exact_plan_sets"]==counts["cases"]==counts["status_reason_correct"]
         and counts["confirmed_plans_correct"]==counts["confirmed_plans"] and counts["unsafe_plan_on_rejected"]==0
         and counts["clause_positions_correct"]==counts["clause_positions"] and all(c["passed"] for c in cli)) else 1


if __name__=="__main__":raise SystemExit(main())
