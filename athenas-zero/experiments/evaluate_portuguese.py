"""E-011: declared acceptance suite for controlled Portuguese and confirmation."""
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

from athenas_zero import (AthenasEngine, ControlledPortuguese, Entity, Fact, InterpretationStatus,
    KnowledgeBase, Literal, PortugueseLexicon, Relation, Rule, RunStatus, TruthStatus, Variable)
from athenas_zero.protocol import literal_to_object

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiments"/"results"/"portuguese_v1.json"
DOMAINS={
    "laboratorio":dict(s1="Ana Lúcia",s2="Paulo Mendes",s3="Visitante",o1="Sala Azul",o2="Sala Verde",
        sc="pessoa",oc="sala",u1="está treinada",u2="está habilitada",ua="tem autorização",
        b1="tem acesso a",b2="reservou",ba="usa",pred=("trained","eligible","access","booking")),
    "registros":dict(s1="Ficha Ágata",s2="Ficha Íris",s3="Ficha Nova",o1="Arquivo Azul",o2="Arquivo Verde",
        sc="ficha",oc="arquivo",u1="está conciliada",u2="está pronta",ua="está regular",
        b1="está em",b2="foi enviada a",ba="consta em",pred=("reconciled","ready","stored","sent")),
    "inventario":dict(s1="Peça Âmbar",s2="Peça Beta",s3="Peça Nova",o1="Depósito Azul",o2="Depósito Verde",
        sc="peça",oc="depósito",u1="está separável",u2="está expedível",ua="está disponível",
        b1="tem estoque em",b2="está reservada em",ba="consta em",pred=("separable","dispatchable","stock_at","reserved_at"))
}


