"""Measure retrieval quality instead of guessing.

A hit means the retrieved chunk comes from the right document AND the right section
(e.g. "Fix", not "Symptoms"): that's what the answer step needs.

hit@1  = the right section is the top result
hit@3  = the right section is somewhere in the top 3
MRR    = mean of 1/rank of the first correct result (1.0 is perfect)
refuse = out-of-scope questions correctly scored below the answer threshold

    python evaluate.py
"""
import json
from pathlib import Path

from rag.answer import MIN_SCORE
from rag.store import VectorStore

QUESTIONS = json.loads(Path("eval_questions.json").read_text())


def evaluate(store):
    in_scope = [x for x in QUESTIONS if x["source"]]
    oos = [x for x in QUESTIONS if not x["source"]]
    h1 = h3 = rr = 0.0
    misses = []
    for x in in_scope:
        ranked = [c for _, c in store.search(x["q"], k=len(store.chunks))]
        ok = [c.source == x["source"] and c.heading.endswith("> " + x["section"]) for c in ranked]
        rank = ok.index(True) + 1
        h1 += rank == 1
        h3 += rank <= 3
        rr += 1 / rank
        if rank > 1:
            misses.append((x["q"], rank, ranked[0].heading))
    refused = sum(store.search(x["q"], 1)[0][0] < MIN_SCORE for x in oos)
    n = len(in_scope)
    return {"hit@1": h1 / n, "hit@3": h3 / n, "mrr": rr / n, "refused": f"{refused}/{len(oos)}", "misses": misses}


if __name__ == "__main__":
    print(f"{len(QUESTIONS)} questions ({sum(1 for x in QUESTIONS if not x['source'])} out of scope)\n")
    print(f"{'chunk size':<12}{'chunks':>7}{'hit@1':>8}{'hit@3':>8}{'MRR':>7}{'refused':>9}")
    for words in (30, 80, 200):
        store = VectorStore.build(Path("docs"), max_words=words, overlap=min(15, words // 4))
        r = evaluate(store)
        print(f"{str(words) + ' words':<12}{len(store.chunks):>7}{r['hit@1']:>8.0%}{r['hit@3']:>8.0%}"
              f"{r['mrr']:>7.2f}{r['refused']:>9}")
        for q, rank, got in r["misses"]:
            print(f"    miss: {q!r} -> right section at rank {rank}, top was {got}")
