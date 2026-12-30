"""Compile the local practice articles and assemble the offline GitHub Pages site."""

import json
import re
import unicodedata
from zipfile import ZIP_DEFLATED, ZipFile

from design import HAN, ROOT, code, syllabify
from sanpin import decode, make_layout

START = '<script type="application/json" id="articles">'
FORMS = '<script type="application/json" id="simplified">'


def simplified_forms():
    pairs = {}
    for row in (ROOT / "fcitx5/data/simplified.tsv").read_text().splitlines():
        source, target = row.split("\t")
        if len(source) != 1 or len(target) != 1 or source == target or source in pairs:
            raise ValueError(f"Invalid character pair: {row}")
        pairs[source] = target
    return pairs


def untoned(roman):
    raw = unicodedata.normalize("NFD", roman.lower())
    plain = "".join(c for c in raw if not unicodedata.combining(c))
    return re.sub("-+", "-", " ".join(plain.split()))


def compile_line(text, roman, layout, gloss="", groups=None):
    plain = untoned(roman)
    readings = syllabify(plain)
    keys = [code(s, layout) for s in readings]
    chars = "".join(HAN.findall(text))
    units = groups or list(chars)
    if "".join(units) != chars or len(units) != len(keys) or not keys:
        raise ValueError(text)
    if decode("".join(keys), "mixed", layout) != readings:
        raise ValueError(roman)
    words = []
    at = 0
    for part in plain.split():
        length = len(part.split("-"))
        words.append(["".join(units[at : at + length]), part])
        at += length
    line = {
        "text": text,
        "roman": plain,
        "gloss": gloss,
        "readings": list(readings),
        "keys": keys,
        "words": words,
    }
    if groups:
        line["groups"] = groups
    if roman != plain:
        line["original"] = roman
    return line


def compile_books():
    layout = make_layout("mixed", json.loads((ROOT / "mixed-columns.json").read_text()))
    books = json.loads((ROOT / "articles.json").read_text())
    for rhyme in json.loads((ROOT / "rhymes.json").read_text()):
        books.append({**rhyme, "rhyme": True})
    for book in books:
        book["lines"] = [
            compile_line(text, roman, layout, gloss)
            for text, roman, gloss in book["lines"]
        ]
    for song in json.loads((ROOT / "songs.json").read_text()):
        lines = []
        for text, roman, *times in song["lines"]:
            groups = song.get("contractions", {}).get(text)
            line = compile_line(text, roman, layout, groups=groups)
            if times:
                for stamp in times[0].split():
                    if not re.fullmatch(r"\d{2}:[0-5]\d\.\d{2}", stamp):
                        raise ValueError(stamp)
                    lines.append(dict(line, stamp=stamp))
            else:
                lines.append(line)
        lines.sort(key=lambda line: line.get("stamp", ""))
        books.append(
            {
                "title": song["title"],
                "artist": song["artist"],
                "song": True,
                "credit": song["artist"] + " · " + song["note"],
                "lines": lines,
            }
        )
    return books


def main():
    books = compile_books()
    path = ROOT / "docs/index.html"
    page = path.read_text()
    lexicon = json.loads(page.split('id="lexicon">')[1].split("</script>")[0])
    for book in books:
        # Lyrics and oral rhymes can use phonetic loan characters. Their guided candidates
        # belong only to this text and never enter the general dictionary.
        if book.get("song") or book.get("rhyme"):
            continue
        for line in book["lines"]:
            for ch, s in zip("".join(HAN.findall(line["text"])), line["readings"]):
                if not any(
                    re.sub(r"\d+$", "", word) == ch for word in lexicon.get(s, [])
                ):
                    raise ValueError(f"字库缺少 {ch} {s}")
    prefix, remaining = page.split(START)
    data = json.dumps(books, ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    page = prefix + START + data + "</script>" + remaining.split("</script>", 1)[1]
    prefix, remaining = page.split(FORMS)
    data = json.dumps(simplified_forms(), ensure_ascii=False, separators=(",", ":"))
    page = prefix + FORMS + data + "</script>" + remaining.split("</script>", 1)[1]
    path.write_text(page)
    licenses = {
        "LICENSE": "LICENSE.txt",
        "NOTICE.md": "NOTICE.md",
        "fcitx5/data/OpenCC-LICENSE.txt": "OpenCC-LICENSE.txt",
    }
    for src, dest in licenses.items():
        (ROOT / "docs" / dest).write_bytes((ROOT / src).read_bytes())
    with ZipFile(
        ROOT / "minnan-typing-pages.zip", "w", compression=ZIP_DEFLATED
    ) as bundle:
        bundle.writestr("index.html", page)
        bundle.writestr(".nojekyll", "")
        for name in licenses.values():
            bundle.write(ROOT / "docs" / name, name)
    print(
        [
            (b["title"], len(b["lines"]), sum(len(l["keys"]) for l in b["lines"]))
            for b in books
        ]
    )


if __name__ == "__main__":
    main()
