"""Export the offline E3 dictionary for the native Fcitx 5 engine."""

import json
import re
from collections import defaultdict
from itertools import accumulate

from build_candidates import COMMON, PREFERRED
from build_pages import compile_line
from design import HAN, INITIAL, ROOT, code
from sanpin import decode, make_layout


def ranking_data(layout):
    """Small offline vocabulary and adjacent word pairs from annotated text."""
    weights = {
        ch: 6 + 6 * i // len(COMMON) for i, ch in enumerate(reversed(COMMON), 1)
    }
    for line in PREFERRED.splitlines():
        if line:
            weights[line.split()[0]] = 16

    preceding = defaultdict(set)
    for book in json.loads((ROOT / "articles.json").read_text()):
        if book.get("song"):
            continue
        for text, roman, _ in book["lines"]:
            line = compile_line(text, roman, layout)
            boundaries = set(accumulate(map(len, HAN.findall(text))))
            at = 0
            previous = ""
            for word, _ in line["words"]:
                end = at + len(word)
                keys = "".join(line["keys"][at:end])
                contexts = preceding[keys, word]
                if previous and at not in boundaries:
                    contexts.add(previous)
                previous, at = word, end
    return weights, preceding


def daily_words():
    """Use only approved readings already attested in the offline lexicon."""
    entries = {}
    for line in (ROOT / "fcitx5/daily.txt").read_text().splitlines():
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        word, _, sound = fields[0].partition("/")
        if (word, sound) in entries or (sound and len(word) != 1):
            raise ValueError(line)
        entries[word, sound] = fields[1:]
    return entries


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
    weights, preceding = ranking_data(layout)
    daily = daily_words()
    choices_by_word = defaultdict(set)
    verified = set()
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
            choices_by_word[word].add(keys)
            # A spelling such as 欲 beh may occur only in compounds like 我欲.
            for pair in zip(word, sounds):
                if pair in daily:
                    verified.add(pair)
            if word in weights:
                preceding.setdefault((keys, word), set())
    preferred = set()
    for word, sound in daily:
        if sound:
            if (word, sound) not in verified:
                raise ValueError(f"基础词表缺少 {word} {sound}")
            choices_by_word[word].add(code(sound, layout))
    for (word, sound), before in daily.items():
        if any(w not in choices_by_word for w in [word, *before]):
            raise ValueError(f"日常搭配缺词 {word} {before}")
        spellings = [code(sound, layout)] if sound else choices_by_word[word]
        for keys in spellings:
            preceding[keys, word].update(before)
            preferred.add((keys, word))

    # Hand-set preferences, not corpus frequencies.
    priority = []
    for (keys, word), before in sorted(preceding.items()):
        weight = max(weights.get(word, 7), 14 if (keys, word) in preferred else 0)
        fields = (keys, word, str(weight), *sorted(before))
        priority.append("\t".join(fields) + "\n")
    return {
        "syllables.tsv": "".join(f"{k}\t{v}\n" for k, v in sorted(syllables.items())),
        "words.tsv": "".join(rows),
        "priority.tsv": "".join(priority),
    }


if __name__ == "__main__":
    for name in ("NOTICE.md", "LICENSE"):
        (ROOT / "fcitx5" / name).write_bytes((ROOT / name).read_bytes())
    for name, data in export().items():
        (ROOT / "fcitx5/data" / name).write_text(data)
        print(name, data.count("\n"))
