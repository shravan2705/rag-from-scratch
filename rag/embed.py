"""Step 2: turn text into vectors.

This is TF-IDF, done by hand, so it runs offline with zero downloads.
Words that are rare across the documents get more weight than common ones.
Swap in a neural embedding model (sentence-transformers, Voyage, OpenAI...) by
replacing `fit` and `embed`: the rest of the pipeline does not change.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Dict, Iterable, List

STOP = set("""a an the and or but if then of to in on for with by at from as is are was were be been
it its this that these those you your we our they their i do does did not no can could should would
will so than too very just also into out up down over under about after before when what which who how
why where there here more most such only own same some any each other both few all""".split())

Vector = Dict[str, float]


def tokenize(text: str) -> List[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    out = []
    for w in words:
        if w in STOP or len(w) < 2:
            continue
        # crude stemming so "restarting", "restarts" and "restart" match
        for suf in ("ing", "ed", "es"):
            if len(w) > 4 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        else:
            if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
                w = w[:-1]
        out.append(w)
    return out


class TfidfEmbedder:
    def __init__(self):
        self.idf: Dict[str, float] = {}

    def fit(self, texts: Iterable[str]) -> "TfidfEmbedder":
        texts = list(texts)
        df = Counter()
        for t in texts:
            df.update(set(tokenize(t)))
        n = len(texts)
        self.idf = {w: math.log((1 + n) / (1 + c)) + 1 for w, c in df.items()}
        return self

    def embed(self, text: str) -> Vector:
        tf = Counter(tokenize(text))
        vec = {w: (1 + math.log(c)) * self.idf[w] for w, c in tf.items() if w in self.idf}
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {w: v / norm for w, v in vec.items()}


def cosine(a: Vector, b: Vector) -> float:
    """Vectors are already length-normalised, so cosine is just the dot product."""
    if len(a) > len(b):
        a, b = b, a
    return sum(v * b.get(w, 0.0) for w, v in a.items())
