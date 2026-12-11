"""Step 3: store chunk vectors, and Step 4: retrieve the closest ones."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import List, Tuple

from .chunker import Chunk, load_folder
from .embed import TfidfEmbedder, Vector, cosine


class VectorStore:
    def __init__(self, embedder: TfidfEmbedder, chunks: List[Chunk], vectors: List[Vector]):
        self.embedder, self.chunks, self.vectors = embedder, chunks, vectors

    @classmethod
    def build(cls, folder: Path, max_words: int = 80, overlap: int = 15) -> "VectorStore":
        chunks = load_folder(folder, max_words, overlap)
        # Embed the heading too: "Disk full > Fix" is strong evidence of what a chunk is about.
        texts = [f"{c.heading}. {c.text}" for c in chunks]
        emb = TfidfEmbedder().fit(texts)
        return cls(emb, chunks, [emb.embed(t) for t in texts])

    def search(self, query: str, k: int = 3) -> List[Tuple[float, Chunk]]:
        q = self.embedder.embed(query)
        scored = sorted(((cosine(q, v), c) for v, c in zip(self.vectors, self.chunks)),
                        key=lambda x: x[0], reverse=True)
        return scored[:k]

    def save(self, path: Path) -> None:
        Path(path).write_text(json.dumps({
            "idf": self.embedder.idf,
            "chunks": [asdict(c) for c in self.chunks],
            "vectors": self.vectors,
        }))

    @classmethod
    def load(cls, path: Path) -> "VectorStore":
        data = json.loads(Path(path).read_text())
        emb = TfidfEmbedder()
        emb.idf = data["idf"]
        return cls(emb, [Chunk(**c) for c in data["chunks"]], data["vectors"])
