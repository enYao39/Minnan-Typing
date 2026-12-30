"""试排二三混拼。固定声母、五元音和特殊标记，联合搜索第二、三键。"""

import argparse
import json
import math
import random
from collections import Counter
from itertools import pairwise, permutations
from pathlib import Path
from string import ascii_lowercase

from design import (
    FINGER,
    INITIAL,
    ROOT,
    ROW,
    freq,
    loads,
    personal,
    quanzhou,
    source,
    split,
)
from sanpin import BODY, MIXED, SPECIAL, make_layout, parts

BASES = tuple(BODY)
TAILS = ("m", "p", "n", "t", "ng", "k", "nn", "h")
FIXED = 28
ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
X = {k: row.index(k) + d for row, d in zip(ROWS, [0, 0.25, 0.75]) for k in row}
PAIRS = [
    ("ai", "au"),
    ("er", "ir"),
    ("ia", "ua"),
    ("iu", "ui"),
    ("iau", "uai"),
    ("m", "ng"),
]
PAIR_IDS = [(BASES.index(x), BASES.index(y)) for x, y in PAIRS]


def distance(x, y):
    return math.hypot(X[x] - X[y], ROW[x] - ROW[y])


def motion(x, y):
    same = FINGER[x] // 4 == FINGER[y] // 4
    return (
        1.8 * (FINGER[x] == FINGER[y])
        + 0.9 * (x == y)
        + 0.09 * same
        + 0.38 * (same and abs(ROW[x] - ROW[y]) == 2)
    )


COST = {x: {y: motion(x, y) for y in ascii_lowercase} for x in ascii_lowercase}


def path(s):
    i, f = split(s)
    b, t = parts(f)
    lead = FIXED + ascii_lowercase.index(INITIAL[i])
    if t in SPECIAL:
        return [lead, FIXED + ascii_lowercase.index(SPECIAL[t]), BASES.index(b)]
    return [lead, BASES.index(b)] + ([20 + TAILS.index(t)] if t else [])


def graph(data):
    hits = Counter()
    edges = Counter()
    for ss, n in data.items():
        seq = [k for s in ss for k in path(s)]
        for k in seq:
            hits[k] += n
        for x, y in pairwise(seq):
            edges[min(x, y), max(x, y)] += n
    return (
        [(k, n / hits.total()) for k, n in hits.items()],
        {k: n / edges.total() for k, n in edges.items()},
    )


CAPS = (0.115, 0.14, 0.16, 0.19, 0.19, 0.16, 0.14, 0.115)


def reference(path):
    reports = json.loads(path.read_text())
    stats = reports["lccc.gz"] if "lccc.gz" in reports else reports["local"]
    counts = stats["fingers"]
    if len(counts) != 8 or sum(counts) <= 0:
        raise ValueError("小鹤基准需要八指有效计数")
    return tuple(x / sum(counts) for x in counts)


def objective(data, grouping):
    graphs = [graph(d) for d in data]
    edges = Counter()
    for w, (_, es) in zip([0.6, 0.4], graphs):
        for k, n in es.items():
            edges[k] += w * n
    transitions = [(x, y, n) for (x, y), n in edges.items()]

    def score(v):
        c = sum(COST[v[x]][v[y]] * n for x, y, n in transitions)
        for w, (p, _) in zip([0.6, 0.4], graphs):
            load = [0] * 8
            hits = dict.fromkeys(ascii_lowercase, 0.0)
            for x, n in p:
                load[FINGER[v[x]]] += n
                hits[v[x]] += n
            c += w * (
                22 * (sum(load[:4]) - 0.50) ** 2
                + 14 * sum(max(0, y - limit) ** 2 for y, limit in zip(load, CAPS))
                + 0.23 * (load[0] + load[7])
                + 22 * sum(max(0, y - 0.10) ** 2 for y in hits.values())
            )
        if grouping:
            c += grouping * sum(max(0, distance(v[i], v[j]) - 1.2) for i, j in PAIR_IDS)
        return c

    return score


def search(data, seed, steps, grouping, tail):
    rng = random.Random(seed)
    v = [BODY[x] for x in BASES] + [MIXED[t] for t in TAILS] + list(ascii_lowercase)
    score = objective(data, grouping)
    # 三组鼻音与入声，在同一排从左到右，或同时反向。
    patterns = [
        list("".join(seq) + rest)
        for slots in [("xv", "er", "ui"), ("vx", "re", "iu")]
        for seq in permutations(slots)
        for rest in ("ay", "ya")
    ]
    if tail == "aei":
        patterns = [
            list(m + "a" + n + "e" + ng + "i" + nn + h)
            for m, n, ng, nn, h in permutations("rvuxy")
        ]
    if tail == "inner":
        patterns = [
            list("".join(seq) + rest)
            for seq in permutations(("xa", "re", "ui"))
            for rest in ("vy", "yv")
        ]
    if tail in ("inner", "row", "aei"):
        v[20:28] = rng.choice(patterns)
    best = loss = score(v)
    winner = v.copy()
    for step in range(steps):
        new = v.copy()
        r = rng.random()
        if r < 0.25 and tail in ("inner", "row", "aei"):
            new[20:28] = rng.choice(patterns)
        elif r < 0.25 and tail == "free":
            i, j = rng.sample(range(20, 28), 2)
            new[i], new[j] = new[j], new[i]
        elif r < 0.40 and grouping:
            (i, j), (k, l) = rng.sample(PAIR_IDS, 2)
            new[i], new[j], new[k], new[l] = v[k], v[l], v[i], v[j]
        elif r < 0.65:
            k = rng.choice(ascii_lowercase)
            if k in new[:20] or k in SPECIAL.values():
                continue
            new[rng.randrange(5, 20)] = k
        else:
            i, j = rng.sample(range(5, 20), 2)
            new[i], new[j] = new[j], new[i]
        val = score(new)
        if val <= loss or rng.random() < math.exp(
            (loss - val) / (0.014 * 0.001 ** (step / steps))
        ):
            v, loss = new, val
            if val < best:
                winner, best = v.copy(), val
    return best, {
        "body": dict(zip(BASES, winner[:20])),
        "tails": dict(zip(TAILS, winner[20:28])),
    }


