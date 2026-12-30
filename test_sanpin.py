import unittest

from design import INITIAL, OLD, code, split
from sanpin import BODY, MIXED, SPECIAL, decode, make_layout, parts


class TestThreeKeys(unittest.TestCase):
    def test_structure(self):
        self.assertEqual(len(BODY), len(set(BODY.values())))
        self.assertTrue(set(SPECIAL.values()).isdisjoint(BODY.values()))
        self.assertTrue(set(MIXED.values()).isdisjoint(INITIAL.values()))
        for f in OLD:
            self.assertEqual("".join(parts(f)), f)
        self.assertEqual(parts("ng"), ("ng", ""))
        self.assertEqual(parts("ngh"), ("ng", "h"))
        self.assertEqual(parts("erngh"), ("er", "ngh"))
        self.assertEqual(parts("iannh"), ("ia", "nnh"))

    def test_chaining(self):
        # 所有韵母 × 所有声母，包括首尾相邻时容易误切的 n、ng、h。
        for mode in ("fixed", "mixed"):
            layout = make_layout(mode)
            self.assertEqual(len(set(layout.values())), len(OLD))
            for f in OLD:
                for i in INITIAL:
                    self.assertEqual(split(i + "a"), (i, "a"))
                    pair = (f, i + "a")
                    text = "".join(code(s, layout) for s in pair)
                    self.assertEqual(decode(text, mode), pair)
            for s in ("m", "ng", "hng", "ngia", "tshannh", "perng", "tsiah", "khir"):
                for t in ("m", "ng", "tsiu", "a", "ang", "thiau"):
                    self.assertEqual(
                        decode(code(s, layout) + code(t, layout), mode), (s, t)
                    )

    def test_examples(self):
        self.assertEqual(decode("zlxzv", "mixed"), ("tsuan", "tsiu"))
        self.assertEqual(decode("zlnzvj", "fixed"), ("tsuan", "tsiu"))
        self.assertEqual(decode("kakaxkae", "mixed"), ("ka", "kan", "kat"))
        for text in ["ka", "kaf", "k"]:
            self.assertRaises(ValueError, decode, text, "fixed")
        for text in ["kf", "kkq", "aax"]:
            self.assertRaises(ValueError, decode, text, "mixed")


class TestMixedAlternatives(unittest.TestCase):
    def test_profiles(self):
        import json

        from design import ROOT

        for name, word in [
            ("row", "zpy pku"),
            ("aei", "zpr pnv"),
            ("columns", "zdy plu"),
        ]:
            config = json.loads((ROOT / f"mixed-{name}.json").read_text())
            layout = make_layout("mixed", config)
            self.assertEqual(
                decode(word.replace(" ", ""), "mixed", layout), ("tsiah", "perng")
            )
            for f in OLD:
                for initial in INITIAL:
                    ss = (f, initial + "a")
                    text = "".join(code(s, layout) for s in ss)
                    self.assertEqual(decode(text, "mixed", layout), ss)
            config["tails"]["n"] = "n"
            with self.assertRaises(ValueError):
                make_layout("mixed", config)

    def test_search_slots(self):
        from mixed_search import BASES, TAILS, ascii_lowercase, path, search

        counts = {("tsuan", "tsiu"): 5, ("tsiah", "perng"): 3}
        for kind in ["row", "inner", "keep", "free", "aei"]:
            _, config = search([counts, counts], 26, 100, 0.004, kind)
            layout = make_layout("mixed", config)
            v = (
                [config["body"][x] for x in BASES]
                + [config["tails"][x] for x in TAILS]
                + list(ascii_lowercase)
            )
            for f in OLD:
                self.assertEqual("".join(v[i] for i in path(f)), code(f, layout))

    def test_columns(self):
        import json

        from design import ROOT
        from mixed_search import columns

        counts = {("tsuan", "tsiu"): 5, ("tsiah", "perng"): 3}
        _, cfg = columns([counts, counts])
        for config in (cfg, json.loads((ROOT / "mixed-columns.json").read_text())):
            b = config["body"]
            self.assertEqual(
                {
                    b[x] + b[y]
                    for x, y in (
                        ("ia", "ua"),
                        ("io", "ue"),
                        ("iau", "uai"),
                        ("iu", "ui"),
                    )
                },
                {"sx", "dc", "gb", "hn"},
            )
            self.assertEqual(
                config["tails"],
                json.loads((ROOT / "mixed-row.json").read_text())["tails"],
            )
            self.assertEqual(len(set(make_layout("mixed", config).values())), 85)

    def test_mandarin(self):
        from design import ROOT
        from flypy_bench import flypy
        from mixed_search import reference

        for s, ans in {
            "a": "aa",
            "ai": "ai",
            "er": "er",
            "ang": "ah",
            "eng": "eg",
            "shui": "uv",
            "chi": "ii",
            "zhou": "vz",
            "nv": "nv",
            "xue": "xt",
            "wo": "wo",
            "hao": "hc",
            "zhong": "vs",
            "n": "",
        }.items():
            self.assertEqual(flypy(s), ans)
        self.assertAlmostEqual(sum(reference(ROOT / "flypy-counts.json")), 1.0)

    def test_web_e3_profile(self):
        import json

        from design import ROOT

        page = (ROOT / "docs/index.html").read_text()
        embedded, _ = json.JSONDecoder().raw_decode(page.split("const layout = ", 1)[1])
        config = json.loads((ROOT / "mixed-columns.json").read_text())
        self.assertEqual(embedded["initials"], INITIAL)
        self.assertEqual(embedded["special"], SPECIAL)
        self.assertEqual(embedded["body"], config["body"])
        self.assertEqual(embedded["tails"], config["tails"])
        self.assertEqual(embedded["finals"], make_layout("mixed", config))

    def test_offline_candidates(self):
        import json

        from design import ROOT

        page = (ROOT / "docs/index.html").read_text()
        data = page.split('id="lexicon">')[1].split("</script>")[0]
        lexicon = json.loads(data)
        for term, word in [
            ("tsuan-tsiu", "泉州51"),
            ("lai-khir", "來去53"),
            ("tsiah-perng", "食飯87"),
            ("tshai-tshai", "猜猜11"),
            ("siann-mih", "啥乜54"),
        ]:
            self.assertEqual(lexicon[term][0], word)
        self.assertGreater(len(lexicon["tsuan"]), 5)

    def test_shared_character_pairs(self):
        import json

        from build_pages import FORMS, simplified_forms
        from design import ROOT

        page = (ROOT / "docs/index.html").read_text()
        pairs = json.loads(page.split(FORMS)[1].split("</script>")[0])
        self.assertEqual(pairs, simplified_forms())
        self.assertEqual(
            "來去食飯，北風佮日頭，囝仔袂曉。".translate(str.maketrans(pairs)),
            "来去食饭，北风佮日头，囝仔袂晓。",
        )
        self.assertEqual(
            (ROOT / "docs/OpenCC-LICENSE.txt").read_bytes(),
            (ROOT / "fcitx5/data/OpenCC-LICENSE.txt").read_bytes(),
        )

    def test_articles(self):
        import json

        from build_pages import START, compile_books
        from design import ROOT

        books = compile_books()
        page = (ROOT / "docs/index.html").read_text()
        self.assertEqual(books, json.loads(page.split(START)[1].split("</script>")[0]))
        for book in books:
            for line in book["lines"]:
                self.assertEqual(" ".join(r for _, r in line["words"]), line["roman"])
                self.assertEqual(
                    "".join(w for w, _ in line["words"]),
                    "".join(ch for ch in line["text"] if ch.isalpha()),
                )
