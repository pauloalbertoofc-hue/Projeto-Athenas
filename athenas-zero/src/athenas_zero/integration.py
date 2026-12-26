"""Grounded experimental orchestration: structured queries, review, safe rendering.

The symbolic closure is authoritative relative to supplied facts/rules. Neural
language models only rank pre-approved surface formulations; they never set a
truth status or supply evidence. No natural-language parsing is claimed.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json
from math import isfinite

from .knowledge import (Answer, InferenceLimitError, InferenceLimits, InferenceResult,
                        KnowledgeBase, Literal, ProofStep, TruthStatus)
from .certificate import valid_step as _valid_step, verify_certificate
from .language_model import ContextDataset, NeuralLanguageModel
from .transformer import CausalTransformer

MAX_QUERIES = 32
MAX_DRAFT_ITEMS = 128

# Explicitly scoped to the provided knowledge base, not the external world.
_FORMULATIONS = {
    TruthStatus.SUPPORTED: (
        "A base contém evidência favorável, sem evidência contrária.",
        "Há suporte para a consulta e nenhuma refutação na base."),
    TruthStatus.REFUTED: (
        "A base contém evidência contrária, sem evidência favorável.",
        "Há refutação da consulta e nenhum suporte na base."),
    TruthStatus.CONFLICT: (
        "A base contém evidências favoráveis e contrárias.",
        "Há suporte e refutação; a base está em conflito quanto à consulta."),
    TruthStatus.UNKNOWN: (
        "A base não contém evidência favorável nem contrária.",
        "Não há suporte nem refutação na base; a conclusão permanece desconhecida."),
}


@dataclass(frozen=True, slots=True)
class QueryRequest:
    queries: tuple[Literal, ...]

    def __post_init__(self):
        if not isinstance(self.queries,tuple) or not 1<=len(self.queries)<=MAX_QUERIES:
            raise ValueError("Expected 1..32 queries in a tuple")
        if not all(isinstance(x,Literal) and x.ground for x in self.queries):
            raise ValueError("All queries must be ground literals")
        if len(set(self.queries))!=len(self.queries):
            raise ValueError("Duplicate requested query")


@dataclass(frozen=True, slots=True)
class Draft:
    """An untrusted structured candidate. Wrong, omitted, or repeated claims are reviewable."""
    answers: tuple[Answer, ...]

    def __post_init__(self):
        if not isinstance(self.answers,tuple) or len(self.answers)>MAX_DRAFT_ITEMS:
            raise ValueError("Invalid draft length/type")
        for a in self.answers:
            if (not isinstance(a,Answer) or not isinstance(a.query,Literal) or not a.query.ground
                or not isinstance(a.status,TruthStatus) or not isinstance(a.support,tuple)
                or not isinstance(a.refutation,tuple)
                or not all(_valid_step(s) for s in (*a.support,*a.refutation))):
                raise ValueError("Malformed structured answer")


class IssueKind(Enum):
    MISSING = "missing_query"
    EXTRA = "extra_query"
    DUPLICATE = "duplicate_query"
    STATUS = "incorrect_status"
    SUPPORT = "invalid_support"
    REFUTATION = "invalid_refutation"


@dataclass(frozen=True, slots=True)
class ReviewIssue:
    kind: IssueKind
    query: Literal


@dataclass(frozen=True, slots=True)
class Review:
    issues: tuple[ReviewIssue,...]

    @property
    def approved(self):
        return not self.issues


def grounded_draft(request: QueryRequest, closure: InferenceResult) -> Draft:
    if not isinstance(request,QueryRequest) or not isinstance(closure,InferenceResult):
        raise TypeError("Expected request and complete inference result")
    return Draft(tuple(closure.query(q) for q in request.queries))


def _same_proof(actual,expected):
    """Compare the engine's canonical proof set; accept ordering, not duplicates.

    Alternative logically valid proofs are not certified by this limited
    verifier. It must never treat a forged provenance as equivalent.
    """
    try:
        return len(actual)==len(expected) and set(actual)==set(expected)
    except TypeError:
        return False


def review_draft(request: QueryRequest, draft: Draft, closure: InferenceResult, *,
                 knowledge: KnowledgeBase | None=None) -> Review:
    """Check coverage, signed status and both proofs.

    With knowledge, independently verify any proof certificate against the
    same trusted knowledge base that produced closure. Without knowledge,
    retain the 0.0.9 canonical comparison for historical reproducibility.
    """
    if knowledge is not None and not isinstance(knowledge,KnowledgeBase):
        raise TypeError("Expected KnowledgeBase")
    if not isinstance(draft,Draft):
        raise TypeError("Expected Draft")
    expected={a.query:a for a in grounded_draft(request,closure).answers}
    def matches_proof(actual,canonical,root):
        if knowledge is None:
            return _same_proof(actual,canonical)
        # Completeness of each polarity comes from the trusted closure.
        return verify_certificate(knowledge,root,actual).valid if canonical else not actual
    seen=set();issues=[]
    for answer in draft.answers:
        q=answer.query
        if q in seen:
            issues.append(ReviewIssue(IssueKind.DUPLICATE,q))
        seen.add(q)
        if q not in expected:
            issues.append(ReviewIssue(IssueKind.EXTRA,q))
            continue
        ref=expected[q]
        if answer.status is not ref.status:
            issues.append(ReviewIssue(IssueKind.STATUS,q))
        if not matches_proof(answer.support,ref.support,q):
            issues.append(ReviewIssue(IssueKind.SUPPORT,q))
        if not matches_proof(answer.refutation,ref.refutation,q.opposite()):
            issues.append(ReviewIssue(IssueKind.REFUTATION,q))
    for q in request.queries:
        if q not in seen:
            issues.append(ReviewIssue(IssueKind.MISSING,q))
    return Review(tuple(issues))


@dataclass(frozen=True, slots=True)
class PhraseScore:
    phrase: str
    bits_per_byte: float


@dataclass(frozen=True, slots=True)
class PhraseChoice:
    status: TruthStatus
    phrase: str
    scores: tuple[PhraseScore,...]
    neural: bool


def formulations(status: TruthStatus) -> tuple[str,...]:
    if not isinstance(status,TruthStatus):
        raise TypeError("Expected TruthStatus")
    return _FORMULATIONS[status]


class NeuralPhraseRanker:
    """Use an internally trained checkpoint for a *closed* phrasing choice.

    Compare teacher-forced negative log likelihood per original UTF-8 byte,
    including EOS. Scores are not confidence in the proposition or evidence.
    """
    def __init__(self, model: NeuralLanguageModel | CausalTransformer):
        if not isinstance(model,(NeuralLanguageModel,CausalTransformer)):
            raise TypeError("Expected an Athenas own neural language model")
        # Private fixed-weight snapshot; phrase rankings may be safely cached.
        self._model=type(model).from_json(model.to_json())
        self._cache={}

    def choose(self,status: TruthStatus) -> PhraseChoice:
        phrases=formulations(status)
        if status in self._cache:
            return self._cache[status]
        scored=[]
        for phrase in phrases:
            data=ContextDataset.from_texts(self._model.tokenizer,(phrase,),self._model.window)
            score=self._model.evaluate(data).bits_per_byte
            if score is None or not isfinite(score) or score<0:
                raise ValueError("Invalid language score")
            scored.append(PhraseScore(phrase,score))
        selected=min(scored,key=lambda s:s.bits_per_byte)
        choice=PhraseChoice(status,selected.phrase,tuple(scored),True)
        self._cache[status]=choice
        return choice


def choose_phrasing(status,ranker=None):
    default=formulations(status)[0]
    if ranker is None:
        return PhraseChoice(status,default,(),False)
    if not isinstance(ranker,NeuralPhraseRanker):
        raise TypeError("Expected NeuralPhraseRanker")
    try:
        choice=ranker.choose(status)
        # Defense in depth: ranking cannot introduce arbitrary text.
        if (not isinstance(choice,PhraseChoice) or choice.status is not status
            or choice.phrase not in formulations(status) or not choice.neural
            or not isinstance(choice.scores,tuple) or not all(isinstance(s,PhraseScore) for s in choice.scores)
            or tuple(s.phrase for s in choice.scores)!=formulations(status)
            or not all(isfinite(s.bits_per_byte) and s.bits_per_byte>=0 for s in choice.scores)
            or choice.phrase!=min(choice.scores,key=lambda s:s.bits_per_byte).phrase):
            raise ValueError("Unapproved formulation")
        return choice
    except (ValueError,ArithmeticError,TypeError):
        return PhraseChoice(status,default,(),False)


class RunStatus(Enum):
    VERIFIED = "verified"
    ABSTAINED = "abstained"


@dataclass(frozen=True, slots=True)
class EngineResult:
    status: RunStatus
    draft: Draft | None
    answer: Draft | None
    initial_review: Review | None
    final_review: Review | None
    phrases: tuple[PhraseChoice,...]
    reason: str | None
    closure_facts: int
    match_attempts: int

    @property
    def revised(self):
        return self.initial_review is not None and not self.initial_review.approved and self.status is RunStatus.VERIFIED

    def render(self):
        """Human-facing deterministic rendering; facts/sources are not model-generated."""
        if self.status is RunStatus.ABSTAINED:
            return "Abstenção: "+(self.reason or "não foi possível verificar a resposta.")
        if self.answer is None or self.final_review is None or not self.final_review.approved:
            raise ValueError("No verified answer")
        if len(self.phrases)!=len(self.answer.answers) or any(
            c.status is not a.status or c.phrase not in formulations(a.status)
            for a,c in zip(self.answer.answers,self.phrases)):
            raise ValueError("Unapproved rendering")
        lines=["Conclusões relativas exclusivamente à base de conhecimento fornecida."]
        for answer,phrase in zip(self.answer.answers,self.phrases):
            lines.append(f"\n{answer.query}: {phrase.phrase}")
            for label,proof in (("Suporte",answer.support),("Refutação",answer.refutation)):
                if proof:
                    lines.append(label+":")
                    for step in proof:
                        # Quote source and rule names; do not treat them as instructions.
                        origin=("fontes="+json.dumps(step.sources,ensure_ascii=False)
                                if step.rule is None else
                                "regra="+json.dumps(step.rule,ensure_ascii=False)+
                                "; premissas="+json.dumps([str(p) for p in step.premises],ensure_ascii=False))
                        lines.append(f"  - {step.literal} [{origin}]")
        return "\n".join(lines)


class AthenasEngine:
    """Finite, structured integration. Never publishes an unreviewed draft."""
    def __init__(self,knowledge: KnowledgeBase,*,ranker: NeuralPhraseRanker | None=None,
                 limits: InferenceLimits=InferenceLimits(), proof_mode="general"):
        if not isinstance(knowledge,KnowledgeBase) or not isinstance(limits,InferenceLimits):
            raise TypeError("Expected knowledge base and limits")
        if ranker is not None and not isinstance(ranker,NeuralPhraseRanker):
            raise TypeError("Expected own-model phrase ranker")
        if proof_mode not in ("general","canonical"):
            raise ValueError("Unknown proof mode")
        self.proof_mode=proof_mode
        self.knowledge=knowledge
        self.ranker=ranker
        self.limits=limits

    def solve(self,request: QueryRequest,*,candidate: Draft | None=None,repair=True) -> EngineResult:
        """Default draft uses asserted facts only; review against complete closure.

        If review disagrees, repair by reconstruing the answer from the trusted
        closure, then review again. With repair=False, reject faulty drafts.
        Incomplete closure always causes global abstention, not UNKNOWN.
        """
        if not isinstance(request,QueryRequest) or (candidate is not None and not isinstance(candidate,Draft)):
            raise TypeError("Expected structured request and optional draft")
        if type(repair) is not bool:
            raise TypeError("repair must be bool")
        try:
            closure=self.knowledge.infer(self.limits)
            if candidate is None:
                direct=KnowledgeBase(self.knowledge.facts).infer(self.limits)
                candidate=grounded_draft(request,direct)
        except InferenceLimitError as exc:
            return EngineResult(RunStatus.ABSTAINED,None,None,None,None,(),
                                "fecho lógico incompleto: "+str(exc),0,0)
        authority=self.knowledge if self.proof_mode=="general" else None
        initial=review_draft(request,candidate,closure,knowledge=authority)
        if not initial.approved and not repair:
            return EngineResult(RunStatus.ABSTAINED,candidate,None,initial,None,(),
                                "rascunho reprovado pela revisão; reparo desativado.",
                                len(closure.steps),closure.match_attempts)
        answer=grounded_draft(request,closure) if not initial.approved else candidate
        # Canonical task order even when a valid candidate listed items differently.
        by_query={a.query:a for a in answer.answers}
        answer=Draft(tuple(by_query[q] for q in request.queries))
        final=review_draft(request,answer,closure,knowledge=authority)
        if not final.approved:
            return EngineResult(RunStatus.ABSTAINED,candidate,None,initial,final,(),
                                "reparo não passou pela segunda revisão.",len(closure.steps),closure.match_attempts)
        # Rank only once per distinct verified status; never feed model output to inference.
        choices={}
        for a in answer.answers:
            if a.status not in choices:
                choices[a.status]=choose_phrasing(a.status,self.ranker)
        phrases=tuple(choices[a.status] for a in answer.answers)
        return EngineResult(RunStatus.VERIFIED,candidate,answer,initial,final,phrases,None,
                            len(closure.steps),closure.match_attempts)
