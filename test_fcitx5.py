import unittest

from audit_corpus import aligned, covered, daily_pairs
from build_fcitx5 import export
from design import ROOT


class Fcitx5Test(unittest.TestCase):
    def test_desktop_matches_web(self):
        artifacts = export()
        for name in ("NOTICE.md", "LICENSE"):
            for directory in ("docs", "fcitx5"):
                dest = (
                    "LICENSE.txt" if directory == "docs" and name == "LICENSE" else name
                )
                self.assertEqual(
                    (ROOT / name).read_bytes(), (ROOT / directory / dest).read_bytes()
                )
        for filename, data in artifacts.items():
            self.assertEqual(data, (ROOT / "fcitx5/data" / filename).read_text())
        for row in artifacts["words.tsv"].splitlines():
            keys, text = row.split("\t")
            self.assertTrue(keys.isascii() and keys.isalpha())
            self.assertFalse(any(c.isdigit() for c in text))
        priorities = {}
        for row in artifacts["priority.tsv"].splitlines():
            keys, word, weight, *before = row.split("\t")
            self.assertNotIn((keys, word), priorities)
            self.assertTrue(0 < int(weight) <= 16)
            priorities[keys, word] = before
        self.assertIn("汝", priorities["bey", "欲"])
        self.assertIn("來去", priorities["zdyplu", "食飯"])
        self.assertNotIn(("kixoalivlkouoiubo", "今仔日汝有閒無"), priorities)

        self.assertIn("幾點", priorities["tlucu", "轉厝"])
        self.assertIn("幾點", priorities["twcu", "轉厝"])
        self.assertIn("斤", priorities["hk", "魚"])

    def test_daily_phrases_are_composable(self):
        words = set()
        for name in ("words.tsv", "priority.tsv"):
            for row in (ROOT / "fcitx5/data" / name).read_text().splitlines():
                keys, word, *_ = row.split("\t")
                words.add((keys, word))
        pairs = list(daily_pairs())
        self.assertTrue(pairs)
        longest = max(len(word) for _, word in words)
        for keys, text in pairs:
            self.assertTrue(covered(keys, text, words, longest), text)

    def test_corpus_alignment(self):
        pair = aligned("泉州！", "Tsuân-tsiu! | tsuan-tsiu")
        self.assertEqual(pair, (["zcx", "zh"], "泉州"))
        self.assertIsNone(aligned("泉州", "tsuan"))
        self.assertIsNone(aligned("泉A", "tsuan"))
        keys, text = pair
        self.assertTrue(covered(keys, text, {("zcxzh", "泉州")}, 2))
        self.assertTrue(covered(keys, text, {("zcx", "泉"), ("zh", "州")}, 1))
        self.assertFalse(covered(keys, text, {("zcx", "泉"), ("zh", "洲")}, 1))
