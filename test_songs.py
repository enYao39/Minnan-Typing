import unittest

from build_pages import compile_books, untoned


class SongTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.songs = {b["title"]: b["lines"] for b in compile_books() if b.get("song")}

    def test_versions(self):
        first = self.songs["無眠"]
        self.assertEqual(len(first), 47)
        self.assertEqual(first[0], first[16])
        self.assertEqual(
            first[0]["keys"], ["kix", "oa", "liv", "gxy", "nh", "na", "hd", "ni", "kw"]
        )
        second = self.songs["牽成阮的愛"]
        self.assertEqual(len(second), 45)
        self.assertEqual(second[-6:-3], second[-3:])
        self.assertEqual(second[19]["groups"], ["今仔", "日", "悲", "傷"])
        self.assertEqual(second[19]["readings"], ["kiann", "jit", "pi", "siong"])
        self.assertEqual(untoned("tshínn--lâi m̄ nn̄g"), "tshinn-lai m nng")

    def test_lrc_order(self):
        last = self.songs["繁華攏是夢"]
        times = [line["stamp"] for line in last]
        self.assertEqual(len(times), 39)
        self.assertEqual(times, sorted(set(times)))
        self.assertEqual(times[0], "00:26.66")
        self.assertEqual(times[-1], "04:40.14")
        self.assertEqual(last[18]["text"], last[0]["text"])

    def test_alignment(self):
        for lines in self.songs.values():
            for line in lines:
                self.assertEqual(len(line["keys"]), len(line["readings"]))
                self.assertEqual(
                    sum(len(r.split("-")) for _, r in line["words"]),
                    len(line["keys"]),
                )
