"""Chunk and embed docs/ and save the index to index.json.

    python build_index.py [--chunk-words 80] [--overlap 15]
"""
import argparse
from pathlib import Path

from rag.store import VectorStore

p = argparse.ArgumentParser()
p.add_argument("--chunk-words", type=int, default=80)
p.add_argument("--overlap", type=int, default=15)
a = p.parse_args()

store = VectorStore.build(Path("docs"), a.chunk_words, a.overlap)
store.save(Path("index.json"))
sources = sorted({c.source for c in store.chunks})
print(f"Indexed {len(sources)} documents into {len(store.chunks)} chunks "
      f"({a.chunk_words} words, {a.overlap} overlap), vocabulary {len(store.embedder.idf)} terms.")
for c in store.chunks[:3]:
    print(f"  {c.id:<30} {c.heading}")
print("  ...")
