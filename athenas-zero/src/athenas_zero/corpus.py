"""Manifest-verified split loading for the original synthetic Portuguese corpus."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
from unicodedata import normalize

SPLITS = ("train", "validation", "test")


@dataclass(frozen=True, slots=True)
class Document:
    id: str
    text: str

    def __post_init__(self):
        if not isinstance(self.id, str) or not self.id.strip():
            raise ValueError("Invalid document ID")
        if not isinstance(self.text, str) or not self.text.strip():
            raise ValueError("Invalid document text")
        self.text.encode("utf-8", errors="strict")


@dataclass(frozen=True, slots=True)
class Corpus:
    train: tuple[Document, ...]
    validation: tuple[Document, ...]
    test: tuple[Document, ...]

    def __post_init__(self):
        ids, texts = set(), set()
        for name in SPLITS:
            docs = getattr(self, name)
            if not isinstance(docs, tuple) or not docs:
                raise ValueError("Every split must be a nonempty tuple")
            for doc in docs:
                if not isinstance(doc, Document):
                    raise TypeError("Expected Document objects")
                # Detect exact and normalized duplicates, without changing model input.
                key = " ".join(normalize("NFC", doc.text).casefold().split())
                if doc.id in ids or key in texts:
                    raise ValueError("Duplicate document ID or normalized text in the corpus")
                ids.add(doc.id)
                texts.add(key)


def _json(text):
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError("Duplicate JSON key")
            out[key] = value
        return out
    return json.loads(text, object_pairs_hook=unique)


def load_corpus(directory: str | Path) -> Corpus:
    """Verify exact byte SHA-256 and counts, then reject duplicate IDs/text."""
    directory = Path(directory)
    manifest = _json((directory/"manifest.json").read_text(encoding="utf-8"))
    if (not isinstance(manifest, dict) or type(manifest.get("schema")) is not int
            or manifest["schema"] != 1 or not isinstance(manifest.get("splits"), dict)
            or manifest["splits"].keys() != set(SPLITS)):
        raise ValueError("Invalid corpus manifest")
    partitions = {}
    for name in SPLITS:
        meta = manifest["splits"][name]
        filename = name+".jsonl"
        if (not isinstance(meta, dict) or meta.get("file") != filename
                or type(meta.get("documents")) is not int or meta["documents"] <= 0):
            raise ValueError("Invalid split metadata")
        payload = (directory/filename).read_bytes()
        if hashlib.sha256(payload).hexdigest() != meta.get("sha256"):
            raise ValueError(f"SHA-256 mismatch: {name}")
        docs = []
        lines = payload.decode("utf-8",errors="strict").split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        for line in lines:
            row = _json(line)
            if not isinstance(row, dict) or row.keys() != {"id", "text"}:
                raise ValueError("Invalid document record")
            docs.append(Document(row["id"],row["text"]))
        if len(docs) != meta["documents"]:
            raise ValueError(f"Document count mismatch: {name}")
        partitions[name] = tuple(docs)
    return Corpus(**partitions)
