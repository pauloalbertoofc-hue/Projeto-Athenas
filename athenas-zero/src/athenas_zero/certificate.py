"""Verify finite signed proof certificates independently of forward chaining.

A certificate supplies one derivation of its root. It cannot certify absence
of the opposite literal; that requires a complete logical closure.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .knowledge import KnowledgeBase, Literal, ProofStep, Variable

MAX_CERTIFICATE_STEPS=10000


class CertificateCode(Enum):
    EMPTY="empty_proof"
    LIMIT="proof_limit"
    MALFORMED="malformed_step"
    DUPLICATE="duplicate_step"
    ROOT="missing_root"
    SOURCE="invalid_base_provenance"
    RULE="unknown_or_invalid_rule"
    MATCH="inconsistent_rule_instance"
    PREMISE="missing_premise"
    ORDER="invalid_derivation_rank"
    UNRELATED="unrelated_step"


@dataclass(frozen=True,slots=True)
class CertificateIssue:
    code: CertificateCode
    literal: Literal | None


@dataclass(frozen=True,slots=True)
class CertificateResult:
    issues: tuple[CertificateIssue,...]
    checked_steps: int

    @property
    def valid(self):
        return not self.issues


def valid_step(step):
    return (isinstance(step,ProofStep) and isinstance(step.literal,Literal) and step.literal.ground
            and isinstance(step.sources,tuple) and all(isinstance(x,str) and x.strip() for x in step.sources)
            and (step.rule is None or isinstance(step.rule,str) and bool(step.rule.strip()))
            and isinstance(step.premises,tuple) and all(isinstance(x,Literal) and x.ground for x in step.premises)
            and type(step.round) is int and step.round>=0)


def _matches(pattern,ground,binding):
    """Check a declared rule instance with a single consistent substitution.

    Deliberately does not invoke the forward-chain unifier or derive closure.
    Premises are supplied in the rule's declared order.
    """
    if (pattern.predicate!=ground.predicate or pattern.negative!=ground.negative
        or len(pattern.terms)!=len(ground.terms)):
        return False
    for term,constant in zip(pattern.terms,ground.terms):
        if isinstance(term,Variable):
            if term in binding and binding[term]!=constant:
                return False
            binding[term]=constant
        elif term!=constant:
            return False
    return True


def verify_certificate(knowledge: KnowledgeBase,root: Literal,proof: tuple[ProofStep,...],
                       *,max_steps=MAX_CERTIFICATE_STEPS) -> CertificateResult:
    """Check any finite valid proof DAG, including alternate derivations.

    Base citations may be a nonempty subset of the actual sources for that
    exact signed literal. Every supplied step must be needed by the root.
    Derivation ranks must strictly increase along every dependency; they
    need not equal the canonical engine's earliest inference round.
    """
    if not isinstance(knowledge,KnowledgeBase) or not isinstance(root,Literal) or not root.ground:
        raise TypeError("Expected knowledge base and ground root")
    if type(max_steps) is not int or not 1<=max_steps<=MAX_CERTIFICATE_STEPS:
        raise ValueError("Invalid certificate step budget")
    if not isinstance(proof,tuple):
        raise TypeError("Proof must be a tuple")
    def fail(code,literal=None,checked=0):
        return CertificateResult((CertificateIssue(code,literal),),checked)
    if not proof:
        return fail(CertificateCode.EMPTY,root)
    if len(proof)>max_steps:
        return fail(CertificateCode.LIMIT,root)
    steps={}
    for step in proof:
        if not valid_step(step):
            return fail(CertificateCode.MALFORMED)
        if step.literal in steps:
            return fail(CertificateCode.DUPLICATE,step.literal)
        steps[step.literal]=step
    if root not in steps:
        return fail(CertificateCode.ROOT,root)
    asserted={}
    for fact in knowledge.facts:
        asserted.setdefault(fact.literal,set()).add(fact.source)
    rules={r.name:r for r in knowledge.rules}
    visited=set(); pending=[root]
    while pending:
        lit=pending.pop()
        if lit in visited:
            continue
        visited.add(lit);step=steps[lit]
        if step.rule is None:
            # A subset of actual cited sources is enough to prove a base fact.
            if (step.round!=0 or step.premises or not step.sources
                or len(set(step.sources))!=len(step.sources)
                or not set(step.sources)<=asserted.get(lit,set())):
                return fail(CertificateCode.SOURCE,lit,len(visited))
            continue
        rule=rules.get(step.rule)
        if rule is None or step.sources or len(step.premises)!=len(rule.premises):
            return fail(CertificateCode.RULE,lit,len(visited))
        binding={}
        if not _matches(rule.conclusion,lit,binding) or not all(
                _matches(pattern,actual,binding) for pattern,actual in zip(rule.premises,step.premises)):
            return fail(CertificateCode.MATCH,lit,len(visited))
        for premise in step.premises:
            if premise not in steps:
                return fail(CertificateCode.PREMISE,premise,len(visited))
            if steps[premise].round>=step.round:
                return fail(CertificateCode.ORDER,lit,len(visited))
        pending.extend(step.premises)
    if len(visited)!=len(steps):
        unrelated=next(lit for lit in steps if lit not in visited)
        return fail(CertificateCode.UNRELATED,unrelated,len(visited))
    return CertificateResult((),len(visited))
