"""Step 1: split documents into chunks small enough to retrieve precisely."""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass
class Chunk:
    id: str        # e.g. "disk-full.md#2"
    source: str    # file name
    heading: str   # "Runbook: Disk full on a node > Fix"
    text: str


def split_markdown(source: str, markdown: str, max_words: int = 80, overlap: int = 15) -> List[Chunk]:
    """Split by headings first (keeps each section's meaning together),
    then cut long sections into windows of `max_words` with `overlap` words shared."""
    title, section, chunks = source, "", []
    buf: List[str] = []

    def flush():
        words = " ".join(buf).split()
        buf.clear()
        if not words:
            return
        step = max(1, max_words - overlap)
        for start in range(0, len(words), step):
            window = words[start:start + max_words]
            heading = f"{title} > {section}" if section else title
            chunks.append(Chunk(f"{source}#{len(chunks)}", source, heading, " ".join(window)))
            if start + max_words >= len(words):
                break

    for line in markdown.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            if len(m.group(1)) == 1:
                title, section = m.group(2).strip(), ""
            else:
                section = m.group(2).strip()
        elif line.strip():
            buf.append(line.strip())
    flush()
    return chunks


def load_folder(folder: Path, max_words: int = 80, overlap: int = 15) -> List[Chunk]:
    chunks: List[Chunk] = []
    for path in sorted(Path(folder).glob("*.md")):
        chunks.extend(split_markdown(path.name, path.read_text(), max_words, overlap))
    return chunks