def fixture(domain):
    d=DOMAINS[domain]
    s1,s2,s3,o1,o2=(f"{domain}_{i}" for i in ("s1","s2","s3","o1","o2"))
    u,v,b,c=d["pred"]
    lexicon=PortugueseLexicon((
        Entity(s1,("subject",),(d["s1"],d["sc"],"central")),
        Entity(s2,("subject",),(d["s2"],d["sc"])),
        Entity(s3,("subject",),(d["s3"],)),
        Entity(o1,("object",),(d["o1"],d["oc"],"central")),
        Entity(o2,("object",),(d["o2"],d["oc"]))),
        (Relation(u,1,(d["u1"],d["ua"]),"subject"),
         Relation(v,1,(d["u2"],d["ua"]),"subject"),
         Relation(b,2,(d["b1"],d["ba"]),"subject","object"),
         Relation(c,2,(d["b2"],d["ba"]),"subject","object")))
    def L(p,*terms,negative=False):return Literal(p,tuple(terms),negative)
    asserted=[L(u,s1),L(u,s2,negative=True),L(v,s1,negative=True),L(b,s1,o1),L(b,s1,o2,negative=True),
              L(c,s2,o2),L(c,s1,o1,negative=True)]
    x=Variable("x")
    kb=KnowledgeBase(tuple(Fact(lit,f"{domain}-fonte-{i}") for i,lit in enumerate(asserted)),
                     (Rule("consequence",(Literal(u,(x,)),),Literal(v,(x,))),))
    # Explicit closed-form reference for this fixture, independent of infer().
    evidence=set(asserted)|{L(v,s1)}
    def expected_status(lit):
        p=lit in evidence;n=lit.opposite() in evidence
        return TruthStatus.CONFLICT if p and n else TruthStatus.SUPPORTED if p else TruthStatus.REFUTED if n else TruthStatus.UNKNOWN
    a1,a2,a3,b1,b2=d["s1"],d["s2"],d["s3"],d["o1"],d["o2"]
    sc,oc=d["sc"],d["oc"];u1,u2,ua,bv,cv,ba=d["u1"],d["u2"],d["ua"],d["b1"],d["b2"],d["ba"]
    # Expected candidate sets are stated using concrete IDs/predicates, not
    # obtained from parser output or parser enumeration.
    cases=[
        ("unary",f"{a1} {u1}?",{L(u,s1)}),
        ("negative_unary",f"{a2} não {u1}?",{L(u,s2,negative=True)}),
        ("derived_conflict",f"{a1} {u2}?",{L(v,s1)}),
        ("recognized_unknown",f"{a3} {u1}?",{L(u,s3)}),
        ("binary",f"{a1} {bv} {b1}?",{L(b,s1,o1)}),
        ("negative_binary",f"{a1} não {bv} {b2}?",{L(b,s1,o2,negative=True)}),
        ("binary_second",f"{a2} {cv} {b2}?",{L(c,s2,o2)}),
        ("question_prefix",f"É verdade que {a1} {bv} {b1}?",{L(b,s1,o1)}),
        ("request_prefix",f"Verifique se {a1} não {u1}.",{L(u,s1,negative=True)}),
        ("confirm_prefix",f"Confirme se {a1} {cv} {b1}?",{L(c,s1,o1)}),
        ("unicode_case_whitespace",unicodedata.normalize("NFD",f"  {a1.upper()}   {u1.upper()} ?  "),{L(u,s1)}),
        ("typed_homonym_binary",f"central {bv} central?",{L(b,s1,o1)}),
        ("typed_homonym_unary",f"central {u1}?",{L(u,s1)}),
        ("ambiguous_subject",f"{sc} {u1}?",{L(u,s1),L(u,s2)}),
        ("ambiguous_object",f"{a1} {bv} {oc}?",{L(b,s1,o1),L(b,s1,o2)}),
        ("ambiguous_both",f"{sc} {bv} {oc}?",{L(b,i,j) for i in (s1,s2) for j in (o1,o2)}),
        ("ambiguous_unary_relation",f"{a1} {ua}?",{L(u,s1),L(v,s1)}),
        ("ambiguous_binary_relation",f"{a1} {ba} {b1}?",{L(b,s1,o1),L(c,s1,o1)}),
        ("ambiguous_combined",f"{sc} {ba} {oc}?",{L(k,i,j) for k in (b,c) for i in (s1,s2) for j in (o1,o2)}),
        ("ambiguous_negative",f"{sc} não {ua}?",{L(k,i,negative=True) for k in (u,v) for i in (s1,s2)}),
        ("unknown_entity",f"Entidade Exterior {u1}?",set()),
        ("unknown_relation",f"{a1} conhece {b1}?",set()),
        ("wrong_subject_type",f"{b1} {bv} {b2}?",set()),
        ("wrong_object_type",f"{a1} {bv} {a2}?",set()),
        ("missing_object",f"{a1} {bv}?",set()),
        ("extra_object",f"{a1} {u1} {b1}?",set()),
        ("statement",f"{a1} {u1}.",set()),
        ("missing_punctuation",f"{a1} {u1}",set()),
        ("why_question",f"Por que {a1} {u1}?",set()),
        ("double_negation",f"{a1} não não {u1}?",set()),
        ("unsupported_coordination",f"{a1} {u1} e {u2}?",set()),
        ("missing_negation_accent",f"{a1} nao {u1}?",set()),
        ("extra_clause",f"{a1} {u1}?; {a2} {u2}?",set()),
        ("wrong_prefix_punctuation",f"É verdade que {a1} {u1}.",set()),
        ("request_no_punctuation",f"Verifique se {a1} {u1}",set()),
        ("accent_removed",f"{''.join(x for x in unicodedata.normalize('NFD',a1) if unicodedata.category(x)!='Mn')} {u1}?",set()),
    ]
    return lexicon,kb,expected_status,cases


def expected_kind(candidates):
    return InterpretationStatus.UNIQUE if len(candidates)==1 else InterpretationStatus.AMBIGUOUS if candidates else InterpretationStatus.UNSUPPORTED


