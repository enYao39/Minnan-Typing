import json
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from design import (
    INITIAL,
    OLD,
    ROOT,
    added,
    code,
    loads,
    personal,
    poj,
    split,
    syllabify,
    unpack,
    weighted_loss,
    weighted_pressure,
)


class TestLayout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.layout = unpack(json.loads((ROOT / "layout.json").read_text()))

    def test_inventory(self):
        self.assertEqual(set(self.layout), set(OLD))
        self.assertEqual(len(self.layout), 85)
        self.assertEqual(len(set(INITIAL.values())), 18)
        for f in self.layout:
            self.assertEqual(split(f), ("", f))
            self.assertEqual(len(code(f, self.layout)), 2)

    def test_boundaries(self):
        self.assertEqual(split("ngia"), ("ng", "ia"))
        self.assertEqual(split("ng"), ("", "ng"))
        self.assertEqual(split("png"), ("p", "ng"))
        self.assertEqual(split("m"), ("", "m"))
        self.assertEqual(split("tshiah"), ("tsh", "iah"))
        self.assertEqual(split("tsiah"), ("ts", "iah"))
        self.assertEqual(syllabify("Tsuan5-tsiu1"), ("tsuan", "tsiu"))
        self.assertEqual(poj("chhia̍h"), "tshiah")
        self.assertEqual(poj("hō͘"), "hoo")
        self.assertEqual(poj("goá"), "gua")
        self.assertRaises(ValueError, syllabify, "not-valid")

    def test_hot_pairs(self):
        for a, b in [
            ("kia", "kua"),
            ("kong", "kiong"),
            ("kan", "kat"),
            ("tsit", "tsin"),
            ("khir", "kher"),
            ("ka", "kah"),
        ]:
            ca, cb = code(a, self.layout), code(b, self.layout)
            self.assertEqual(ca[0], cb[0])
            self.assertNotEqual(ca, cb)

    def test_weighted_first_choice(self):
        terms = {("甲", ("kan",)): 1000, ("乙", ("kat",)): 3, ("丙", ("kan",)): 5}
        self.assertEqual(weighted_loss(terms, OLD), (3, 1008))
        self.assertEqual(weighted_loss(terms, self.layout), (0, 1008))
        self.assertAlmostEqual(weighted_pressure(terms)["an", "at"], 3 / 1008)
        same = {("甲", ("kan",)): 1000, ("甲", ("kat",)): 3}
        self.assertEqual(weighted_loss(same, OLD), (0, 1003))
        self.assertEqual(added(same, OLD), 0)

    def test_two_positions(self):
        terms = {("甲", ("kan", "ka")): 9, ("乙", ("kat", "kah")): 3}
        self.assertEqual(weighted_loss(terms, OLD), (3, 12))
        self.assertEqual(added(terms, OLD), 2)
        self.assertEqual(weighted_loss(terms, self.layout), (0, 12))

    def test_personal(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "example.tsv"
            path.write_text("來去\tlai5-khir3\t8\n來去\tlai5 khir3\t2\n")
            self.assertEqual(personal(path), {("來去", ("lai", "khir")): 10})
            path.write_text("甲\tka\t-1\n")
            self.assertRaises(ValueError, personal, path)

    def test_edges(self):
        # 旧排布 ka li → k a l i，三个相邻键中两次换手
        fingers, edges = loads(Counter({("ka", "li"): 2}), OLD)
        self.assertAlmostEqual(sum(fingers), 1)
        self.assertAlmostEqual(edges["alt"], 2 / 3)
        self.assertAlmostEqual(edges["same"], 0)


if __name__ == "__main__":
    unittest.main()
