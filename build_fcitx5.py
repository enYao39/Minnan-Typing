"""Export the offline E3 dictionary for the native Fcitx 5 engine."""

import json
import re
from collections import Counter, defaultdict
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
    """Read words, optional per-syllable spellings and left contexts."""
    entries = {}
    for line in (ROOT / "fcitx5/daily.txt").read_text().splitlines():
        fields = line.partition("#")[0].split()
        if not fields:
            continue
        word, slash, sound = fields[0].removeprefix("!").partition("/")
        if (
            not HAN.fullmatch(word)
            or (word, sound) in entries
            or (slash and not re.fullmatch("[a-z]+(-[a-z]+)*", sound))
            or (sound and len(word) != len(sound.split("-")))
        ):
            raise ValueError(line)
        entries[word, sound] = (fields[0].startswith("!"), fields[1:])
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
    support = Counter()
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
            # Count distinct dictionary contexts, not occurrences in speech.
            if len(word) > 1:
                support.update(set(zip(word, sounds)))
            if word in weights:
                preceding.setdefault((keys, word), set())
    # Check explicit readings independently of the order of daily.txt. A new
    # combination must have evidence for each syllable in the base dictionary.
    marked = {}
    for word, sound in daily:
        if not sound:
            continue
        keys = ""
        for ch, syllable in zip(word, sound.split("-")):
            k = code(syllable, layout)
            if k not in choices_by_word.get(ch, ()) and not support[ch, syllable]:
                raise ValueError(f"基础词表缺少 {ch} {syllable}")
            keys += k
        marked[word, sound] = keys
    for (word, _), keys in marked.items():
        choices_by_word[word].add(keys)

    preferred = {}
    for (word, sound), (dominant, before) in daily.items():
        if any(w not in choices_by_word for w in [word, *before]):
            raise ValueError(f"日常搭配缺词 {word} {before}")
        spellings = [marked[word, sound]] if sound else choices_by_word[word]
        for keys in spellings:
            preceding[keys, word].update(before)
            weight = 14
            if dominant:
                weight = 16
            elif not sound and len(word) == 1:
                # A word like 衫 has distinct colloquial and literary readings.
                count = support[word, syllables[keys]]
                weight = min(12, 4 + count.bit_length())
            preferred[keys, word] = max(preferred.get((keys, word), 0), weight)

    # Ranking weights, not corpus frequencies.
    priority = []
    for (keys, word), before in sorted(preceding.items()):
        weight = max(weights.get(word, 7), preferred.get((keys, word), 0))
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