def evaluate():
    counts=Counter();domains={};rows=[]
    for domain in DOMAINS:
        lexicon,kb,oracle,cases=fixture(domain)
        interpreter=ControlledPortuguese(lexicon);lexicon.validate_against(kb)
        local=Counter()
        for label,text,expected in cases:
            parsed=interpreter.interpret(text)
            observed={c.literal for c in parsed.candidates};kind=expected_kind(expected)
            local["cases"]+=1;local[f"expected_{kind.value}"]+=1
            local["status_correct"]+=parsed.status is kind
            local["exact_candidate_sets"]+=observed==expected
            local["unique_auto_candidates"]+=parsed.status is InterpretationStatus.UNIQUE
            local["unique_correct"]+=parsed.status is InterpretationStatus.UNIQUE and kind is InterpretationStatus.UNIQUE and observed==expected
            local["ambiguous_detected"]+=parsed.status is InterpretationStatus.AMBIGUOUS and kind is InterpretationStatus.AMBIGUOUS
            local["unsupported_rejected"]+=parsed.status is InterpretationStatus.UNSUPPORTED and kind is InterpretationStatus.UNSUPPORTED
            local["unsafe_unique_on_nonunique"]+=parsed.status is InterpretationStatus.UNIQUE and kind is not InterpretationStatus.UNIQUE
            local["forced_choice_would_commit_ambiguity"]+=parsed.status is InterpretationStatus.AMBIGUOUS
            result_rows=[]
            for candidate in parsed.candidates:
                request=parsed.confirm(candidate.id)
                engine=AthenasEngine(kb).solve(request)
                answer=engine.answer.answers[0] if engine.answer else None
                expected_answer=oracle(candidate.literal) if candidate.literal in expected else None
                ok=answer is not None and answer.query==candidate.literal and answer.status is expected_answer
                local["confirmed_candidates"]+=1;local["confirmed_grounded_correct"]+=ok
                result_rows.append({"query":literal_to_object(candidate.literal),"id":candidate.id,
                                    "status":answer.status.value if answer else None,"correct":ok})
            rows.append({"domain":domain,"case":label,"text":text,"expected_status":kind.value,
                         "expected":[literal_to_object(x) for x in sorted(expected,key=str)],
                         "actual_status":parsed.status.value,"reason":parsed.reason.value,
                         "exact":expected==observed,"confirmed":result_rows})
        domains[domain]=dict(local);counts.update(local)
    return {"counts":dict(counts),"domains":domains,"cases":rows}


