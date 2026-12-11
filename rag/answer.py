"""Step 5: answer from the retrieved chunks only, with citations.

* offline: extractive. Picks the sentences that best match the question.
* --live:  Claude writes the answer, told to use only the sources and cite them.
Both refuse when retrieval found nothing relevant, instead of making something up.
"""
from __future__ import annotations

import re
from typing import List, Tuple

from .chunker import Chunk
from .embed import tokenize

MIN_SCORE = 0.12   # below this, the best chunk is not really about the question
MODEL = "claude-opus-5-5"
NOT_FOUND = "I couldn't find this in the runbooks."


def _sources(hits: List[Tuple[float, Chunk]]) -> str:
    return "\n\n".join(f"[{i}] ({c.heading})\n{c.text}" for i, (_, c) in enumerate(hits, 1))


def answer_offline(question: str, hits: List[Tuple[float, Chunk]], max_sentences: int = 3) -> str:
    if not hits or hits[0][0] < MIN_SCORE:
        return NOT_FOUND
    q = set(tokenize(question))
    top = hits[0][0]
    candidates = []
    for i, (score, c) in enumerate(hits, 1):
        if score < max(MIN_SCORE, top / 2):   # skip chunks that are only loosely related
            continue
        for sent in re.split(r"(?<=[.!?])\s+", c.text):
            overlap = len(q & set(tokenize(sent)))
            if overlap:
                candidates.append((overlap + 2 * score, i, sent.strip()))
    if not candidates:
        return NOT_FOUND
    best = sorted(candidates, key=lambda x: x[0], reverse=True)[:max_sentences]
    return " ".join(f"{s} [{i}]" for _, i, s in best)


def answer_live(question: str, hits: List[Tuple[float, Chunk]], client=None) -> str:
    if not hits or hits[0][0] < MIN_SCORE:
        return NOT_FOUND
    import anthropic
    client = client or anthropic.Anthropic()   # ANTHROPIC_API_KEY or `ant auth login`
    resp = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": "low"},       # short lookup answers don't need deep thinking
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        system=("Answer the on-call engineer's question using ONLY the numbered sources. "
                "Cite sources like [1] after each claim. If the sources don't contain the answer, "
                f"reply exactly: {NOT_FOUND} Keep it under 120 words."),
        messages=[{"role": "user", "content": f"Sources:\n{_sources(hits)}\n\nQuestion: {question}"}],
    )
    if resp.stop_reason == "refusal":
        return "[the model declined this request]"
    return "".join(b.text for b in resp.content if b.type == "text").strip()
