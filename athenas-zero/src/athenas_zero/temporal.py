"""Compositional, finite, controlled-Portuguese state interpretation.

The input is a description of events for the SAME explicit argument slots,
not evidence that anything happened in the world. This module never accesses
or mutates a knowledge base. All event effects are declared in a contract.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .portuguese import _words
from .semantic import SemanticLabel

MAX_TEXT = 512
MAX_WORDS = 64
MAX_EVENTS = 12
MAX_ALIASES = 128
MAX_LABELS = 16


class State(str, Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    UNKNOWN = "unknown"


# A reserved connector is not permitted inside an event alias.
# "X depois de Y" is retrospective; "X antes de Y" is chronological.
_FORWARD = (("e", "depois"), ("em", "seguida"), ("depois",), ("então",), ("e", "então"))
_BINARY = ((("depois", "de"), True), (("antes", "de"), False))
_RESERVED = frozenset(("não", "depois", "antes", "então", "seguida"))


@dataclass(frozen=True, slots=True)
class EventAlias:
    predicate: str
    arity: int
    words: tuple[str, ...]
    effect: State

    def __post_init__(self):
        SemanticLabel(self.predicate, self.arity)
        if (not isinstance(self.words, tuple) or not 1 <= len(self.words) <= 8
                or not all(isinstance(w, str) for w in self.words)
                or _words(" ".join(self.words)) != self.words
                or any(w in _RESERVED for w in self.words)
                or len(" ".join(self.words)) > 100):
            raise ValueError("Invalid event alias")
        if not isinstance(self.effect, State):
            raise ValueError("Invalid event effect")


@dataclass(frozen=True, slots=True)
class Event:
    alias: EventAlias
    negated: bool
    surface_index: int

    def __post_init__(self):
        if not isinstance(self.alias, EventAlias) or type(self.negated) is not bool:
            raise ValueError("Invalid parsed event")
        if type(self.surface_index) is not int or not 0 <= self.surface_index < MAX_EVENTS:
            raise ValueError("Invalid surface index")


@dataclass(frozen=True, slots=True)
class TemporalContract:
    labels: tuple[SemanticLabel, ...]
    aliases: tuple[EventAlias, ...]

    def __post_init__(self):
        if (not isinstance(self.labels, tuple) or not 1 <= len(self.labels) <= MAX_LABELS
                or not all(isinstance(x, SemanticLabel) for x in self.labels)
                or len({x.predicate for x in self.labels}) != len(self.labels)):
            raise ValueError("Invalid temporal labels")
        if (not isinstance(self.aliases, tuple) or not 1 <= len(self.aliases) <= MAX_ALIASES
                or not all(isinstance(x, EventAlias) for x in self.aliases)):
            raise ValueError("Invalid temporal aliases")
        allowed = {(x.predicate, x.arity) for x in self.labels}
        seen = set()
        for x in self.aliases:
            key = (x.arity, x.words)
            if (x.predicate, x.arity) not in allowed or key in seen:
                raise ValueError("Undeclared or ambiguous event alias")
            seen.add(key)
        if {(x.predicate, x.arity) for x in self.aliases} != allowed:
            raise ValueError("Every temporal label requires an alias")

    def to_object(self):
        return {"schema": 1, "kind": "controlled_temporal_contract",
                "labels": [{"predicate": x.predicate, "arity": x.arity} for x in self.labels],
                "aliases": [{"predicate": x.predicate, "arity": x.arity,
                             "phrase": " ".join(x.words), "effect": x.effect.value} for x in self.aliases]}

    @classmethod
    def from_object(cls, obj):
        if (not isinstance(obj, dict) or set(obj) != {"schema", "kind", "labels", "aliases"}
                or type(obj["schema"]) is not int or obj["schema"] != 1
                or obj["kind"] != "controlled_temporal_contract"
                or not isinstance(obj["labels"], list) or not isinstance(obj["aliases"], list)
                or not 1 <= len(obj["labels"]) <= MAX_LABELS
                or not 1 <= len(obj["aliases"]) <= MAX_ALIASES):
            raise ValueError("Invalid temporal contract schema")
        labels = []
        for x in obj["labels"]:
            if not isinstance(x, dict) or set(x) != {"predicate", "arity"}:
                raise ValueError("Invalid temporal label schema")
            labels.append(SemanticLabel(x["predicate"], x["arity"]))
        aliases = []
        for x in obj["aliases"]:
            if (not isinstance(x, dict) or set(x) != {"predicate", "arity", "phrase", "effect"}
                    or not isinstance(x["phrase"], str) or not 1 <= len(x["phrase"]) <= 100
                    or not isinstance(x["effect"], str)):
                raise ValueError("Invalid temporal alias schema")
            aliases.append(EventAlias(x["predicate"], x["arity"], _words(x["phrase"]), State(x["effect"])))
        return cls(tuple(labels), tuple(aliases))

    def initial_state(self, arity, initial=None):
        if type(arity) is not int or arity not in (1, 2):
            raise ValueError("Arity must be 1 or 2")
        states = {x.predicate: State.UNKNOWN for x in self.labels if x.arity == arity}
        if not states:
            raise ValueError("No labels for arity")
        if initial is not None:
            if not isinstance(initial, dict) or not set(initial) <= set(states):
                raise ValueError("Invalid initial state predicates")
            for k, v in initial.items():
                if not isinstance(v, str):
                    raise ValueError("Invalid initial state value")
                states[k] = State(v)
        return states

    def _parse(self, words, arity, resolver=None):
        # Longest connectors first. No precedence guessing for mixed binary
        # and chain operators; accept exactly one binary temporal relation.
        markers = sorted([(m, "binary", reverse) for m, reverse in _BINARY]
                         + [(m, "chain", False) for m in _FORWARD],
                         key=lambda x: -len(x[0]))
        parts = []; operators = []; start = i = 0
        while i < len(words):
            match = next((x for x in markers if words[i:i+len(x[0])] == x[0]), None)
            if match is None:
                i += 1; continue
            parts.append(words[start:i]); operators.append(match)
            i += len(match[0]); start = i
            if len(parts) >= MAX_EVENTS:
                return None, "event_limit"
        parts.append(words[start:])
        if any(not p for p in parts):
            return None, "empty_event"
        if any(x[1] == "binary" for x in operators) and len(operators) != 1:
            return None, "mixed_or_nested_temporal_scope"
        idx = {(a.arity, a.words): a for a in self.aliases}
        events = []
        for j, part in enumerate(parts):
            neg = part[0] == "não"
            key = part[1:] if neg else part
            alias = idx.get((arity, key))
            if alias is None and resolver is not None:
                alias = resolver(key, arity)
                if alias is not None and (not isinstance(alias, EventAlias) or alias.words != key
                        or alias.arity != arity or (alias.predicate, arity) not in {(x.predicate, x.arity) for x in self.labels}):
                    raise ValueError("Resolved event violates temporal contract")
            if alias is None:
                return None, "unknown_or_unsupported_event"
            events.append(Event(alias, neg, j))
        if operators and operators[0][2]:
            events.reverse()
        return tuple(events), None

    def interpret(self, text, arity, initial=None):
        return self._interpret(text, arity, initial)

    def _interpret(self, text, arity, initial=None, *, resolver=None):
        """Internal opt-in resolution hook. Exact aliases have priority."""
        states = self.initial_state(arity, initial)
        start = {k: v.value for k, v in sorted(states.items())}
        if not isinstance(text, str) or not 1 <= len(text) <= MAX_TEXT:
            raise ValueError("Invalid temporal description length")
        try:
            words = _words(text)
        except ValueError:
            return _abstention("unsupported_syntax", arity, start)
        if len(words) > MAX_WORDS:
            return _abstention("word_limit", arity, start)
        events, reason = self._parse(words, arity, resolver)
        if events is None:
            return _abstention(reason, arity, start)
        trace = []
        for i, event in enumerate(events):
            alias = event.alias
            before = states[alias.predicate]
            # Negation of occurrence is identity, not assignment to inactive.
            after = before if event.negated else alias.effect
            states[alias.predicate] = after
            trace.append({"chronological_index": i, "surface_index": event.surface_index,
                          "predicate": alias.predicate, "event": " ".join(alias.words),
                          "declared_effect": alias.effect.value, "negated_event": event.negated,
                          "before": before.value, "after": after.value})
        return {"scope": "hypothetical_temporal_description_only", "status": "interpreted",
                "reason": None, "arity": arity, "initial": start,
                "terminal": {k: v.value for k, v in sorted(states.items())},
                "active_predicates": sorted(k for k, v in states.items() if v is State.ACTIVE),
                "trace": trace}


def _abstention(reason, arity, initial):
    # No partial results, including when the last clause is unsupported.
    return {"scope": "hypothetical_temporal_description_only", "status": "abstained",
            "reason": reason, "arity": arity, "initial": initial,
            "terminal": None, "active_predicates": [], "trace": []}


def temporal_agreement(proposed, result):
    """Diagnostic agreement only. No rescue, replacement, execution or truth.

    An unknown state is lack of support, not contradiction. We distinguish
    this from a declared inactive state. This is not an authenticity check.
    """
    if (not isinstance(result, dict) or result.get("scope") != "hypothetical_temporal_description_only"
            or result.get("status") not in ("interpreted", "abstained")):
        raise ValueError("Expected temporal result")
    if isinstance(proposed, str):
        raise ValueError("Expected iterable of predicates, not text")
    p = frozenset(proposed)
    if not all(isinstance(k, str) and k.isidentifier() for k in p):
        raise ValueError("Invalid proposal label")
    if not p:
        return frozenset(), "proposer_abstained"
    if result["status"] == "abstained":
        return frozenset(), "temporal_abstention"
    terminal = result.get("terminal")
    if (not isinstance(terminal, dict) or not all(isinstance(k, str) and k.isidentifier()
            and isinstance(v, str) and v in ("active", "inactive", "unknown") for k, v in terminal.items())):
        raise ValueError("Invalid interpreted terminal state")
    active = frozenset(k for k, v in terminal.items() if v == "active")
    if result.get("active_predicates") != sorted(active):
        raise ValueError("Inconsistent temporal result")
    if not p <= set(terminal):
        return frozenset(), "temporal_label_contract_mismatch"
    if any(terminal[k] == "inactive" for k in p):
        return frozenset(), "temporal_state_inactive"
    if any(terminal[k] == "unknown" for k in p):
        return frozenset(), "temporal_state_unknown"
    if p != active:
        return frozenset(), "temporal_set_disagreement"
    return p, None