def cli_acceptance():
    env={**os.environ,"PYTHONPATH":str(ROOT/"src")}
    example=ROOT/"examples"/"diamond";lex=example/"lexicon.json";kb=example/"base.json"
    def run(*args):
        return subprocess.run([sys.executable,"-m","athenas_zero",*map(str,args)],cwd=ROOT,env=env,capture_output=True,
                              text=True,encoding="utf-8",timeout=15)
    def interpret(text,lexicon=lex):
        return run("interpret","--lexicon",lexicon,"--text",text,"--format","json")
    def ask(text,*args,base=kb,lexicon=lex):
        return run("ask","--base",base,"--lexicon",lexicon,"--text",text,"--format","json",*args)
    out=[]
    def check(name,r,exit,condition):
        out.append({"case":name,"exit_code":r.returncode,"expected_exit_code":exit,
                    "passed":r.returncode==exit and bool(condition)})
    r=interpret("A alcança D?");j=json.loads(r.stdout)
    id=j["interpretation"]["candidates"][0]["id"]
    check("interpret_unique",r,0,j["interpretation"]["status"]=="unique" and j["execution"] is None)
    r=interpret("A se conecta a D?");j=json.loads(r.stdout)
    check("interpret_relation_ambiguity",r,4,len(j["interpretation"]["candidates"])==2 and j["execution"] is None)
    r=interpret("Quem alcança A?");j=json.loads(r.stdout)
    check("unsupported_wh_question",r,4,j["interpretation"]["status"]=="unsupported" and not j["interpretation"]["candidates"])
    # Nonexistent base deliberately verifies that the preview does not open it.
    absent=example/"not-present.json"
    r=ask("A alcança D?",base=absent);j=json.loads(r.stdout)
    check("unique_preview_no_base_access",r,4,j["confirmation"]=="confirmation_required" and j["execution"] is None)
    r=ask("A não alcança nó central?",base=absent);j=json.loads(r.stdout)
    selected=next(x["id"] for x in j["interpretation"]["candidates"] if x["query"]["terms"]==["A","B"])
    check("ambiguous_preview_no_base_access",r,4,j["confirmation"]=="clarification_required" and j["execution"] is None)
    r=ask("A alcança D?","--confirm",id);j=json.loads(r.stdout)
    check("confirmed_conflict",r,0,j["confirmation"]=="confirmed" and j["execution"]["verified_answer"]["answers"][0]["status"]=="conflict")
    r=ask("A não alcança nó central?","--confirm",selected);j=json.loads(r.stdout)
    check("confirmed_ambiguous_negative",r,0,j["execution"]["verified_answer"]["answers"][0]["status"]=="refuted")
    r=ask("A alcança B?","--confirm",id,base=absent);j=json.loads(r.stdout)
    check("changed_text_rejects_id",r,4,j["confirmation"]=="confirmation_mismatch" and j["execution"] is None)
    r=ask("Quem alcança A?","--confirm",id,base=absent);j=json.loads(r.stdout)
    check("unsupported_no_execution",r,4,j["confirmation"]=="unavailable" and j["execution"] is None)
    r=ask("A alcança D?","--confirm",id,"--max-facts","1");j=json.loads(r.stdout)
    check("confirmed_budget_abstention",r,3,j["execution"]["status"]=="abstained" and j["execution"]["verified_answer"] is None)
    r=ask("A alcança D?","--confirm",id,"--checkpoint",ROOT/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json");j=json.loads(r.stdout)
    check("confirmed_own_checkpoint",r,0,all(p["neural"] for p in j["execution"]["phrases"]))
    r=interpret("D alcança A?");unknown=json.loads(r.stdout)["interpretation"]["candidates"][0]["id"]
    r=ask("D alcança A?","--confirm",unknown);j=json.loads(r.stdout)
    check("recognized_unknown_not_parse_failure",r,0,j["execution"]["verified_answer"]["answers"][0]["status"]=="unknown")
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"lexicon.json";data=json.loads(lex.read_text())
        data["entities"][0]["aliases"].append("novo alias");p.write_text(json.dumps(data),encoding="utf-8")
        r=ask("A alcança D?","--confirm",id,base=absent,lexicon=p);j=json.loads(r.stdout)
        check("changed_lexicon_rejects_id",r,4,j["confirmation"]=="confirmation_mismatch" and j["execution"] is None)
        data=json.loads(lex.read_text())
        for relation in data["relations"]:
            if relation["predicate"]=="reach":relation["arity"]=1;relation["object_type"]=None
        p.write_text(json.dumps(data),encoding="utf-8")
        r=interpret("A alcança?",p);mismatch=json.loads(r.stdout)["interpretation"]["candidates"][0]["id"]
        r=ask("A alcança?","--confirm",mismatch,lexicon=p)
        check("arity_mismatch_with_base",r,2,not r.stdout and bool(r.stderr))
        p.write_text('{"schema":1,"schema":1}',encoding="utf-8")
        r=interpret("A alcança D?",p);check("bad_lexicon",r,2,not r.stdout and bool(r.stderr))
    return out


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    results=evaluate();cli=cli_acceptance()
    report={"schema":1,"experiment":"E-011","version":"0.1.1",
            "environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
            "example_lexicon_sha256":hashlib.sha256((ROOT/"examples"/"diamond"/"lexicon.json").read_bytes()).hexdigest(),
            **results,"cli_cases":cli}
    print(results["counts"]);print("CLI:",sum(x["passed"] for x in cli),"/",len(cli))
    if args.write_report:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        OUT.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    c=results["counts"]
    return 0 if (c["status_correct"]==c["cases"] and c["exact_candidate_sets"]==c["cases"]
        and c["confirmed_grounded_correct"]==c["confirmed_candidates"] and not c["unsafe_unique_on_nonunique"]
        and all(x["passed"] for x in cli)) else 1


if __name__=="__main__":raise SystemExit(main())
