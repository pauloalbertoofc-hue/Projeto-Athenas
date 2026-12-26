"""Unigram/bigram language-model baselines with additive smoothing."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from math import exp, fsum, isfinite, log
from types import MappingProxyType
from typing import Iterable, Mapping

from .numerics import _scalar
from .tokenization import BOS, EOS, Tokenizer


@dataclass(frozen=True, slots=True)
class LanguageMetrics:
    documents: int
    predicted_tokens: int
    utf8_bytes: int
    cross_entropy_nats: float
    perplexity: float
    bits_per_byte: float | None


@dataclass(frozen=True, slots=True)
class NGramModel:
    tokenizer: Tokenizer
    order: int
    alpha: float
    counts: Mapping[int | None, Mapping[int, int]]
    totals: Mapping[int | None, int]

    @classmethod
    def fit(cls, tokenizer: Tokenizer, texts: Iterable[str], *, order: int,
            alpha: float = 0.1) -> NGramModel:
        if not isinstance(tokenizer, Tokenizer):
            raise TypeError("Expected Tokenizer")
        if type(order) is not int or order not in (1,2):
            raise ValueError("Order must be 1 or 2")
        alpha = _scalar(alpha)
        if alpha <= 0 or not isfinite(alpha*(tokenizer.vocab_size-1)):
            raise ValueError("Invalid smoothing")
        if isinstance(texts, str):
            raise TypeError("Provide an iterable of documents")
        counts: dict[int | None, Counter] = {}
        documents = 0
        for text in texts:
            ids = tokenizer.encode(text, boundaries=True)
            documents += 1
            for prev, nxt in zip(ids, ids[1:]):
                key = prev if order == 2 else None
                counts.setdefault(key, Counter())[nxt] += 1
        if documents == 0:
            raise ValueError("Training corpus must not be empty")
        frozen = MappingProxyType({k: MappingProxyType(dict(v)) for k,v in counts.items()})
        totals = MappingProxyType({k:sum(v.values()) for k,v in counts.items()})
        return cls(tokenizer, order, alpha, frozen, totals)

    def log_probability(self, token: int, previous: int = BOS) -> float:
        v = self.tokenizer.vocab_size
        if type(token) is not int or not 0 <= token < v or token == BOS:
            raise ValueError("BOS is not a prediction target")
        if type(previous) is not int or not 0 <= previous < v or previous == EOS:
            raise ValueError("Invalid preceding token")
        key = previous if self.order == 2 else None
        count = self.counts.get(key, {}).get(token,0)
        total = self.totals.get(key,0)
        denominator = total + self.alpha*(v-1)
        if not isfinite(denominator):
            raise OverflowError("Smoothed denominator is non-finite")
        return log(count+self.alpha)-log(denominator)

    def probability(self, token: int, previous: int = BOS) -> float:
        return exp(self.log_probability(token, previous))

    def evaluate(self, texts: Iterable[str]) -> LanguageMetrics:
        if isinstance(texts,str):
            raise TypeError("Provide an iterable of documents")
        doc_count = token_count = byte_count = 0
        document_nll = []
        for text in texts:
            ids = self.tokenizer.encode(text, boundaries=True)
            doc_count += 1
            token_count += len(ids)-1
            byte_count += len(text.encode("utf-8"))
            document_nll.append(fsum(-self.log_probability(nxt,prev)
                                      for prev,nxt in zip(ids,ids[1:])))
        if not doc_count:
            raise ValueError("Evaluation corpus must not be empty")
        total = fsum(document_nll)
        ce = total/token_count
        return LanguageMetrics(doc_count,token_count,byte_count,ce,exp(ce),
                               total/(log(2)*byte_count) if byte_count else None)
