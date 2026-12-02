import unittest

from evaluate import score


class EvaluationTests(unittest.TestCase):
    sample = {"reference": "ɛ ɔ", "characters": "ɛɔ"}
    block = '<block label="text" box="0 0 500 500">ɛ ɔ</block>'

    def test_exact(self):
        result = score(self.sample, self.block, "stop")
        self.assertEqual(result["cer"], 0)
        self.assertEqual(result["glyph_recall"], 1)

    def test_truncated_has_no_cer(self):
        self.assertNotIn("cer", score(self.sample, self.block, "length"))

    def test_partial_block_is_malformed(self):
        self.assertEqual(score(self.sample, self.block + "<block", "stop")["status"], "malformed")

    def test_omission_and_invention(self):
        result = score(self.sample, self.block.replace("ɛ ɔ", "ɛ x z"), "stop")
        self.assertLess(result["completeness"], 1)
        self.assertEqual(result["unmatched_word_insertions"], 1)

    def test_table_cells(self):
        block = '<block label="table" box="0 0 500 500"><table><tr><td>x</td><td>24</td></tr></table></block>'
        result = score({"reference": "x 24", "expected_tables": [[["x", "24"]]]}, block, "stop")
        self.assertTrue(result["exact_tables"])
        self.assertEqual(result["cer"], 0)

    def test_corpus_integrity(self):
        import hashlib
        import json
        from pathlib import Path

        root = Path("data")
        samples = json.loads((root / "manifest.json").read_text())
        self.assertEqual(len({sample["id"] for sample in samples}), len(samples))
        for sample in samples:
            with self.subTest(sample=sample["id"]):
                self.assertIn("provenance", sample)
                digest = hashlib.sha256((root / sample["image"]).read_bytes()).hexdigest()
                self.assertEqual(digest, sample["sha256"])

    def test_missing_table_body_is_malformed(self):
        block = '<block label="table" box="0 0 500 500">text</block>'
        self.assertEqual(score(self.sample, block, "stop")["status"], "malformed")
