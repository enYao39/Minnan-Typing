"""泉腔台罗双拼排键实验。仅使用 Python 标准库。"""

import argparse
import csv
import hashlib
import json
import math
import random
import re
import string
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, pairwise
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
KEYS = string.ascii_lowercase
BASE = json.loads((ROOT / "baseline.json").read_text())
INITIAL = BASE["initials"]
ORDER = sorted(INITIAL, key=len, reverse=True)
FINGERS = ("qaz", "wsx", "edc", "rfvtgb", "yhnujm", "ik,", "ol.", "p;/")
FINGER = {key: i for i, keys in enumerate(FINGERS) for key in keys}
ROW = {
    key: i
    for i, row in enumerate(("qwertyuiop", "asdfghjkl", "zxcvbnm"))
    for key in row
}
HAN = re.compile(r"[\u3400-\u9fff\U00020000-\U000323af]+")
CT = "ChhoeTaigi/ChhoeTaigiDatabase/master/ChhoeTaigiDatabase/ChhoeTaigi_"
FILES = {
    "qz": (
        "TongUanLab/zuanlui/master/results/merged.csv",
        "588e80640abc21ae9454a0a720e94a57ae4782832eaaeec950e3c789fcff1082",
    ),
    "taihoa": (
        CT + "TaihoaSoanntengTuichiautian.csv",
        "e557d5f3b3b7fb902b3c8e72f2c3ff2da4140cffa5c8af8a5ac869e8d67e8bd2",
    ),
    "itaigi": (
        CT + "iTaigiHoataiTuichiautian.csv",
        "eec28ed3fec522b72a70257c6d6d454f4f710d0ad6d63a07994a6354a4f0d3b4",
    ),
    "kh-frequency": (
        "aiongg/khiin-data/master/data/frequency.csv",
        "6eb8076f75fd358ec609c76da0373dec915f63bc508421392179da99eb3ffbbd",
    ),
}


def unpack(layout):
    out = {}
    if layout["initials"] != INITIAL or set(layout["finals"]) != set(KEYS):
        raise ValueError("声母映射或第二键集合不符")
    for k, group in layout["finals"].items():
        for f in group.split():
            if f in out:
                raise ValueError("重复韵母 " + f)
            out[f] = k
    return out


OLD = unpack(BASE)


@lru_cache(None)
def split(s):
    if s in ("m", "mh", "ng", "ngh"):
        return "", s
    onset = next(i for i in ORDER if s.startswith(i))
    return onset, s[len(onset) :]


def code(s, layout):
    i, f = split(s)
    return INITIAL[i] + layout[f]


def source(data, name, fetch):
    path = data / (name + ".csv")
    url, digest = FILES[name]
    if not path.exists() and fetch:
        with urlopen(
            "https://raw.githubusercontent.com/" + url, timeout=45
        ) as response:
            raw = response.read()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise SystemExit(f"{name} 上游文件有变化，请先核对版本")
        data.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    if not path.exists():
        raise SystemExit(f"缺少 {path}，可用 --fetch 下载")
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise SystemExit(f"{path} 与实验版本不符")
    with path.open(encoding="utf-8-sig", newline="") as fh:
        yield from csv.DictReader(fh)


def quanzhou(rows):
    readings = defaultdict(set)
    examples = defaultdict(lambda: [set(), set()])
    for row in rows:
        ch = row["hanji"]
        sound = row["lomaji_ascii"].partition("[")[0]
        if not HAN.fullmatch(ch) or not re.fullmatch("[a-z]+[0-9]", sound):
            continue
        readings[ch].add(sound[:-1])
        for a, b in re.findall(r"【([^】]+)】|〖([^〗]+)〗", row["definitions"]):
            for w in re.sub("〈[^〉]+〉", "", a or b).split("|"):
                if len(w) == 2 and ch in w and w[0] != w[1] and HAN.fullmatch(w):
                    examples[w][w.index(ch)].add(sound[:-1])
    pairs = set()
    for w, (a, b) in examples.items():
        a, b = a or readings[w[0]], b or readings[w[1]]
        if len(a) == len(b) == 1:
            pairs.add((w, (next(iter(a)), next(iter(b)))))
    syllables = set().union(*readings.values())
    return sorted(pairs), syllables


