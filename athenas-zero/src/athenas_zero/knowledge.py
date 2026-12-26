"""Finite, function-free signed rule engine with explicit provenance.

No negation as failure, no arbitrary conclusions from conflicts, no external
models. Answers report support relative to this knowledge base, not world truth.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import json
import os
from pathlib import Path
import tempfile
from types import MappingProxyType
from typing import Iterable, Mapping


class InferenceLimitError(RuntimeError):
    """A complete closure could not be computed within the configured budget."""


def _text(value: str, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be nonempty text")
    return value


@dataclass(frozen=True, slots=True)
class Variable:
    name: str

    def __post_init__(self) -> None:
        if not _text(self.name, "Variable name").isidentifier():
            raise ValueError("Variable name must be an identifier")


@dataclass(frozen=True, slots=True)
class Literal:
    """A signed predicate, with constants (strings) or explicit Variable terms."""
    predicate: str
    terms: tuple[str | Variable, ...] = ()
    negative: bool = False

    def __post_init__(self) -> None:
        if not _text(self.predicate, "Predicate").isidentifier():
            raise ValueError("Predicate must be an identifier")
        if type(self.negative) is not bool:
            raise TypeError("negative must be boolean")
        if not isinstance(self.terms, tuple):
            raise TypeError("terms must be a tuple")
        for term in self.terms:
            if not isinstance(term, Variable):
                _text(term, "Constant")

    @property
    def ground(self) -> bool:
        return all(isinstance(term, str) for term in self.terms)

    @property
    def signature(self) -> tuple[str, int, bool]:
        return self.predicate, len(self.terms), self.negative

    @property
    def variables(self) -> frozenset[Variable]:
        return frozenset(t for t in self.terms if isinstance(t, Variable))

    def opposite(self) -> Literal:
        return Literal(self.predicate, self.terms, not self.negative)

    def __str__(self) -> str:
        args = ", ".join("?" + t.name if isinstance(t, Variable) else repr(t) for t in self.terms)
        return ("¬" if self.negative else "") + f"{self.predicate}({args})"


@dataclass(frozen=True, slots=True)
class Fact:
    literal: Literal
    source: str

    def __post_init__(self) -> None:
        if not isinstance(self.literal, Literal) or not self.literal.ground:
            raise ValueError("A fact must contain a ground literal")
        _text(self.source, "Source")


@dataclass(frozen=True, slots=True)
class Rule:
    name: str
    premises: tuple[Literal, ...]
    conclusion: Literal

    def __post_init__(self) -> None:
        _text(self.name, "Rule name")
        if not isinstance(self.premises, tuple) or not self.premises:
            raise ValueError("A rule must contain at least one premise")
        if not all(isinstance(p, Literal) for p in self.premises):
            raise TypeError("Premises must be literals")
        if not isinstance(self.conclusion, Literal):
            raise TypeError("Conclusion must be a literal")
        bound = frozenset().union(*(p.variables for p in self.premises))
        if not self.conclusion.variables <= bound:
            raise ValueError("Every conclusion variable must occur in the premises")


class TruthStatus(Enum):
    SUPPORTED = "supported"
    REFUTED = "refuted"
    CONFLICT = "conflict"
    UNKNOWN = "unknown"


@dataclass(frozen=True, slots=True)
class ProofStep:
    literal: Literal
    sources: tuple[str, ...]
    rule: str | None
    premises: tuple[Literal, ...]
    round: int


@dataclass(frozen=True, slots=True)
class Answer:
    query: Literal
    status: TruthStatus
    support: tuple[ProofStep, ...]
    refutation: tuple[ProofStep, ...]


def _unify(pattern: Literal, ground: Literal,
           binding: dict[Variable, str]) -> dict[Variable, str] | None:
    if pattern.signature != ground.signature:
        return None
    result = binding.copy()
    for t, value in zip(pattern.terms, ground.terms):
        if isinstance(t, Variable):
            if t in result and result[t] != value:
                return None
            result[t] = value
        elif t != value:
            return None
    return result


def _instantiate(literal: Literal, binding: dict[Variable, str]) -> Literal:
    return Literal(literal.predicate,
                   tuple(binding[t] if isinstance(t, Variable) else t for t in literal.terms),
                   literal.negative)


def _limit(value: int, name: str) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


@dataclass(frozen=True, slots=True)
class InferenceLimits:
    max_rounds: int = 128
    max_facts: int = 10_000
    max_matches: int = 100_000

    def __post_init__(self) -> None:
        for n in ("max_rounds", "max_facts", "max_matches"):
            _limit(getattr(self, n), n)


@dataclass(frozen=True, slots=True)
class InferenceResult:
    """A complete fixed point; one acyclic proof per supported signed literal."""
    steps: Mapping[Literal, ProofStep]
    rounds: int
    match_attempts: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "steps", MappingProxyType(dict(self.steps)))

    def match(self, pattern: Literal) -> tuple[Literal, ...]:
        """Retrieve all supported ground literals matching this signed pattern."""
        if not isinstance(pattern, Literal):
            raise TypeError("Expected a Literal")
        return tuple(lit for lit in self.steps if _unify(pattern, lit, {}) is not None)

    def _proof(self, literal: Literal) -> tuple[ProofStep, ...]:
        if literal not in self.steps:
            return ()
        visited: set[Literal] = set()
        pending = [literal]
        while pending:
            current = pending.pop()
            if current not in visited:
                visited.add(current)
                pending.extend(self.steps[current].premises)
        # Every derived premise belongs to a strictly earlier round.
        return tuple(sorted((self.steps[l] for l in visited),
                            key=lambda s: (s.round, str(s.literal))))

    def query(self, literal: Literal) -> Answer:
        if not isinstance(literal, Literal) or not literal.ground:
            raise ValueError("Query requires a ground Literal; use match for patterns")
        support = self._proof(literal)
        refutation = self._proof(literal.opposite())
        status = (TruthStatus.CONFLICT if support and refutation else
                  TruthStatus.SUPPORTED if support else
                  TruthStatus.REFUTED if refutation else TruthStatus.UNKNOWN)
        return Answer(literal, status, support, refutation)


@dataclass(frozen=True, slots=True, init=False)
class KnowledgeBase:
    """Immutable asserted facts and safe, signed, function-free rules."""
    facts: tuple[Fact, ...]
    rules: tuple[Rule, ...]

    def __init__(self, facts: Iterable[Fact] = (), rules: Iterable[Rule] = ()) -> None:
        facts, rules = tuple(facts), tuple(rules)
        if not all(isinstance(f, Fact) for f in facts):
            raise TypeError("facts must contain Fact objects")
        if not all(isinstance(r, Rule) for r in rules):
            raise TypeError("rules must contain Rule objects")
        if len({r.name for r in rules}) != len(rules):
            raise ValueError("Rule names must be unique")
        arities: dict[str, int] = {}
        def check(lit):
            arity = len(lit.terms)
            if arities.setdefault(lit.predicate, arity) != arity:
                raise ValueError(f"Inconsistent arity of {lit.predicate}")
        for fact in facts:
            check(fact.literal)
        for rule in rules:
            for p in (*rule.premises, rule.conclusion):
                check(p)
        object.__setattr__(self, "facts", tuple(dict.fromkeys(facts)))
        object.__setattr__(self, "rules", rules)

    def recall(self, pattern: Literal) -> tuple[Fact, ...]:
        if not isinstance(pattern, Literal):
            raise TypeError("Expected a Literal")
        return tuple(f for f in self.facts if _unify(pattern, f.literal, {}) is not None)

    def infer(self, limits: InferenceLimits = InferenceLimits()) -> InferenceResult:
        if not isinstance(limits, InferenceLimits):
            raise TypeError("Expected InferenceLimits")
        sources: dict[Literal, list[str]] = {}
        for f in self.facts:
            sources.setdefault(f.literal, []).append(f.source)
        if len(sources) > limits.max_facts:
            raise InferenceLimitError("Initial fact budget exceeded")
        steps = {p: ProofStep(p, tuple(ss), None, (), 0) for p, ss in sources.items()}
        attempts = 0
        for round_number in range(1, limits.max_rounds + 2):
            index: dict[tuple[str, int, bool], list[Literal]] = {}
            for literal in steps:
                index.setdefault(literal.signature, []).append(literal)
            new: dict[Literal, ProofStep] = {}
            for rule in self.rules:
                matches = [({}, ())]
                for premise in rule.premises:
                    next_matches = []
                    for binding, parents in matches:
                        for candidate in index.get(premise.signature, ()):
                            attempts += 1
                            if attempts > limits.max_matches:
                                raise InferenceLimitError("Rule-match budget exceeded")
                            updated = _unify(premise, candidate, binding)
                            if updated is not None:
                                next_matches.append((updated, parents + (candidate,)))
                    matches = next_matches
                    if not matches:
                        break
                for binding, parents in matches:
                    result = _instantiate(rule.conclusion, binding)
                    if result not in steps and result not in new:
                        new[result] = ProofStep(result, (), rule.name, parents, round_number)
                        if len(steps) + len(new) > limits.max_facts:
                            raise InferenceLimitError("Fact budget exceeded")
            if not new:
                return InferenceResult(steps, round_number-1, attempts)
            if round_number > limits.max_rounds:
                raise InferenceLimitError("Closure round budget exceeded")
            steps.update(new)
        raise AssertionError("Unreachable")

    def to_json(self) -> str:
        def encode(lit):
            return {"predicate": lit.predicate, "negative": lit.negative,
                    "terms": [{"variable": t.name} if isinstance(t, Variable) else t
                              for t in lit.terms]}
        data = {"schema": 1,
                "facts": [{"literal": encode(f.literal), "source": f.source} for f in self.facts],
                "rules": [{"name": r.name, "premises": [encode(p) for p in r.premises],
                           "conclusion": encode(r.conclusion)} for r in self.rules]}
        return json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n"

    @classmethod
    def from_json(cls, text: str) -> KnowledgeBase:
        def fields(obj, expected):
            if not isinstance(obj, dict) or obj.keys() != set(expected):
                raise ValueError("Invalid knowledge JSON fields")
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError("Duplicate JSON key")
                result[key] = value
            return result
        def array(value):
            if not isinstance(value, list):
                raise ValueError("Expected JSON array")
            return value
        def decode(obj):
            fields(obj, ("predicate", "negative", "terms"))
            def term(t):
                if isinstance(t, dict):
                    fields(t, ("variable",))
                    return Variable(t["variable"])
                if not isinstance(t, str):
                    raise ValueError("Invalid literal term")
                return t
            return Literal(obj["predicate"], tuple(term(t) for t in array(obj["terms"])), obj["negative"])
        obj = json.loads(text, object_pairs_hook=pairs)
        fields(obj, ("schema", "facts", "rules"))
        if type(obj["schema"]) is not int or obj["schema"] != 1:
            raise ValueError("Unsupported knowledge schema")
        facts, rules = [], []
        for f in array(obj["facts"]):
            fields(f, ("literal", "source"))
            facts.append(Fact(decode(f["literal"]), f["source"]))
        for r in array(obj["rules"]):
            fields(r, ("name", "premises", "conclusion"))
            rules.append(Rule(r["name"], tuple(decode(p) for p in array(r["premises"])),
                              decode(r["conclusion"])))
        return cls(facts, rules)

    def save(self, path: str | Path) -> None:
        """Atomically replace a local snapshot; the parent directory must exist."""
        destination = Path(path)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=destination.parent,
                                             delete=False) as file:
                temporary = Path(file.name)
                file.write(self.to_json())
                file.flush()
                os.fsync(file.fileno())
            os.replace(temporary, destination)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    @classmethod
    def load(cls, path: str | Path) -> KnowledgeBase:
        return cls.from_json(Path(path).read_text(encoding="utf-8"))
