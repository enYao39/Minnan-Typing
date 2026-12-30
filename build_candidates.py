"""从本地字词表重建 index.html 中可离线使用的 E3 候选数据。"""

import argparse
import json
import re
from collections import Counter, defaultdict

from design import HAN, OLD, ROOT, quanzhou, source, split

# 优先展示试打例子与常见词。这些顺序不是语料频次。
PREFERRED = """
猜猜 tshai1-tshai1
我的 gua2-e5
看有 khuann3-u6
著講 tir6-kang2
泉州 tsuan5-tsiu1
來去 lai5-khir3
食飯 tsiah8-perng7
汝好 lir2-ho2
你好 li2-ho2
汝好 li2-ho2
福建 hok4-kian3
閩南語 ban5-lam5-gir2
臺灣 tai5-uan5
朋友 ping5-iu2
多謝 to1-sia7
知影 tsai1-iann2
今仔日 kin1-a2-lit8
"""
COMMON = """我汝你伊阮咱恁是有無的好人一二三四五六七八九十百千萬今明昨這佇會欲卜來去食飯水茶厝講愛看聽知影想咧啥物時陣日月年暝天早暗歹勢多謝好真不敢有咱恁愛大細男女囝仔學校朋友家加叫做新老內外生小上落下台灣臺泉州福建廈門閩南語話打字路車行買賣到開關出入全轉專周酒就利理合和""".replace(
    " ", ""
)


def build(data, fetch=False):
    rows = list(source(data, "qz", fetch))
    lex = defaultdict(dict)
    tones = defaultdict(set)
    mentions = Counter()
    common = {c: i for i, c in enumerate(reversed(COMMON), 1)}

    def put(word, reading, rank):
        sound = re.sub("[0-9]", "", reading)
        if word not in lex[sound]:
            lex[sound][word] = (rank, reading)

    for line in PREFERRED.splitlines():
        if line:
            word, reading = line.split()
            put(word, reading, 0)

    for row in rows:
        word = row["hanji"]
        reading = row["lomaji_ascii"].split("[")[0]
        if not HAN.fullmatch(word) or not re.fullmatch("[a-z]+[0-9]", reading):
            continue
        tones[word, reading[:-1]].add(reading)
        mentions[word, reading[:-1]] += row["definitions"].count(word)
    for (ch, sound), readings in tones.items():
        # 同字同无调音只列一次。多调不确定时保留无调拼写。
        put(ch, min(readings) if len(readings) == 1 else sound, 1)

    for word, ss in quanzhou(rows)[0]:
        readings = [tones[ch, s] for ch, s in zip(word, ss)]
        reading = (
            "-".join(min(r) for r in readings)
            if all(len(r) == 1 for r in readings)
            else "-".join(ss)
        )
        put(word, reading, 1)

    for name in ("taihoa", "itaigi"):
        for row in source(data, name, fetch):
            word = row["HanLoTaibunKip"]
            if not HAN.fullmatch(word) or not 1 <= len(word) <= 5:
                continue
            for variant in row["KipInput"].lower().split("/"):
                syllables = re.split(r"[\s-]+", variant.strip(" -"))
                if len(syllables) != len(word) or not all(
                    re.fullmatch(r"[a-z]+[0-9]?", s) for s in syllables
                ):
                    continue
                ss = [s.rstrip("0123456789") for s in syllables]
                if all(split(s)[1] in OLD for s in ss):
                    put(word, "-".join(syllables), 2)
    result = {}
    for key, entries in sorted(lex.items()):

        def order(w, entries=entries, key=key):
            return entries[w][0], -common.get(w, 0), -mentions[w, key], w

        # 省略与索引重复的拼写。只有各音节均有调号时才附上数字调。
        result[key] = []
        for word in sorted(entries, key=order):
            digits = "".join(re.findall("[0-9]", entries[word][1]))
            result[key].append(word + (digits if len(digits) == len(word) else ""))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--fetch", action="store_true")
    args = p.parse_args()
    lex = build(ROOT / ".data", args.fetch)
    data = json.dumps(lex, ensure_ascii=False, separators=(",", ":"))
    path = ROOT / "docs/index.html"
    start = '<script type="application/json" id="lexicon">'
    left, rest = path.read_text().split(start)
    right = rest.split("</script>", 1)[1]
    path.write_text(left + start + data + "</script>" + right)
    print(
        "按字词和无调读音去重",
        Counter(len(key.split("-")) for key, values in lex.items() for _ in values),
    )


if __name__ == "__main__":
    main()