def taiwan(rows):
    result = set()
    for row in rows:
        w = row["HanLoTaibunKip"]
        if len(w) != 2 or not HAN.fullmatch(w):
            continue
        for reading in row["KipInput"].lower().split("/"):
            tokens = re.split(r"[\s-]+", reading.strip(" -"))
            if len(tokens) == 2 and all(
                re.fullmatch("[a-z]+[0-9]?", t) for t in tokens
            ):
                pair = tuple(re.sub("[0-9]$", "", t) for t in tokens)
                if all(split(s)[1] in OLD for s in pair):
                    result.add((w, pair))
    return sorted(result)


def poj(s):
    # 白话字的近似无调转写，用于负担与重码估计。
    s = unicodedata.normalize("NFD", s.lower())
    s = re.sub("[\u0300-\u030d]", "", s).replace("o\u0358", "oo").replace("ⁿ", "nn")
    s = s.replace("ch", "ts").replace("oa", "ua").replace("oe", "ue")
    return re.sub("ek$", "ik", re.sub("eng$", "ing", s))


def freq(rows):
    counts = Counter()
    total = 0
    for row in rows:
        n = int(row["freq"])
        ss = tuple(poj(s) for s in row["input"].split())
        total += n * len(ss)
        if n and ss and all(split(s)[1] in OLD for s in ss):
            counts[ss] += n
    return counts, total


def added(pairs, layout):
    # 同一词的多种拼法去重。只计全拼时本来没有的汉字候选。
    full, short = defaultdict(set), defaultdict(set)
    mapping = {}
    for w, pair in pairs:
        key = tuple(code(s, layout) for s in pair)
        mapping[pair] = key
        full[pair].add(w)
        short[key].add(w)
    return sum(len(ws) for p, ws in full.items() if len(short[mapping[p]]) > len(ws))


