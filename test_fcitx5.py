import unittest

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
