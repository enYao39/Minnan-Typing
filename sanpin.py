"""Compare two, three and variable-length codes on the same samples."""

import argparse
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from design import (
    FINGER,
    INITIAL,
    OLD,
    ROOT,
    code,
    freq,
    loads,
    quanzhou,
    source,
    syllabify,
    unpack,
)

# 按台罗字形拆分。复元音整组编码，鼻化和闭音节标记放在第三位。
BODY = {
    "a": "a",
    "e": "e",
    "i": "i",
    "o": "o",
    "u": "u",
    "oo": "c",
    "er": "z",
    "ir": "n",
    "m": "h",
    "ng": "k",
    "ai": "s",
    "au": "w",
    "ia": "p",
    "iau": "y",
    "io": "d",
    "iu": "v",
    "ua": "l",
    "uai": "t",
    "ue": "x",
    "ui": "g",
}
FIXED = {
    "m": "m",
    "n": "n",
    "ng": "g",
    "p": "p",
    "t": "t",
    "k": "k",
    "h": "h",
    "nn": "v",
    "nnh": "x",
    "ngh": "r",
}
MIXED = {
    "": "",
    "m": "v",
    "n": "x",
    "ng": "u",
    "p": "r",
    "t": "e",
    "k": "i",
    "h": "y",
    "nn": "a",
}
# 第二键出现这两个标记时，第三键读作基础拼法。
SPECIAL = {"nnh": "f", "ngh": "j"}


def parts(f):
    if f in BODY:
        return f, ""
    for suffix in ("nnh", "ngh", "nn", "ng", "m", "n", "p", "t", "k", "h"):
        if f.endswith(suffix) and f.removesuffix(suffix) in BODY:
            return f.removesuffix(suffix), suffix
    raise ValueError(f)


def make_layout(mode, config=None):
    bodies, tails = BODY, MIXED
    if mode == "mixed" and config is not None:
        bodies = config["body"]
        endings = config["tails"]
        if (
            set(bodies) != set(BODY)
            or len(set(bodies.values())) != len(BODY)
            or not set(bodies.values())
            <= set("abcdefghijklmnopqrstuvwxyz") - set(SPECIAL.values())
            or set(endings) != set(MIXED) - {""}
            or set(endings.values()) != set(MIXED.values()) - {""}
        ):
            raise ValueError("请核对混拼基础键、尾键及保留键")
        tails = {"": "", **endings}
    if mode == "double":
        return unpack(json.loads((ROOT / "layout.json").read_text()))
    if mode not in ("fixed", "mixed"):
        raise ValueError(mode)
    mapping = {}
    for f in OLD:
        body, suffix = parts(f)
        if mode == "fixed":
            # 无尾时用第二键对侧手的食指补位。
            filler = "j" if FINGER[BODY[body]] < 4 else "f"
            mapping[f] = BODY[body] + (FIXED[suffix] if suffix else filler)
        elif suffix in SPECIAL:
            mapping[f] = SPECIAL[suffix] + bodies[body]
        else:
            mapping[f] = bodies[body] + tails[suffix]
    return mapping


@lru_cache(None)
def inverse(items):
    mapping = dict(items)
    finals = {v: k for k, v in mapping.items()}
    if len(finals) != len(mapping):
        raise ValueError("韵母编码重复")
    return {v: k for k, v in INITIAL.items()}, finals


def decode(text, mode, layout=None):
    """解析完整无调编码串。混拼读完两键后，只有独立尾码才能延长音节。"""
    if mode not in ("fixed", "mixed"):
        raise ValueError(mode)
    initials, finals = inverse(tuple((layout or make_layout(mode)).items()))
    pos = 0
    result = []
    while pos < len(text):
        if pos + 2 > len(text) or text[pos] not in initials:
            raise ValueError(text[pos:])
        size = 2
        if (
            mode == "fixed"
            or text[pos + 1] in SPECIAL.values()
            or (pos + 2 < len(text) and text[pos + 2] not in initials)
        ):
            size = 3
        final = text[pos + 1 : pos + size]
        if pos + size > len(text) or final not in finals:
            raise ValueError(text[pos:])
        result.append(initials[text[pos]] + finals[final])
        pos += size
    return tuple(result)


def evaluate(counts, layout):
    lengths = Counter()
    keys = Counter()
    for ss, n in counts.items():
        for s in ss:
            text = code(s, layout)
            lengths[len(text)] += n
            for key in text:
                keys[key] += n
    fingers, edges = loads(counts, layout)
    same100 = (
        100 * edges["same"] * (keys.total() - sum(counts.values())) / lengths.total()
    )
    key, n = keys.most_common(1)[0]
    return (
        f"平均 {keys.total() / lengths.total():.3f} 键，"
        f"两键占 {lengths[2] / lengths.total():.2%}，"
        f"左手 {sum(fingers[:4]):.2%}，同指 {edges['same']:.2%}，"
        f"每百音节同指 {same100:.2f} 次，换手 {edges['alt']:.2%}，最高键频 {key.upper()} {n / keys.total():.2%}"
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--data", type=Path, default=ROOT / ".data")
    cli.add_argument("--fetch", action="store_true")
    cli.add_argument("--mixed", type=Path, help="载入备选混拼键位 JSON")
    cli.add_argument("--encode", nargs="+")
    cli.add_argument("--decode", help="解析一个连续的混拼串")
    args = cli.parse_args()
    modes = {"double": "双拼", "fixed": "三拼", "mixed": "混拼"}
    config = json.loads(args.mixed.read_text()) if args.mixed else None
    if args.mixed:
        modes = {"mixed": "混拼"}
    if args.decode:
        print(
            "-".join(decode(args.decode.lower(), "mixed", make_layout("mixed", config)))
        )
        return
    if args.encode:
        for phrase in args.encode:
            print(phrase)
            for mode, title in modes.items():
                layout = make_layout(mode, config)
                print(title, " ".join(code(s, layout) for s in syllabify(phrase)))
        return
    qz, sounds = quanzhou(source(args.data, "qz", args.fetch))
    samples = {
        "泉州例词": Counter(ss for _, ss in qz),
        "起引频次": freq(source(args.data, "kh-frequency", args.fetch))[0],
    }
    for mode, title in modes.items():
        layout = make_layout(mode, config)
        print(
            title,
            "泉州无调音节占码",
            len({code(s, layout) for s in sounds}),
            "/",
            len(sounds),
        )
        for tag, counts in samples.items():
            print(tag, evaluate(counts, layout))
            if mode != "double":
                for ss in counts:
                    assert (
                        decode("".join(code(s, layout) for s in ss), mode, layout) == ss
                    )


if __name__ == "__main__":
    main()
