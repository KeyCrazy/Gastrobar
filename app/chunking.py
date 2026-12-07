"""Tres estrategias de chunking con parámetros fijos del experimento."""
from __future__ import annotations

import re
from typing import Callable

import numpy as np

SENT_SPLIT = re.compile(r"(?<=[.!?])\s+")

# Parámetros fijos (Entrega 1 corregida)
FIXED_SIZE = 128
FIXED_OVERLAP = 32
SENTENCE_MAX = 5
SENTENCE_OVERLAP = 1
SEMANTIC_THRESHOLD = 0.80


def split_sentences(text: str) -> list[str]:
    parts = [s.strip() for s in SENT_SPLIT.split(text.replace("\n", " ")) if s.strip()]
    return parts or [text.strip()]


def tokenize_words(text: str) -> list[str]:
    return text.split()


def prefix_title(title: str, chunk: str) -> str:
    return f"[{title}] {chunk.strip()}"


def chunk_fixed_size(text: str, title: str) -> list[str]:
    words = tokenize_words(text)
    if not words:
        return [prefix_title(title, text)]
    step = max(FIXED_SIZE - FIXED_OVERLAP, 1)
    chunks = []
    i = 0
    while i < len(words):
        piece = " ".join(words[i : i + FIXED_SIZE])
        chunks.append(prefix_title(title, piece))
        if i + FIXED_SIZE >= len(words):
            break
        i += step
    return chunks


def chunk_sentence_aware(text: str, title: str) -> list[str]:
    sents = split_sentences(text)
    chunks = []
    i = 0
    while i < len(sents):
        piece = " ".join(sents[i : i + SENTENCE_MAX])
        chunks.append(prefix_title(title, piece))
        if i + SENTENCE_MAX >= len(sents):
            break
        i += max(SENTENCE_MAX - SENTENCE_OVERLAP, 1)
    return chunks


def chunk_semantic(text: str, title: str, encode_fn: Callable[[list[str]], np.ndarray]) -> list[str]:
    sents = split_sentences(text)
    if len(sents) == 1:
        return [prefix_title(title, sents[0])]
    vecs = encode_fn(sents)
    norms = np.linalg.norm(vecs, axis=1, keepdims=True) + 1e-12
    vecs = vecs / norms
    groups: list[list[str]] = [[sents[0]]]
    current = vecs[0]
    count = 1
    for sent, vec in zip(sents[1:], vecs[1:]):
        sim = float(np.dot(current, vec))
        if sim >= SEMANTIC_THRESHOLD:
            groups[-1].append(sent)
            current = (current * count + vec) / (count + 1)
            current = current / (np.linalg.norm(current) + 1e-12)
            count += 1
        else:
            groups.append([sent])
            current = vec
            count = 1
    # fusionar grupos demasiado pequeños (evita chunks de 1 oración diluidos)
    merged: list[list[str]] = []
    for g in groups:
        if merged and len(" ".join(merged[-1]).split()) < 40:
            merged[-1].extend(g)
        else:
            merged.append(g)
    return [prefix_title(title, " ".join(g)) for g in merged]


def chunk_document(text: str, title: str, strategy: str, encode_fn=None) -> list[str]:
    if strategy == "fixed-size":
        return chunk_fixed_size(text, title)
    if strategy == "sentence-aware":
        return chunk_sentence_aware(text, title)
    if strategy == "semantic":
        if encode_fn is None:
            raise ValueError("semantic chunking requiere encode_fn")
        return chunk_semantic(text, title, encode_fn)
    raise ValueError(strategy)
