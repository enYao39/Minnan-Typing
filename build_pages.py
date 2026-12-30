"""Compile the local practice articles and assemble the offline GitHub Pages site."""

import json
import re
from zipfile import ZIP_DEFLATED, ZipFile

from design import HAN, ROOT, code, syllabify
from sanpin import decode, make_layout

START = '<script type="application/json" id="articles">'


def compile_books():
    layout = make_layout("mixed", json.loads((ROOT / "mixed-columns.json").read_text()))
    books = json.loads((ROOT / "articles.json").read_text())
    for book in books:
        compiled = []
        for text, roman, gloss in book["lines"]:
            readings = syllabify(roman)
            keys = [code(s, layout) for s in readings]
            if len("".join(HAN.findall(text))) != len(keys) or not keys:
                raise ValueError(text)
            if decode("".join(keys), "mixed", layout) != readings:
                raise ValueError(roman)
            words = []
            at = 0
            chars = "".join(HAN.findall(text))
            for part in roman.split():
                length = len(part.split("-"))
                words.append([chars[at : at + length], part])
                at += length
            compiled.append(
                {
                    "text": text,
                    "roman": roman,
                    "gloss": gloss,
                    "readings": list(readings),
                    "keys": keys,
                    "words": words,
                }
            )
        book["lines"] = compiled
    return books


def main():
    books = compile_books()
    path = ROOT / "docs/index.html"
    page = path.read_text()
    lexicon = json.loads(page.split('id="lexicon">')[1].split("</script>")[0])
    for book in books:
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
    path.write_text(page)
    for src, dest in (("LICENSE", "LICENSE.txt"), ("NOTICE.md", "NOTICE.md")):
        (ROOT / "docs" / dest).write_bytes((ROOT / src).read_bytes())
    with ZipFile(ROOT / "tsuanlo-pages.zip", "w", compression=ZIP_DEFLATED) as bundle:
        bundle.writestr("index.html", page)
        bundle.writestr(".nojekyll", "")
        for name in ("LICENSE.txt", "NOTICE.md"):
            bundle.write(ROOT / "docs" / name, name)
    print(
        [
            (b["title"], len(b["lines"]), sum(len(l["keys"]) for l in b["lines"]))
            for b in books
        ]
    )


if __name__ == "__main__":
    main()