def columns(data):
    """E3 固定 4 组右下斜对键，枚举排列。沿用 E1 的尾键。"""
    score = objective(data, 0)
    tails = json.loads((ROOT / "mixed-row.json").read_text())["tails"]
    suffix = [tails[t] for t in TAILS] + list(ascii_lowercase)
    best = math.inf
    # 同一对内，上排为 i 系，下排为 u 系。io/ue 只作助记。
    for slots in permutations(("sx", "dc", "gb", "hn")):
        base = {x: x for x in "aeiou"}
        base.update({"oo": "p", "m": "q", "ng": "w"})
        base.update(
            zip(["ia", "ua", "io", "ue", "iu", "ui", "iau", "uai"], "".join(slots))
        )
        for a, b in permutations(("rt", "tr", "ty", "yt", "kl", "lk"), 2):
            if set(a) & set(b):
                continue
            body = {**base, **dict(zip(("ai", "au", "er", "ir"), a + b))}
            cost = score([body[x] for x in BASES] + suffix)
            if cost < best:
                best = cost
                winner = {"body": body, "tails": tails}
    return best, winner


def samples(args):
    qz, _ = quanzhou(source(args.data, "qz", args.fetch))
    if args.personal:
        second = Counter()
        for (_, ss), n in personal(args.personal).items():
            second[ss] += n
    else:
        second = freq(source(args.data, "kh-frequency", args.fetch))[0]
    return [Counter(ss for _, ss in qz), second]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data", type=Path, default=ROOT / ".data")
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--personal", type=Path)
    p.add_argument(
        "--reference",
        type=Path,
        help="显示与普通话闲聊或本地小鹤八指占比的差异，仅供对照",
    )
    p.add_argument(
        "--columns", action="store_true", help="E3 固定上下配对，忽略退火选项"
    )
    p.add_argument(
        "--top", type=int, help="额外报告第二批样本中频次最高的 N 组无调读音"
    )
    p.add_argument("--seed", type=int, default=26)
    p.add_argument("--steps", type=int, default=30000)
    p.add_argument("--grouping", type=float, default=0.004)
    p.add_argument(
        "--tail", choices=["free", "row", "keep", "inner", "aei"], default="row"
    )
    p.add_argument("--save", type=Path, help="另存新键表")
    p.add_argument("--compare", type=Path, nargs="+", help="对比已有键表，跳过搜索")
    args = p.parse_args()
    data = samples(args)
    target = reference(args.reference) if args.reference else None
    configs = {"原版": None}
    if args.compare:
        for path in args.compare:
            configs[str(path)] = json.loads(path.read_text())
    else:
        if args.columns:
            score, config = columns(data)
        else:
            score, config = search(
                data, args.seed, args.steps, args.grouping, args.tail
            )
        print("试排得分", score, json.dumps(config))
        configs["试排"] = config
        if args.save:
            with args.save.open("x") as fh:
                json.dump(config, fh, indent=2)
                fh.write("\n")
    labels = ["泉州", "个人" if args.personal else "起引"]
    if args.top is not None:
        if args.top < 1:
            p.error("--top 需大于零")
        top = Counter(dict(data[1].most_common(args.top)))
        print(labels[1], f"前 {len(top)} 组读音占 {top.total()}/{data[1].total()} 次")
        labels.append(f"{labels[1]}前{len(top)}")
        data.append(top)
    for name, config in configs.items():
        layout = make_layout("mixed", config)
        print(name)
        for label, counts in zip(labels, data):
            f, e = loads(counts, layout)
            print(
                label,
                f"左手 {sum(f[:4]):.2%}  两小指 {f[0] + f[7]:.2%}  "
                f"同指 {e['same']:.2%}  重复 {e['repeat']:.2%}  "
                f"同手跨两排 {e['jump']:.2%}  换手 {e['alt']:.2%}",
            )
            if target:
                print(
                    "八指平均绝对偏差",
                    f"{sum(abs(x - y) for x, y in zip(f, target)) * 100 / 8:.2f} 个百分点",
                )
            print("左小指至右小指", " ".join(f"{x:.2%}" for x in f))


if __name__ == "__main__":
    main()
