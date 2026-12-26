"""Reversible UTF-8 byte tokenizer and deterministic byte-pair merges.

IDs 0..255 represent bytes; 256 and 257 are BOS/EOS; learned IDs start at 258.
No external tokenizer, normalization, pretrained weights, or regex segmentation.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
import json
from typing import Iterable

BOS = 256
EOS = 257
BASE_VOCAB = 258
MAX_MERGES = 1024
MAX_TOKEN_BYTES = 4096


def _replace_pair(ids: list[int], pair: tuple[int, int], replacement: int) -> list[int]:
    """Non-overlapping left-to-right replacement, including repeated bytes."""
    output = []
    k = 0
    while k < len(ids):
        if k+1 < len(ids) and (ids[k], ids[k+1]) == pair:
            output.append(replacement)
            k += 2
        else:
            output.append(ids[k])
            k += 1
    return output


def _utf8(text: str) -> bytes:
    if not isinstance(text, str):
        raise TypeError("Expected text")
    return text.encode("utf-8", errors="strict")


@dataclass(frozen=True, slots=True)
class Tokenizer:
    """An empty merge table is byte mode; nonempty tables implement byte BPE."""
    merges: tuple[tuple[int, int], ...] = ()
    _expansions: tuple[bytes, ...] = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        if not isinstance(self.merges, tuple) or len(self.merges) > MAX_MERGES:
            raise ValueError("Invalid or oversized merge table")
        expansions = [bytes([i]) for i in range(256)] + [b"", b""]
        seen = set()
        for pair in self.merges:
            if not isinstance(pair, tuple) or len(pair) != 2:
                raise ValueError("Each merge must be a pair")
            if any(type(t) is not int or not 0 <= t < len(expansions) or t in (BOS, EOS) for t in pair):
                raise ValueError("Merge references invalid, future, or special token")
            if pair in seen:
                raise ValueError("Duplicate merge")
            seen.add(pair)
            result = expansions[pair[0]] + expansions[pair[1]]
            if len(result) > MAX_TOKEN_BYTES:
                raise ValueError("Merged token exceeds byte limit")
            expansions.append(result)
        object.__setattr__(self, "_expansions", tuple(expansions))

    @property
    def vocab_size(self) -> int:
        return len(self._expansions)

    @classmethod
    def fit_bpe(cls, texts: Iterable[str], *, max_merges: int = 64,
                min_frequency: int = 2) -> Tokenizer:
        """Learn from the supplied documents only; ties use ascending pair IDs."""
        if type(max_merges) is not int or not 0 <= max_merges <= MAX_MERGES:
            raise ValueError("max_merges out of bounds")
        if type(min_frequency) is not int or min_frequency < 1:
            raise ValueError("min_frequency must be positive")
        if isinstance(texts, str):
            raise TypeError("Provide an iterable of documents, not a single string")
        documents = [list(_utf8(text)) for text in texts]
        if not documents:
            raise ValueError("Training corpus must not be empty")
        merges = []
        lengths = [1]*256 + [0,0]
        for _ in range(max_merges):
            counts = Counter(pair for doc in documents for pair in zip(doc, doc[1:])
                             if lengths[pair[0]]+lengths[pair[1]] <= MAX_TOKEN_BYTES)
            if not counts:
                break
            pair, frequency = min(counts.items(), key=lambda item: (-item[1], item[0]))
            if frequency < min_frequency:
                break
            replacement = BASE_VOCAB + len(merges)
            documents = [_replace_pair(doc, pair, replacement) for doc in documents]
            merges.append(pair)
            lengths.append(lengths[pair[0]]+lengths[pair[1]])
        return cls(tuple(merges))

    def encode(self, text: str, *, boundaries: bool = False) -> tuple[int, ...]:
        if type(boundaries) is not bool:
            raise TypeError("boundaries must be boolean")
        ids = list(_utf8(text))
        for index, pair in enumerate(self.merges):
            ids = _replace_pair(ids, pair, BASE_VOCAB+index)
        return tuple([BOS, *ids, EOS] if boundaries else ids)

    def token_bytes(self, token: int) -> bytes:
        if type(token) is not int or not 0 <= token < self.vocab_size or token in (BOS, EOS):
            raise ValueError("Expected a non-special vocabulary ID")
        return self._expansions[token]

    def decode(self, ids: Iterable[int], *, boundaries: bool = False) -> str:
        if type(boundaries) is not bool:
            raise TypeError("boundaries must be boolean")
        tokens = tuple(ids)
        if any(type(t) is not int or not 0 <= t < self.vocab_size for t in tokens):
            raise ValueError("Unknown or invalid ID")
        if boundaries:
            if len(tokens) < 2 or tokens[0] != BOS or tokens[-1] != EOS:
                raise ValueError("Expected leading BOS and trailing EOS")
            tokens = tokens[1:-1]
        payload = b"".join(self.token_bytes(t) for t in tokens)
        return payload.decode("utf-8", errors="strict")

    def to_json(self) -> str:
        return json.dumps({"schema":1,"kind":"utf8_byte_bpe","merges":self.merges},
                          indent=2) + "\n"

    @classmethod
    def from_json(cls, text: str) -> Tokenizer:
        def unique(pairs):
            out = {}
            for key, value in pairs:
                if key in out:
                    raise ValueError("Duplicate tokenizer JSON key")
                out[key] = value
            return out
        obj = json.loads(text, object_pairs_hook=unique)
        if (not isinstance(obj, dict) or obj.keys() != {"schema","kind","merges"}
                or type(obj["schema"]) is not int or obj["schema"] != 1
                or obj["kind"] != "utf8_byte_bpe" or not isinstance(obj["merges"], list)):
            raise ValueError("Unsupported tokenizer schema")
        if any(not isinstance(pair, list) for pair in obj["merges"]):
            raise ValueError("Invalid merge array")
        return cls(tuple(tuple(pair) for pair in obj["merges"]))
