# rag-from-scratch — retrieval-augmented generation you can read in one sitting

[![ci](https://github.com/shravan2705/rag-from-scratch/actions/workflows/ci.yml/badge.svg)](https://github.com/shravan2705/rag-from-scratch/actions/workflows/ci.yml)

A question-answering bot over your team's **on-call runbooks**, built with **no vector
database and no framework**, so every RAG step is a short file you can read and change.
It runs **offline** out of the box. Add `--live` to have Claude write the answers.

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="docs/flow-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="docs/flow-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/flow-dark.svg">
  <img src="docs/flow-light.svg" width="100%" alt="Runbooks are split into chunks, embedded and stored. A question retrieves the top matching chunks, and the answer cites them. Questions the runbooks don't cover are refused.">
</picture>

## Run it (Python 3.9+, nothing to install)

```bash
git clone https://github.com/shravan2705/rag-from-scratch
cd rag-from-scratch
python3 build_index.py
python3 ask.py "How do I undo a deployment in Kubernetes?"
python3 evaluate.py
python3 -m unittest discover -s tests    # 10 tests
```

Real output:

```text
Indexed 6 documents into 19 chunks (80 words, 15 overlap), vocabulary 313 terms.

Q: How do I undo a deployment in Kubernetes?

Retrieved:
  [1] 0.335  Runbook: Roll back a bad deployment > Kubernetes rollback
  [2] 0.169  Runbook: Roll back a bad deployment > Database migrations
  [3] 0.105  Runbook: Roll back a bad deployment > After the rollback

A: Run `kubectl rollout history deployment/<name>` to see revisions, then `kubectl rollout undo deployment/<name>`
to go back one revision, or add `--to-revision=<n>` for a specific one. [1] Watch progress with
`kubectl rollout status deployment/<name>`. [1] A rollback does not undo database migrations. [2]
```

When the docs don't cover a question, it says so instead of making something up:

```text
Q: What is the office wifi password?
A: I couldn't find this in the runbooks.
```

With Claude writing the answer:

```bash
pip install -r requirements.txt
ant auth login            # or: export ANTHROPIC_API_KEY=...  (ant CLI: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart)
python3 ask.py --live "Should I just increase the pool size when connections run out?"
```

## The five steps

| Step | File | What it does | What to try |
|---|---|---|---|
| 1. Chunk | `rag/chunker.py` | Splits on markdown headings, then into overlapping word windows | Change `--chunk-words` and rerun the eval |
| 2. Embed | `rag/embed.py` | TF-IDF vectors, written by hand: rare words weigh more | Swap in a neural embedding model |
| 3. Store | `rag/store.py` | Keeps vectors in memory, saves them to `index.json` | Replace with pgvector, Qdrant or Chroma |
| 4. Retrieve | `rag/store.py` | Cosine similarity, top-k | Add keyword + vector (hybrid) search |
| 5. Answer | `rag/answer.py` | Answers only from retrieved chunks, cites `[n]`, refuses below a score threshold | Tune `MIN_SCORE` |

## Measure it, don't guess: `evaluate.py`

<picture>
  <source media="(prefers-color-scheme: dark) and (max-width: 600px)" srcset="docs/results-dark-narrow.svg">
  <source media="(max-width: 600px)" srcset="docs/results-light-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/results-dark.svg">
  <img src="docs/results-light.svg" width="100%" alt="The right section is ranked first for 62 percent of questions and is in the top three for 94 percent.">
</picture>

18 questions, each labelled with the document **and section** that answers it (for example
"Fix", not "Symptoms"), plus 2 out-of-scope questions the bot should refuse. Real results:

```text
chunk size   chunks   hit@1   hit@3    MRR  refused
30 words         37     62%     94%   0.76      2/2
80 words         19     62%     94%   0.79      2/2
200 words        19     62%     94%   0.79      2/2
    miss: 'How do I check when a TLS certificate expires?' -> right section at rank 2,
          top was Runbook: TLS certificate expired or expiring > Symptoms
```

What this teaches:

- **Top-1 is right only 62% of the time, but top-3 is right 94% of the time.** That's why the
  answer step gets the top 3 chunks, not just the best one.
- **The misses follow a pattern.** Questions like "how do I check…" match the *Symptoms* section,
  because that's where the question's words appear. Keyword-style vectors match words, not
  intent. Neural embeddings or a re-ranker are the usual fix. Change `embed.py`, rerun
  `evaluate.py`, and you'll know if it helped.
- **Chunk size barely matters here** because sections are short and splitting on headings does
  most of the work. With long documents it matters a lot.

## Files

```
docs/                 6 sample runbooks (replace with your own .md files)
rag/                  chunker, embedder, store, answer
build_index.py        build index.json
ask.py                ask a question (--live for Claude)
evaluate.py           hit@1 / hit@3 / MRR / refusals across chunk sizes
eval_questions.json   the labelled questions
tests/                10 tests, including the live request shape (no network)
```

## Going to production

- Use a real embedding model and a vector database once you're past a few thousand chunks.
- Keep the eval set and run it in CI, so a change that hurts retrieval fails the build.
- Store document permissions with each chunk and filter at retrieval time, so people only get
  answers from documents they're allowed to see.

Related: [build-ai-agents](https://github.com/shravan2705/build-ai-agents) ·
[memory-agent](https://github.com/shravan2705/memory-agent) ·
[mcp-server-starter](https://github.com/shravan2705/mcp-server-starter)

MIT licensed.
