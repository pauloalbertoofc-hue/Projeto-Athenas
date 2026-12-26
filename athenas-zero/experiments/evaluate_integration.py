"""E-009: fresh graph tasks, independent traversal/proof oracle, paired fault injection."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import asdict, dataclass, replace
import hashlib
import json
from pathlib import Path
import platform
from random import Random
from time import perf_counter

from athenas_zero import (AthenasEngine, Answer, Draft, Fact, InferenceLimits, IssueKind,
                          KnowledgeBase, Literal, NeuralLanguageModel, NeuralPhraseRanker, ProofStep,
                          QueryRequest, Rule, RunStatus, TruthStatus, Variable,
                          grounded_draft, review_draft)

ROOT=Path(__file__).resolve().parents[1]
CHECKPOINT=ROOT/"models"/"synthetic_pt_v1"/"causal_mlp_v1.json"
OUTPUT=ROOT/"experiments"/"results"/"integration_v1.json"
DEV_SEED=20261226
TEST_SEED=20261227
DEV_CASES=12
TEST_CASES=48

@dataclass(frozen=True)
class Scenario:
    name:str
    knowledge:KnowledgeBase
    request:QueryRequest
    expected:tuple[TruthStatus,...]


def scenario(seed,index,split):
    """Independent reference labels via graph traversal, never calls infer()."""
    rng=Random(seed+104729*index)
    nodes=[f"{split}_{index:03d}_n{i}" for i in range(8)]
    a,b,c,d,e,f,g,h=nodes
    edges={(a,b),(b,c),(c,d),(e,f),(f,g)}
    for component in (nodes[:4],nodes[4:]):
        for i,u in enumerate(component):
            for v in component[i+1:]:
                if rng.random()<.30:
                    edges.add((u,v))
    # Occasional reverse edge creates a cycle in the second component.
    if rng.random()<.5:
        edges.add((g,e))
    direct={(a,b),(e,f)}
    reachable=set()
    # Independent traversal: seed the stack with each node's outgoing edges.
    # Explicit positive reach facts are a subset of edges in this fixture.
    for u in nodes:
        pending=[v for x,v in edges if x==u]; visited=set()
        while pending:
            v=pending.pop()
            if v in visited:continue
            visited.add(v)
            pending.extend(w for x,w in edges if x==v and w not in visited)
        reachable.update((u,v) for v in visited)
    neg={(a,c),(g,a)}
    available=[(u,v) for u in nodes for v in nodes if u!=v and (u,v) not in direct|neg|{(a,d),(a,g)}]
    rng.shuffle(available)
    neg.update(available[:3])
    buckets={
        TruthStatus.SUPPORTED:sorted(reachable-neg-direct),
        TruthStatus.REFUTED:sorted(neg-reachable),
        TruthStatus.CONFLICT:sorted(reachable&neg),
        TruthStatus.UNKNOWN:sorted({(u,v) for u in nodes for v in nodes if u!=v}-reachable-neg),
    }
    flip=bool(rng.randrange(2)); queries=[]
    for status,options in buckets.items():
        pair=rng.choice(options)
        queries.append(Literal("reach",pair,flip if status in (TruthStatus.SUPPORTED,TruthStatus.REFUTED) else bool(rng.randrange(2))))
    queries.append(Literal("reach",(e,f),False))
    rng.shuffle(queries)
    def expected(q):
        pos=q.terms in reachable;minus=q.terms in neg
        if q.negative:pos,minus=minus,pos
        return TruthStatus.CONFLICT if pos and minus else TruthStatus.SUPPORTED if pos else TruthStatus.REFUTED if minus else TruthStatus.UNKNOWN
    facts=[]
    for j,pair in enumerate(sorted(edges)):
        facts.append(Fact(Literal("edge",pair),f"{split}-{index}-edge-{j}"))
    for j,pair in enumerate(sorted(direct)):
        facts.append(Fact(Literal("reach",pair),f"{split}-{index}-direct-{j}"))
    for j,pair in enumerate(sorted(neg)):
        facts.append(Fact(Literal("reach",pair,True),f"{split}-{index}-negative-{j}"))
    x,y,z=map(Variable,("x","y","z"))
    rules=(Rule("edge_reach",(Literal("edge",(x,y)),),Literal("reach",(x,y))),
           Rule("path_extend",(Literal("reach",(x,z)),Literal("edge",(z,y))),Literal("reach",(x,y))))
    return Scenario(f"{split}-{index:03d}",KnowledgeBase(facts,rules),QueryRequest(tuple(queries)),
                    tuple(expected(q) for q in queries))


def proof_valid(scenario,proof,root,required):
    """Independent graph-specific proof checker, accepts valid alternate derivations.

    Does not call InferenceResult.query, review_draft, unification, or closure.
    Checks base provenance, two permitted rule schemas, dependency order and
    that every supplied proof step is needed for the root.
    """
    if not required:
        return not proof
    if not proof:return False
    by_literal={step.literal:step for step in proof}
    if len(by_literal)!=len(proof) or root not in by_literal:return False
    sources={}
    for fact in scenario.knowledge.facts:
        sources.setdefault(fact.literal,set()).add(fact.source)
    visited=set();pending=[root]
    while pending:
        lit=pending.pop()
        if lit in visited:continue
        if lit not in by_literal:return False
        visited.add(lit);step=by_literal[lit]
        if step.rule is None:
            if step.round!=0 or step.premises or set(step.sources)!=sources.get(lit,set()) or not step.sources:
                return False
            if len(step.sources)!=len(set(step.sources)):return False
        else:
            if step.sources or step.round<=0 or lit.predicate!="reach" or lit.negative:return False
            if step.rule=="edge_reach" and len(step.premises)==1:
                if step.premises[0]!=Literal("edge",lit.terms):return False
            elif step.rule=="path_extend" and len(step.premises)==2:
                p,q=step.premises
                if p.predicate!="reach" or q.predicate!="edge" or p.negative or q.negative:return False
                if len(p.terms)!=2 or len(q.terms)!=2 or p.terms[1]!=q.terms[0] or (p.terms[0],q.terms[1])!=lit.terms:
                    return False
            else:return False
            for premise in step.premises:
                if premise not in by_literal or by_literal[premise].round>=step.round:return False
            pending.extend(step.premises)
    return visited==set(by_literal)


def quality(sc,draft):
    if draft is None or len(draft.answers)!=len(sc.request.queries):return False
    by={a.query:a for a in draft.answers}
    if by.keys()!=set(sc.request.queries):return False
    for q,status in zip(sc.request.queries,sc.expected):
        a=by[q]
        if a.status is not status:return False
        if not proof_valid(sc,a.support,q,status in (TruthStatus.SUPPORTED,TruthStatus.CONFLICT)):return False
        if not proof_valid(sc,a.refutation,q.opposite(),status in (TruthStatus.REFUTED,TruthStatus.CONFLICT)):return False
    return True


def variants(sc,clean):
    answers=list(clean.answers)
    idx=next(i for i,a in enumerate(answers) if a.status is TruthStatus.CONFLICT)
    sidx=next(i for i,a in enumerate(answers) if a.support)
    ridx=next(i for i,a in enumerate(answers) if a.refutation)
    def modified(i,answer):
        copy=answers.copy();copy[i]=answer;return Draft(tuple(copy))
    support=answers[sidx]
    proof=list(support.support)
    base_index=next(i for i,s in enumerate(proof) if s.rule is None)
    proof[base_index]=replace(proof[base_index],sources=("fonte-inexistente",))
    wrong=TruthStatus.UNKNOWN if answers[0].status is not TruthStatus.UNKNOWN else TruthStatus.SUPPORTED
    extra=Answer(Literal("reach",(sc.name,"extra")),TruthStatus.UNKNOWN,(),())
    return (
        ("clean",clean,None),
        ("missing",Draft(tuple(answers[1:])),IssueKind.MISSING),
        ("duplicate",Draft(tuple(answers+[answers[0]])),IssueKind.DUPLICATE),
        ("wrong_status",modified(0,replace(answers[0],status=wrong)),IssueKind.STATUS),
        ("missing_support",modified(sidx,replace(support,support=())),IssueKind.SUPPORT),
        ("missing_refutation",modified(ridx,replace(answers[ridx],refutation=())),IssueKind.REFUTATION),
        ("forged_source",modified(sidx,replace(support,support=tuple(proof))),IssueKind.SUPPORT),
        ("extra",Draft(tuple(answers+[extra])),IssueKind.EXTRA),
        ("conceal_conflict",modified(idx,replace(answers[idx],status=TruthStatus.SUPPORTED,refutation=())),IssueKind.REFUTATION),
    )


def alternative_proof_stress():
    """A valid alternate diamond path is not the engine's canonical proof."""
    a,b,c,d=("alt_a","alt_b","alt_c","alt_d")
    edges=[(a,b),(b,d),(a,c),(c,d)]
    facts=tuple(Fact(Literal("edge",pair),f"alternative-edge-{i}") for i,pair in enumerate(edges))
    x,y,z=map(Variable,("x","y","z"))
    rules=(Rule("edge_reach",(Literal("edge",(x,y)),),Literal("reach",(x,y))),
           Rule("path_extend",(Literal("reach",(x,z)),Literal("edge",(z,y))),Literal("reach",(x,y))))
    q=Literal("reach",(a,d))
    sc=Scenario("alternative",KnowledgeBase(facts,rules),QueryRequest((q,)),(TruthStatus.SUPPORTED,))
    closure=sc.knowledge.infer()
    canonical=grounded_draft(sc.request,closure)
    selected=canonical.answers[0].support[-1].premises[0].terms[1]
    other=c if selected==b else b
    first,second=Literal("edge",(a,other)),Literal("edge",(other,d))
    sources={f.literal:f.source for f in facts}
    intermediate=Literal("reach",(a,other))
    proof=(ProofStep(first,(sources[first],),None,(),0),
           ProofStep(second,(sources[second],),None,(),0),
           ProofStep(intermediate,(),"edge_reach",(first,),1),
           ProofStep(q,(),"path_extend",(intermediate,second),2))
    candidate=Draft((Answer(q,TruthStatus.SUPPORTED,proof,()),))
    review=review_draft(sc.request,candidate,closure)
    repaired=AthenasEngine(sc.knowledge,proof_mode="canonical").solve(sc.request,candidate=candidate)
    return {"independent_valid_before":quality(sc,candidate),"alert":not review.approved,
            "issues":[i.kind.value for i in review.issues],"independent_valid_after":quality(sc,repaired.answer),
            "canonical_midpoint":selected,"alternate_midpoint":other}


