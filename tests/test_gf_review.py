"""Deterministic adapter tests. Test doubles do not establish GF capability."""
import os
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from src.gf_review import LANGUAGES, TEXTS, TREES, analyze, review


class ParseError(Exception):
    pass


class Concrete:
    def __init__(self, lang):
        self.lang = lang
        self.trees = {self.linearize(t): [t] for t in TREES.values()}
        self.trees[TEXTS["attachment"][lang]] = ["A", "B"]

    def linearize(self, tree):
        return self.lang + " " + tree

    def parse(self, text):
        if text not in self.trees:
            raise ParseError("unknown input")
        return ((1, t) for t in self.trees[text])


class BilingualTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.paths = {lang: Path(temp.name) / lang for lang in LANGUAGES}
        for lang, path in self.paths.items():
            path.write_bytes(lang.encode())
        self.concretes = {name: Concrete(lang) for lang, name in LANGUAGES.items()}
        self.binding = SimpleNamespace(readPGF=lambda _: SimpleNamespace(languages=self.concretes),
                                       readExpr=str, ParseError=ParseError)

    def test_ambiguous_bilingual_no_admission(self):
        report = review(self.paths, binding=self.binding)
        self.assertEqual(report["runtime"], "test-double")
        self.assertTrue(report["controlled_round_trips_complete"])
        self.assertFalse(report["canonical"])
        self.assertEqual(report["pairs"]["attachment"]["shared_asts"], ["A", "B"])
        for lang, result in report["languages"].items():
            row = result["cases"]["attachment"]
            self.assertIsNone(row["selected_meaning"])
            self.assertEqual(row["text"], TEXTS["attachment"][lang])
            self.assertEqual(row["status"], "ambiguous")
            for key in ("negated_quantity", "outside"):
                self.assertEqual(result["cases"][key]["status"], "uncovered")
                self.assertEqual(result["cases"][key]["analyses"], [])

    def test_truncated_is_never_a_unique_reading(self):
        report = review(self.paths, limit=1, binding=self.binding)
        self.assertFalse(report["controlled_round_trips_complete"])
        self.assertFalse(report["pairs"]["attachment"]["complete_search"])
        self.assertEqual(report["languages"]["fr"]["cases"]["attachment"]["status"], "truncated")

    def test_wrong_polarity_detected(self):
        en = self.concretes[LANGUAGES["en"]]
        en.trees[en.linearize(TREES["negation"])] = [TREES["attribute"]]
        self.assertFalse(review(self.paths, binding=self.binding)["controlled_round_trips_complete"])

    def test_missing_language_does_not_fall_back(self):
        del self.concretes[LANGUAGES["fr"]]
        with self.assertRaisesRegex(ValueError, "unavailable"):
            review(self.paths, binding=self.binding)

    def test_unknown_text_preserved_and_engine_errors_distinct(self):
        text = "  À l’école… "
        fr = self.concretes[LANGUAGES["fr"]]
        row = analyze(fr, text, 5, ParseError)
        self.assertEqual(row["text"], text)
        self.assertEqual(row["span"], [0, len(text)])
        fr.parse = lambda _: (_ for _ in ()).throw(RuntimeError("engine"))
        with self.assertRaises(RuntimeError):
            analyze(fr, text, 5, ParseError)

    def test_local_artifacts_when_supplied(self):
        if not any(os.environ.get("SENTIENT_PGF_" + lang.upper()) for lang in LANGUAGES):
            self.skipTest("No local PGFs configured")
        paths = {lang: Path(os.environ["SENTIENT_PGF_" + lang.upper()]) for lang in LANGUAGES}
        result = review(paths)
        self.assertTrue(result["controlled_round_trips_complete"], result)
        self.assertTrue(all(r["cases"]["outside"]["status"] == "uncovered"
                            for r in result["languages"].values()))
