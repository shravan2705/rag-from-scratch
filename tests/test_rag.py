import json
import tempfile
import unittest
from pathlib import Path

from rag.answer import NOT_FOUND, answer_live, answer_offline
from rag.chunker import split_markdown
from rag.embed import TfidfEmbedder, cosine, tokenize
from rag.store import VectorStore

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"


class ChunkerTest(unittest.TestCase):
    def test_splits_on_headings_and_keeps_heading_path(self):
        md = "# Title\n\n## A\none two three\n\n## B\nfour five"
        chunks = split_markdown("x.md", md)
        self.assertEqual([c.heading for c in chunks], ["Title > A", "Title > B"])
        self.assertEqual(chunks[1].id, "x.md#1")

    def test_long_sections_overlap(self):
        md = "# T\n" + " ".join(f"w{i}" for i in range(100))
        chunks = split_markdown("x.md", md, max_words=40, overlap=10)
        self.assertEqual(len(chunks), 3)
        self.assertEqual(chunks[0].text.split()[-10:], chunks[1].text.split()[:10])
        self.assertTrue(chunks[-1].text.endswith("w99"))


class EmbedTest(unittest.TestCase):
    def test_tokenize_drops_stopwords_and_stems(self):
        self.assertEqual(tokenize("The pods are restarting"), ["pod", "restart"])

    def test_similar_text_scores_higher(self):
        e = TfidfEmbedder().fit(["disk full on node", "certificate expired", "pool exhausted"])
        q = e.embed("node disk is full")
        self.assertGreater(cosine(q, e.embed("disk full on node")), cosine(q, e.embed("certificate expired")))


class PipelineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = VectorStore.build(DOCS)

    def test_retrieves_right_document(self):
        top = self.store.search("exit code 137 OOMKilled", 1)[0][1]
        self.assertEqual(top.source, "kubernetes-crashloop.md")

    def test_save_and_load_give_same_results(self):
        with tempfile.TemporaryDirectory() as d:
            self.store.save(Path(d) / "i.json")
            loaded = VectorStore.load(Path(d) / "i.json")
        q = "how do I roll back a deployment"
        self.assertEqual([c.id for _, c in self.store.search(q)], [c.id for _, c in loaded.search(q)])

    def test_answer_cites_sources(self):
        hits = self.store.search("Does rolling back revert the database migration?")
        a = answer_offline("Does rolling back revert the database migration?", hits)
        self.assertIn("does not undo database migrations", a)
        self.assertIn("[1]", a)

    def test_refuses_out_of_scope(self):
        q = "What is the office wifi password?"
        self.assertEqual(answer_offline(q, self.store.search(q)), NOT_FOUND)
        self.assertEqual(answer_live(q, self.store.search(q), client=object()), NOT_FOUND)  # no API call made

    def test_eval_questions_reach_top3(self):
        qs = [x for x in json.loads((ROOT / "eval_questions.json").read_text()) if x["source"]]
        in_top3 = sum(any(c.source == x["source"] for _, c in self.store.search(x["q"], 3)) for x in qs)
        self.assertGreaterEqual(in_top3 / len(qs), 0.9)


class LiveRequestShapeTest(unittest.TestCase):
    def test_live_request(self):
        try:
            import anthropic
        except ImportError:
            self.skipTest("anthropic not installed")
        try:
            import httpx2 as httpx     # anthropic 1.0 and later
        except ImportError:
            import httpx               # anthropic 0.x, the last to support Python 3.9
        sent = []

        def handler(req):
            sent.append(json.loads(req.content))
            return httpx.Response(200, json={
                "id": "m", "type": "message", "role": "assistant", "model": "claude-opus-5-5",
                "stop_reason": "end_turn", "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1},
                "content": [{"type": "text", "text": "Run kubectl rollout undo [1]."}]})

        client = anthropic.Anthropic(api_key="t", http_client=httpx.Client(transport=httpx.MockTransport(handler)))
        store = VectorStore.build(DOCS)
        q = "how do I undo a deployment"
        self.assertEqual(answer_live(q, store.search(q), client=client), "Run kubectl rollout undo [1].")
        self.assertEqual(sent[0]["model"], "claude-opus-5-5")
        self.assertIn("[1] (Runbook: Roll back", sent[0]["messages"][0]["content"])


if __name__ == "__main__":
    unittest.main()
