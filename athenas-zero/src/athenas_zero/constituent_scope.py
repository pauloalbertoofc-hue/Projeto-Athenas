"""E-028: finite learned constituent licenses and independent forest review.

A morphological hypothesis for the controlled corpus, not free Portuguese.
The only generalization here is across eligible modifier slots and locations.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from .factor_scope import ARTICLES, RELATIONS
from .implicit_scope import CONNECTORS, MAX_SPAN, ROLES, chart, declared_roles, flat_tokens, valid_role
from .operator_scope import ScopeError
from .portuguese import _digest
from .structured_scope import MAX_GROUPS, declared_result, group_trees, result

MODES = ("literal", "invariant", "head_only")
MAX_LICENSES = 4096
MAX_SUPPORT = 100000
LABELS = ROLES[:-1]


def modifier(word):
    # A surface hypothesis, not a semantic judgment: -mente is not sufficient
    # to establish that an adverb is harmless to scope.
    return len(word) > 5 and word.endswith("mente") and word.isalpha()


def _prefix(words, mode):
    if not words or modifier(words[0]):
        return None
    kept = [words[0]]
    run = 0
    for word in words[1:]:
        if modifier(word):
            # Modifiers must follow a lexical nucleus, never que or an article.
            if kept[-1] in ARTICLES | RELATIONS | {"que", "possível"}:
                return None
            run += 1
            if run > 2:
                return None
            if mode == "literal":
                kept.append(word)
        else:
            run = 0
            kept.append(word)
    return tuple(kept)


def constituent_key(words, role, mode="invariant"):
    """Return a bounded surface key; object binding is learned, not listed."""
    if (mode not in MODES or role not in LABELS or not isinstance(words, tuple)
            or not 1 <= len(words) <= MAX_SPAN or any(w in CONNECTORS for w in words)):
        return None
    if any(not isinstance(w, str) or not w.isalpha() for w in words):
        return None
    if role != "event":
        return _prefix(words, mode)
    if (len(words) < 5 or words[-4] not in ARTICLES
            or words[-2] not in RELATIONS
            or modifier(words[-3]) or modifier(words[-1])):
        return None
    front = _prefix(words[:-4], mode)
    if front is None:
        return None
    tail = (words[-4], words[-3], words[-2]) if mode != "head_only" else ("@object",)
    return front + tail + ("@place",)


@dataclass(frozen=True, slots=True)
class LicenseTable:
    """Counts of distinct annotated training families per (role, key)."""
    mode: str
    entries: tuple[tuple[str, tuple[str, ...], int], ...]

    def __post_init__(self):
        if self.mode not in MODES or not isinstance(self.entries, tuple) or not 1 <= len(self.entries) <= MAX_LICENSES:
            raise ValueError("Invalid constituent license table")
        for entry in self.entries:
            if not isinstance(entry, tuple) or len(entry) != 3:
                raise ValueError("Invalid constituent entry")
            role, key, count = entry
            if (role not in LABELS or not isinstance(key, tuple) or not 1 <= len(key) <= MAX_SPAN
                    or any(not isinstance(w, str) or not 1 <= len(w) <= 100 for w in key)
                    or type(count) is not int or not 1 <= count <= MAX_SUPPORT):
                raise ValueError("Invalid constituent entry")
        if tuple(sorted(self.entries)) != self.entries or len({(r,k) for r,k,_ in self.entries}) != len(self.entries):
            raise ValueError("Duplicate or unordered license entries")

    @classmethod
    def fit(cls, rows, mode):
        support = defaultdict(set)
        for row, tokens, roles in rows:
            if row["declared_control"]:
                continue
            for (i,j), labels in roles.items():
                for r in labels:
                    key = constituent_key(tokens[i:j], r, mode)
                    if key is not None:
                        support[r,key].add(row["group"])
        return cls(mode, tuple(sorted((r,k,len(groups)) for (r,k),groups in support.items())))

    def to_object(self):
        return {"schema":1,"kind":"constituent_licenses","mode":self.mode,
                "entries":[[r,list(k),n] for r,k,n in self.entries]}

    @classmethod
    def from_object(cls, obj):
        if (not isinstance(obj, dict) or set(obj) != {"schema","kind","mode","entries"}
                or type(obj["schema"]) is not int or obj["schema"] != 1
                or obj["kind"] != "constituent_licenses" or not isinstance(obj["entries"], list)
                or any(not isinstance(e,list) or len(e)!=3 or not isinstance(e[1],list) for e in obj["entries"])):
            raise ValueError("Invalid constituent license schema")
        return cls(obj["mode"], tuple((r,tuple(k),n) for r,k,n in obj["entries"]))

    def roles(self, tokens, declared, minimum):
        if type(minimum) is not int or not 1 <= minimum <= MAX_SUPPORT:
            raise ValueError("Invalid support threshold")
        lookup = {(r,k):n for r,k,n in self.entries}
        out = {}
        for i in range(len(tokens)):
            for j in range(i+1,min(len(tokens), i+MAX_SPAN)+1):
                w = tokens[i:j]
                if w[-1] in CONNECTORS:
                    break
                # Exact aliases retain precedence, even if their shape differs.
                rs = declared.get(w)
                if not rs:
                    rs = tuple(r for r in LABELS if valid_role(w,r)
                               and lookup.get((r,constituent_key(w,r,self.mode)),0)>=minimum)
                if rs:
                    out[i,j] = rs
        return out


def forest(tokens, roles):
    try:
        trees, operations = chart(tokens, roles)
        groups = group_trees(trees)
        if len(groups) > MAX_GROUPS:
            raise ScopeError("review_group_limit")
        return trees, groups, operations, None if trees else "no_complete_parse"
    except ScopeError as err:
        return (), (), None, str(err)


def critique(tokens, declared, candidate_signatures, critic, minimum):
    """Re-derive all complete trees independently from visible tokens.

    No gold, reference forest, scenario metadata, or original generator roles.
    Exact equality preserves attachment alternatives; no partial repair.
    """
    trees, groups, operations, reason = forest(tokens, critic.roles(tokens,declared,minimum))
    expected = tuple(t.signature for t in trees)
    candidate = tuple(candidate_signatures)
    return bool(expected and len(candidate)==len(set(candidate)) and set(candidate)==set(expected)), len(trees), operations, reason


@dataclass(frozen=True, slots=True)
class ConstituentProposer:
    generator: LicenseTable
    minimum: int
    critic: LicenseTable
    critic_minimum: int
    grammar_sha256: str
    declared_only: bool = False

    def __post_init__(self):
        if (not isinstance(self.generator,LicenseTable) or not isinstance(self.critic,LicenseTable)
                or self.generator.mode!="invariant" or self.critic.mode!="invariant"
                or type(self.minimum) is not int or not 1<=self.minimum<=MAX_SUPPORT
                or type(self.critic_minimum) is not int or not 1<=self.critic_minimum<=MAX_SUPPORT
                or type(self.declared_only) is not bool or not isinstance(self.grammar_sha256,str)
                or len(self.grammar_sha256)!=64 or any(c not in "0123456789abcdef" for c in self.grammar_sha256)):
            raise ValueError("Invalid constituent proposer")

    def to_object(self):
        return {"schema":1,"kind":"constituent_scope_proposer","generator":self.generator.to_object(),
                "minimum":self.minimum,"critic":self.critic.to_object(),"critic_minimum":self.critic_minimum,
                "grammar_sha256":self.grammar_sha256,"declared_only":self.declared_only}

    @classmethod
    def from_object(cls,o):
        if (not isinstance(o,dict) or set(o)!={"schema","kind","generator","minimum","critic","critic_minimum","grammar_sha256","declared_only"}
                or type(o["schema"]) is not int or o["schema"]!=1 or o["kind"]!="constituent_scope_proposer"):
            raise ValueError("Invalid constituent checkpoint")
        return cls(LicenseTable.from_object(o["generator"]),o["minimum"],LicenseTable.from_object(o["critic"]),
                   o["critic_minimum"],o["grammar_sha256"],o["declared_only"])

    def propose(self,grammar,contract,text):
        declared = declared_roles(grammar,contract)
        if _digest(grammar.to_object())!=self.grammar_sha256:
            raise ValueError("Constituent grammar mismatch")
        diag={"generator_operations":None,"critic_operations":None,"critic_trees":None,"critic_agrees":None}
        try:
            t=flat_tokens(text)
            known=declared_result(t,declared)
            if known["signatures"] or known["reason"]!="no_complete_parse":
                res=known
            elif self.declared_only:
                res=result(t,(),"constituent_policy_declared_only",source="constituent")
            else:
                trees,groups,ops,reason=forest(t,self.generator.roles(t,declared,self.minimum))
                diag["generator_operations"]=ops
                if trees:
                    ok,n,cops,creason=critique(t,declared,[x.signature for x in trees],self.critic,self.critic_minimum)
                    diag.update(critic_operations=cops,critic_trees=n,critic_agrees=ok)
                    res=result(t,trees if ok else (),"constituent_disagreement" if not ok else None,
                               source="constituent",envelope_count=len(trees),group_count=len(groups))
                    if not ok and creason not in (None,"no_complete_parse"):
                        res={**res,"reason":creason}
                else:
                    res=result(t,(),reason,source="constituent",envelope_count=0,group_count=0)
        except ScopeError as e:
            t=()
            res=result(t,(),str(e),source="constituent")
        return {"scope":"experimental_constituent_scope_proposal_only","tokens":list(t),**res,**diag}