def evaluate(split,seed,count,ranker):
    counts=Counter();statuses=Counter();faults={}
    rows=[];timing=Counter()
    for i in range(count):
        sc=scenario(seed,i,split)
        statuses.update(t.value for t in sc.expected)
        t=perf_counter()
        direct=grounded_draft(sc.request,KnowledgeBase(sc.knowledge.facts).infer())
        timing["retrieval_seconds"]+=perf_counter()-t
        t=perf_counter()
        closure=sc.knowledge.infer();clean=grounded_draft(sc.request,closure)
        timing["inference_seconds"]+=perf_counter()-t
        counts["retrieval_correct"]+=sum(a.status is r for a,r in zip(direct.answers,sc.expected))
        counts["inference_correct"]+=sum(a.status is r for a,r in zip(clean.answers,sc.expected))
        counts["queries"]+=len(sc.expected)
        counts["retrieval_full_correct"]+=quality(sc,direct)
        counts["inference_full_correct"]+=quality(sc,clean)
        engine=AthenasEngine(sc.knowledge,ranker=ranker,proof_mode="canonical")
        t=perf_counter();result=engine.solve(sc.request);timing["engine_seconds"]+=perf_counter()-t
        counts["integrated_full_correct"]+=quality(sc,result.answer)
        counts["integrated_correct"]+=sum(a.status is r for a,r in zip(result.answer.answers,sc.expected)) if result.answer else 0
        counts["integrated_revised"]+=result.revised
        counts["neural_phrases"]+=sum(p.neural for p in result.phrases)
        # Deliberately low fact budget: no partial answer may be released.
        blocked=AthenasEngine(sc.knowledge,limits=InferenceLimits(max_facts=1),proof_mode="canonical").solve(sc.request)
        counts["budget_abstentions"]+=blocked.status is RunStatus.ABSTAINED and blocked.answer is None
        case={"case":sc.name,"queries":[str(q) for q in sc.request.queries],"expected":[s.value for s in sc.expected],
              "retrieval":[a.status.value for a in direct.answers],"inference":[a.status.value for a in clean.answers],
              "integrated":[a.status.value for a in result.answer.answers] if result.answer else [],"faults":[]}
        for label,draft,target in variants(sc,clean):
            stats=faults.setdefault(label,Counter())
            stats["cases"]+=1
            before=quality(sc,draft)
            t=perf_counter();review=review_draft(sc.request,draft,closure);timing["critic_only_seconds"]+=perf_counter()-t
            t=perf_counter();after_result=engine.solve(sc.request,candidate=draft);timing["repair_pipeline_seconds"]+=perf_counter()-t
            after=quality(sc,after_result.answer)
            alert=not review.approved
            stats["before_correct"]+=before;stats["after_correct"]+=after;stats["alerts"]+=alert
            stats["target_detected"]+=target is not None and any(issue.kind is target for issue in review.issues)
            counts["paired_total"]+=1;counts["paired_before_correct"]+=before;counts["paired_after_correct"]+=after
            counts["true_positive"]+=alert and not before;counts["false_positive"]+=alert and before
            counts["false_negative"]+=not alert and not before;counts["true_negative"]+=not alert and before
            counts["expected_issue_detected"]+=target is not None and any(issue.kind is target for issue in review.issues)
            case["faults"].append({"variant":label,"before_correct":before,"after_correct":after,
                                   "issues":[issue.kind.value for issue in review.issues],
                                   "target":target.value if target else None})
        rows.append(case)
    print(f"{split}: {dict(counts)}",flush=True)
    print(f"{split}: statuses={dict(statuses)} timing={dict(timing)}",flush=True)
    return {"counts":dict(counts),"statuses":dict(statuses),"faults":{k:dict(v) for k,v in faults.items()},
            "timing_seconds":dict(timing),"cases":rows}


