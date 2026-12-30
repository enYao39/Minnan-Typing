"""Export the offline E3 dictionary for the native Fcitx 5 engine."""

import json
import re

from design import INITIAL, ROOT, code
from sanpin import decode, make_layout


def export():
    page = (ROOT / "docs/index.html").read_text()
    lexicon = json.loads(page.split('id="lexicon">')[1].split("</script>")[0])
    layout = make_layout("mixed", json.loads((ROOT / "mixed-columns.json").read_text()))
    syllables = {
        k + v: onset + final
        for onset, k in INITIAL.items()
        for final, v in layout.items()
    }
    if len(syllables) != len(INITIAL) * len(layout):
        raise ValueError("E3 键表重码")
    syllables.update({k: v or "Ø" for v, k in INITIAL.items()})
    rows = []
    for reading, choices in lexicon.items():
        sounds = tuple(reading.split("-"))
        keys = "".join(code(s, layout) for s in sounds)
        if tuple(decode(keys, "mixed", layout)) != sounds:
            raise ValueError(reading)
        for item in choices:
            word = re.sub("[0-9]+$", "", item)
            digits = item[len(word) :]
            if len(word) != len(sounds) or (digits and len(digits) != len(sounds)):
                raise ValueError(item)
            rows.append(f"{keys}\t{word}\n")
    return {
        "syllables.tsv": "".join(f"{k}\t{v}\n" for k, v in sorted(syllables.items())),
        "words.tsv": "".join(rows),
    }


if __name__ == "__main__":
    for name in ("NOTICE.md", "LICENSE"):
        (ROOT / "fcitx5" / name).write_bytes((ROOT / name).read_bytes())
    for name, data in export().items():
        (ROOT / "fcitx5/data" / name).write_text(data)
        print(name, data.count("\n"))
