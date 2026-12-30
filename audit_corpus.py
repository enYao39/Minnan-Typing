"""用自编试打句和 MozTW 的汉字台罗对照材料检查 E3 桌面词表。"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen

from build_pages import untoned
from design import HAN, ROOT, code, syllabify
from sanpin import make_layout

DATA = ROOT / ".data/corpora"
DICT = ROOT / "fcitx5/data"
URL = (
    "https://raw.githubusercontent.com/moztw/cc0-sentences/"
    "b473f2a3ee52920dce26d86cc02117479e257c18/nan-TW/"
)
SOURCES = {
    "common-voice.txt": "c8e3b679e6efd485a81c2fa86bed7061bb6580e65ec60b5856c5897cbc934dd0",
    "Lan-Lai-Oh-Taigi.txt": "6b990dc4f3d0c007028e7f87d0f2c201f38282678365ccaf48301ba3e8924c59",
    "Lan-Lai-Oh-Taigi_豆腐字.txt": "0f0a0a997967518e982212144cbf9d3e163e434ed509b144a1b4f25569a8517d",
}
PUNCT = re.compile(r"[，。、！？：；「」『』…,.!?:;“”‘’]+")
LAYOUT = make_layout("mixed", json.loads((ROOT / "mixed-columns.json").read_text()))


def source_lines(name, fetch):
    path = DATA / name
    if path.exists():
        raw = path.read_bytes()
    elif fetch:
        with urlopen(URL + quote(name), timeout=45) as response:
            raw = response.read()
    else:
        raise SystemExit(f"缺少 {path}，可用 --fetch 取回测试文件")
    if hashlib.sha256(raw).hexdigest() != SOURCES[name]:
        raise SystemExit(f"{path} 与测试版本不符")
    if not path.exists():
        DATA.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    return raw.decode("utf-8-sig").splitlines()


def aligned(text, roman):
    target = "".join(PUNCT.sub("", text).split())
    if not HAN.fullmatch(target):
        return None
    try:
        sounds = syllabify(untoned(PUNCT.sub(" ", roman.partition("|")[0])))
    except ValueError:
        return None
    if len(sounds) != len(target):
        return None
    return [code(s, LAYOUT) for s in sounds], target


def covered(keys, target, entries, longest):
    reachable = {0}
    for start in range(len(keys)):
        if start in reachable:
            for end in range(start + 1, min(len(keys), start + longest) + 1):
                if ("".join(keys[start:end]), target[start:end]) in entries:
                    reachable.add(end)
    return len(keys) in reachable


def daily_pairs():
    """Author-written regression cases stay separate from vocabulary export."""
    for line in (ROOT / "notes/daily-check.tsv").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        pair = aligned(*line.split("\t"))
        if not pair:
            raise ValueError(f"试打稿无法对齐 {line}")
        yield pair


def moztw_pairs(label, fetch):
    for name in SOURCES:
        if name.startswith(label):
            for line in source_lines(name, fetch):
                m = re.fullmatch(r"([^（）]+)（([^（）]+)）", line.strip())
                if m and (pair := aligned(*m.groups())):
                    yield pair


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true", help="下载缺少的三个测试文件")
    parser.add_argument("--decoder", type=Path, help="tsuanlo-evaluate 的路径")
    parser.add_argument("--daily-only", action="store_true", help="仅测试仓库自带的试打稿")
    args = parser.parse_args()

    def entries(name):
        return {
            tuple(row.split("\t")[:2])
            for row in (DICT / name).read_text().splitlines()
        }

    base = entries("words.tsv")
    words = base | entries("priority.tsv")
    longest = max(len(word) for _, word in words)
    datasets = {"自编试打稿": daily_pairs()}
    if not args.daily_only:
        for label in ("common-voice", "Lan-Lai-Oh-Taigi"):
            datasets[label] = moztw_pairs(label, args.fetch)
    for label, samples in datasets.items():
        pairs = list(samples)
        without = sum(covered(k, w, base, longest) for k, w in pairs)
        count = sum(covered(k, w, words, longest) for k, w in pairs)
        print(label, "可编码", len(pairs), "基础词表可拼出", without, "加入排序表后", count)
        if args.decoder:
            result = subprocess.run(
                [args.decoder.resolve(), DICT],
                input="".join(f"{''.join(k)} {w}\n" for k, w in pairs),
                text=True,
                stdout=subprocess.PIPE,
                check=True,
            )
            ranks = [tuple(map(int, row.split())) for row in result.stdout.splitlines()]
            if len(ranks) != len(pairs):
                raise ValueError("测试结果条数不符")
            print(
                "  首选", sum(a == 1 for a, _ in ranks),
                "首页", sum(a > 0 for a, _ in ranks),
                "少打末键仍在首页", sum(b > 0 for _, b in ranks),
            )


if __name__ == "__main__":
    main()
