"""小鹤双拼八指基准。只有重算普通话语料时需要 pypinyin==0.55.0。"""

import argparse
import gzip
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from design import FINGER, ROOT

DATA = {
    "lccc.gz": (
        "https://huggingface.co/datasets/silver/lccc/resolve/main/lccc_base_test.jsonl.gz",
        "cf8757587bdb8f360cc94fc38baadf9e185bad65a26155527a8430c048676016",
    ),
    "cross.zip": (
        "https://raw.githubusercontent.com/thu-coai/CrossWOZ/master/data/crosswoz/test.json.zip",
        "e57703894995211bba8638f130dc7df81e8992b71f3c05c10022ad23d6ca5310",
    ),
}
FINAL = {
    f: k
    for k, group in zip(
        "qwertyuiopasdfghjklzxcvbnm",
        [
            "iu",
            "ei",
            "e",
            "uan",
            "ue ve",
            "un",
            "u",
            "i",
            "o uo",
            "ie",
            "a",
            "ong iong",
            "ai",
            "en",
            "eng",
            "ang",
            "an",
            "ing uai",
            "iang uang",
            "ou",
            "ia ua",
            "ao",
            "v ui",
            "in",
            "iao",
            "ian",
        ],
        strict=True,
    )
    for f in group.split()
}


def flypy(s):
    if s in ("a", "o", "e"):
        return s + s
    if s in ("ai", "ao", "an", "ou", "ei", "en", "er"):
        return s
    if s in ("ang", "eng"):
        return s[0] + FINAL[s]
    if s.startswith(("zh", "ch", "sh")):
        initial, final = {"zh": "v", "ch": "i", "sh": "u"}[s[:2]], s[2:]
    elif s and s[0] in "bpmfdtnlgkhjqxrzcsyw":
        initial, final = s[0], s[1:]
    else:
        return ""
    return initial + FINAL[final] if final in FINAL else ""


def dialogues(path):
    if path.name == "lccc.gz":
        with gzip.open(path, "rt", encoding="utf-8") as file:
            for row in file:
                yield [line.replace(" ", "") for line in json.loads(row)]
    else:
        with ZipFile(path) as z:
            for item in json.loads(z.read("test.json")).values():
                yield [msg["content"] for msg in item["messages"]]


def measure(rows):
    from pypinyin import lazy_pinyin

    fingers = [0] * 8
    skipped = Counter()
    dialogs = lines = 0
    for dialog in rows:
        dialogs += 1
        for line in dialog:
            lines += 1
            for span in re.findall(r"[\u4e00-\u9fff]+", line):
                for s in lazy_pinyin(span, errors=lambda text: list(text)):
                    keys = flypy(s)
                    if not keys:
                        skipped[s] += 1
                    for k in keys:
                        fingers[FINGER[k]] += 1
    return {
        "dialogues": dialogs,
        "messages": lines,
        "syllables": sum(fingers) // 2,
        "skipped": skipped.total(),
        "fingers": fingers,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=ROOT / ".data")
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--save", type=Path)
    p.add_argument("--text", type=Path, help="本地 UTF-8 普通话文本，按行分析")
    args = p.parse_args()
    reports = {}
    if args.text:
        with args.text.open(encoding="utf-8") as fh:
            reports["local"] = measure([line] for line in fh)
    else:
        for name, (url, digest) in DATA.items():
            path = args.data / name
            if not path.exists() and args.fetch:
                path.parent.mkdir(parents=True, exist_ok=True)
                with urlopen(url, timeout=60) as response:
                    raw = response.read()
                if sha256(raw).hexdigest() != digest:
                    raise ValueError("下载校验失败 " + name)
                path.write_bytes(raw)
            if sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError("数据已变化 " + name)
            reports[name] = measure(dialogues(path))
    for label, result in reports.items():
        f = result["fingers"]
        print(
            label,
            result,
            "左手",
            f"{sum(f[:4]) / sum(f):.2%}",
            *[f"{x / sum(f):.2%}" for x in f],
        )
    if args.save:
        with args.save.open("x") as file:
            json.dump(reports, file, indent=2)
            file.write("\n")


if __name__ == "__main__":
    main()