def main():
    p=argparse.ArgumentParser();p.add_argument("--write-report",action="store_true");args=p.parse_args()
    payload=CHECKPOINT.read_bytes()
    model=NeuralLanguageModel.from_json(payload.decode("utf-8"))
    ranker=NeuralPhraseRanker(model)
    # Warm the immutable ranker's cache for both splits and measure cost explicitly.
    start=perf_counter()
    phrase_choices=[asdict(ranker.choose(s)) for s in TruthStatus]
    for choice in phrase_choices:choice["status"]=choice["status"].value
    rank_seconds=perf_counter()-start
    print(f"Python {platform.python_version()} | {platform.system()} {platform.machine()}",flush=True)
    result={"schema":1,"experiment":"E-009","environment":{"python":platform.python_version(),"system":platform.system(),"machine":platform.machine()},
            "checkpoint_sha256":hashlib.sha256(payload).hexdigest(),"dev_seed":DEV_SEED,"test_seed":TEST_SEED,
            "dev_cases":DEV_CASES,"test_cases":TEST_CASES,"neural_phrase_choices":phrase_choices,
            "ranker_warmup_seconds":rank_seconds,
            "development":evaluate("dev",DEV_SEED,DEV_CASES,ranker),
            "test":evaluate("test",TEST_SEED,TEST_CASES,ranker),
            "alternative_proof_stress":alternative_proof_stress()}
    if args.write_report:
        OUTPUT.parent.mkdir(parents=True,exist_ok=True)
        OUTPUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Alternative proof stress:",result["alternative_proof_stress"],flush=True)
    print("Neural choices:",phrase_choices,flush=True)


if __name__=="__main__":
    main()