def loads(counts, layout):
    hits, edges = Counter(), Counter()
    for phrase, n in counts.items():
        text = "".join(code(s, layout) for s in phrase)
        for ch in text:
            hits[FINGER[ch]] += n
        for a, b in pairwise(text):
            edges["same"] += n * (FINGER[a] == FINGER[b])
            edges["repeat"] += n * (a == b)
            edges["jump"] += n * (
                abs(ROW[a] - ROW[b]) == 2 and FINGER[a] // 4 == FINGER[b] // 4
            )
            edges["alt"] += n * (FINGER[a] // 4 != FINGER[b] // 4)
            edges["n"] += n
    fingers = [hits[i] / sum(hits.values()) for i in range(8)]
    return fingers, {
        k: edges[k] / edges["n"] for k in ("same", "repeat", "jump", "alt")
    }


def pressure(pairs):
    """统计仅一个韵母不同的双音词读音对，供搜索快速估算。"""
    spots = defaultdict(Counter)
    for _, pair in pairs:
        for j in (0, 1):
            i, f = split(pair[j])
            spots[j, i, pair[1 - j]][f] += 1
    costs = Counter()
    for counts in spots.values():
        for a, b in combinations(sorted(counts), 2):
            costs[a, b] += (counts[a] + counts[b]) / len(pairs)
    return costs


def personal(path):
    """一行一个候选、分音节台罗、使用次数，以制表符分隔。"""
    terms = Counter()
    with path.open(encoding="utf-8-sig") as fh:
        for line, fields in enumerate(csv.reader(fh, delimiter="\t"), 1):
            if not fields or fields[0].startswith("#"):
                continue
            if (
                len(fields) != 3
                or not fields[0].strip()
                or not fields[2].isdigit()
                or int(fields[2]) <= 0
            ):
                raise ValueError(f"{path} 第 {line} 行需要词、数字式台罗、正整数频次")
            ss = syllabify(fields[1])
            terms[fields[0].strip(), ss] += int(fields[2])
    if not terms:
        raise ValueError("个人词频表为空")
    return terms


def syllabify(text):
    tokens = re.split(r"[\s-]+", text.lower().strip(" -"))
    syllables = tuple(re.sub("[0-9]$", "", s) for s in tokens)
    for s in syllables:
        if split(s)[1] not in OLD:
            raise ValueError(f"无法编码 {s!r}")
    return syllables


def weighted_loss(terms, layout):
    """静态首选的额外损失。相同输出的不同读音合并计频。"""
    full, short = defaultdict(Counter), defaultdict(Counter)
    for (text, ss), n in terms.items():
        full[ss][text] += n
        short[tuple(code(s, layout) for s in ss)][text] += n
    wins = lambda index: sum(max(group.values()) for group in index.values())
    return wins(full) - wins(short), sum(terms.values())


def weighted_pressure(terms):
    """整词仅差一处韵码时，按两个无调全拼首选的较低频次估计合并代价。"""
    full = defaultdict(Counter)
    for (text, ss), n in terms.items():
        full[ss][text] += n
    total = sum(terms.values())
    spots = defaultdict(dict)
    for ss, outputs in full.items():
        top = max(outputs, key=outputs.get)
        for j, s in enumerate(ss):
            i, f = split(s)
            spots[ss[:j], i, ss[j + 1 :]][f] = (top, outputs[top])
    costs = Counter()
    # 对应一对不同的读音，允许次优汉字在两边都出现。
    for (before, i, after), group in spots.items():
        for a, b in combinations(sorted(group), 2):
            ta, na = group[a]
            tb, nb = group[b]
            if ta == tb:
                continue
            ca = full[before + (i + a,) + after]
            cb = full[before + (i + b,) + after]
            costs[a, b] += (
                (3 if before or after else 1)
                * (na + nb - max((ca + cb).values()))
                / total
            )
    return costs


def report_freq(label, terms, layout):
    diff, n = weighted_loss(terms, layout)
    if n:
        print(label, f"{diff}/{n}  {diff / n:.3%}")


def penalties(qz, tw, syllables, sets, terms):
    weights = Counter()
    for pair, p in weighted_pressure(terms).items():
        weights[pair] += 3.6 * p
    for dataset, factor in ((qz, 0.36), (tw, 0.40)):
        for pair, p in pressure(dataset).items():
            weights[pair] += factor * p
    # 高频音节同声母时，优先拆开常用韵。按实际共现的声母计算。
    for factor, data in sets:
        by_onset = defaultdict(Counter)
        total = 0
        for ss, n in data.items():
            for s in ss:
                i, f = split(s)
                by_onset[i][f] += n
                total += n
        for counts in by_onset.values():
            for a, b in combinations(sorted(counts), 2):
                weights[a, b] += 0.33 * factor * min(counts[a], counts[b]) / total
    support = defaultdict(set)
    for s in sorted(syllables):
        i, f = split(s)
        support[f].add(i)
    # 相近的韵尾有小幅共键奖励，保留低冲突的规律。
    for a, b in combinations(sorted(OLD), 2):
        weights[a, b] += 0.00018 * len(support[a] & support[b])
        if a == b.removesuffix("h") or a == b.removesuffix("nn"):
            weights[a, b] -= 0.0013
        if (
            (a[:-1] == b[:-1] and a[-1] + b[-1] in ("mp", "nt"))
            or a.endswith("k")
            and a[:-1] + "ng" == b
        ):
            weights[a, b] -= 0.0009
    # 保护已经发现的同码热点及泉腔关键区别。
    for x, y in [
        ("ir", "er"),
        ("ir", "i"),
        ("o", "oo"),
        ("e", "er"),
        ("ua", "ia"),
        ("ong", "iong"),
        ("ing", "uai"),
        ("ng", "erng"),
    ]:
        weights[tuple(sorted((x, y)))] += 1
    return weights


def features(data):
    """两键固定长度，所有相邻键均由一个声母键和一个韵母键组成。"""
    first, last, edges = Counter(), Counter(), defaultdict(Counter)
    for ss, n in data.items():
        parsed = [split(s) for s in ss]
        for j, (i, f) in enumerate(parsed):
            first[INITIAL[i]] += n
            last[f] += n
            edges[f][INITIAL[i]] += n
            if j + 1 < len(ss):
                edges[f][INITIAL[parsed[j + 1][0]]] += n
    total = 2 * sum(first.values())
    transitions = sum(sum(c.values()) for c in edges.values())

    def cost(a, b):
        same = FINGER[a] == FINGER[b]
        hand = FINGER[a] // 4 == FINGER[b] // 4
        return (
            same
            + 0.37 * (a == b)
            + 0.35 * (hand and abs(ROW[a] - ROW[b]) == 2)
            + 0.10 * hand
        )

    moves = {
        f: {
            k: sum(n * cost(a, k) for a, n in edges[f].items()) / transitions
            for k in KEYS
        }
        for f in OLD
    }
    first_load = {k: first[k] / total for k in KEYS}
    finger_load = [sum(first_load[k] for k in keys if k in KEYS) for keys in FINGERS]
    return first_load, finger_load, {f: last[f] / total for f in OLD}, moves


def search(qz, tw, syllables, sets, terms, steps, seed):
    rng = random.Random(seed)
    costs = penalties(qz, tw, syllables, sets, terms)
    params = [(w, features(d)) for w, d in sets]

    def group(k, fs):
        loss = sum(costs[tuple(sorted(p))] for p in combinations(fs, 2))
        loads = []
        for weight, (first, _, last, moves) in params:
            freq = sum(last[f] for f in fs)
            loss += weight * (
                sum(moves[f][k] for f in fs) + 55 * max(0, first[k] + freq - 0.085) ** 2
            )
            loads.append(freq)
        return loss, loads

    def score():
        result = sum(item[0] for item in cache.values())
        for j, (w, (_, fixed, _, _)) in enumerate(params):
            hits = fixed.copy()
            for k, (_, loads) in cache.items():
                hits[FINGER[k]] += loads[j]
            result += w * (
                13 * sum((x - 0.125) ** 2 for x in hits)
                + 42 * (sum(hits[:4]) - 0.50) ** 2
            )
        return result

    groups = {k: v.split() for k, v in BASE["finals"].items()}
    cache = {k: group(k, fs) for k, fs in groups.items()}
    best_loss = loss = score()
    best = groups.copy()
    for step in range(steps):
        a, b = rng.sample(KEYS, 2)
        x, y = groups[a][:], groups[b][:]
        toss = rng.random()
        if toss < 0.22:
            x, y = y, x
        elif toss < 0.70:
            i, j = rng.randrange(len(x)), rng.randrange(len(y))
            x[i], y[j] = y[j], x[i]
        elif len(x) > 1 and len(y) < 4:
            y.append(x.pop(rng.randrange(len(x))))
        else:
            continue
        old_a, old_b = cache[a], cache[b]
        cache[a], cache[b] = group(a, x), group(b, y)
        new_loss = score()
        temp = 0.006 * (0.0008 ** (step / steps))
        if new_loss <= loss or rng.random() < math.exp((loss - new_loss) / temp):
            groups[a], groups[b] = x, y
            loss = new_loss
            if loss < best_loss:
                best_loss, best = loss, groups.copy()
        else:
            cache[a], cache[b] = old_a, old_b
    return {f: k for k, fs in best.items() for f in fs}


def show(name, layout, samples, dicts, sounds):
    print(name)
    for tag, counts in samples:
        fingers, edges = loads(counts, layout)
        print(
            tag,
            "左手 %.2f%%" % (100 * sum(fingers[:4])),
            "八指",
            " ".join("%.2f" % (100 * f) for f in fingers),
            "同指/同键/同手跨两排/换手",
            " ".join("%.2f" % (100 * p) for p in edges.values()),
        )
        keys = Counter()
        for phrase, n in counts.items():
            for s in phrase:
                for k in code(s, layout):
                    keys[k] += n
        print(
            "最高键频",
            " ".join(
                f"{k} {100 * n / sum(keys.values()):.2f}%"
                for k, n in keys.most_common(3)
            ),
        )
    for tag, pairs in dicts:
        n = added(pairs, layout)
        print(tag, f"{n}/{len(pairs)}  {n / len(pairs):.2%}")
    print("泉州音节用码", len({code(s, layout) for s in sounds}), "/", len(sounds))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT / ".data")
    cli.add_argument(
        "--fetch", action="store_true", help="下载缺少的四份数据，校验版本"
    )
    cli.add_argument("--layout", type=Path, default=ROOT / "layout.json")
    cli.add_argument("--encode", nargs="+", help="数字式台罗，例 tsuan5-tsiu1")
    cli.add_argument("--search", type=Path, help="新候选 JSON 路径，拒绝覆盖")
    cli.add_argument("--seed", type=int, default=51)
    cli.add_argument("--steps", type=int, default=80000)
    cli.add_argument(
        "--personal",
        type=Path,
        help="用个人 TSV 替代起引词频，三列为词、数字式台罗、次数",
    )
    args = cli.parse_args()
    if not args.search:
        layout = unpack(json.loads(args.layout.read_text()))
        if set(layout) != set(OLD):
            cli.error("韵母集合与基线不符")
    if args.encode:
        if args.search:
            cli.error("--encode 与 --search 互斥")
        for text in args.encode:
            try:
                syllables = syllabify(text)
            except ValueError as e:
                cli.error(str(e))
            print(text, "→", " ".join(code(s, layout) for s in syllables))
        return

    def rows(name):
        return source(args.data, name, args.fetch)

    qz, sounds = quanzhou(rows("qz"))
    tw = taiwan(rows("taihoa"))
    qcounts = Counter(ss for _, ss in qz)
    if args.personal:
        terms = personal(args.personal)
        counts = Counter()
        for (_, ss), n in terms.items():
            counts[ss] += n
        tag = "个人词频"
    else:
        counts, total = freq(rows("kh-frequency"))
        terms = {(ss, ss): n for ss, n in counts.items()}
        print(
            "词频样本音节覆盖", sum(len(w) * n for w, n in counts.items()), "/", total
        )
        tag = "起引读音频次"
    if args.search:
        layout = search(
            qz,
            tw,
            sounds,
            [(0.60, qcounts), (0.40, counts)],
            terms,
            args.steps,
            args.seed,
        )
        with args.search.open("x") as out:
            json.dump(
                {
                    "initials": INITIAL,
                    "finals": {
                        k: " ".join(sorted(f for f in layout if layout[f] == k))
                        for k in KEYS
                    },
                },
                out,
                indent=2,
            )
            out.write("\n")
    samples = [("泉州例词", qcounts), (tag, counts)]
    test = taiwan(rows("itaigi"))
    trained = {w for w, _ in qz + tw}
    test = [(w, p) for w, p in test if w not in trained]
    dicts = [("泉州例词", qz), ("台华对照", tw), ("iTaigi", test)]
    groups = [
        ("单音", {k: v for k, v in terms.items() if len(k[1]) == 1}),
        ("双音", {k: v for k, v in terms.items() if len(k[1]) == 2}),
        ("全部", terms),
    ]
    for label, model in [("原固定首键", OLD), ("新试排", layout)]:
        show(label, model, samples, dicts, sounds)
        for name, group in groups:
            report_freq(name + "频次加权首选损失", group, model)
            if name != "全部" and not args.personal:
                top = sorted(group, key=lambda k: (-group[k], k))[:100]
                print(
                    name + "前100异读同码数",
                    len(top)
                    - len({tuple(code(s, model) for s in ss) for _, ss in top}),
                )


if __name__ == "__main__":
    main()
