"""Ask the runbooks a question.

    python ask.py "why is my pod in CrashLoopBackOff?"          # offline
    python ask.py --live "why is my pod in CrashLoopBackOff?"   # Claude writes the answer
"""
import argparse
from pathlib import Path

from rag.answer import answer_live, answer_offline
from rag.store import VectorStore

p = argparse.ArgumentParser()
p.add_argument("question")
p.add_argument("--live", action="store_true")
p.add_argument("-k", type=int, default=3)
a = p.parse_args()

index = Path("index.json")
store = VectorStore.load(index) if index.exists() else VectorStore.build(Path("docs"))
hits = store.search(a.question, a.k)

print(f"Q: {a.question}\n\nRetrieved:")
for i, (score, c) in enumerate(hits, 1):
    print(f"  [{i}] {score:.3f}  {c.heading}")
answer = answer_live(a.question, hits) if a.live else answer_offline(a.question, hits)
print(f"\nA: {answer}")
