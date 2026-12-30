"""从 layout.json 重绘键位图，无需外部包。"""

import json
from xml.etree import ElementTree as xml

from design import OLD, ROOT, code, unpack

layout = json.loads((ROOT / "layout.json").read_text())
mapping = unpack(layout)
if set(mapping) != set(OLD):
    raise ValueError("请先核对韵母")
initials = {k: i or "Ø" for i, k in layout["initials"].items()}
svg = xml.Element(
    "svg",
    xmlns="http://www.w3.org/2000/svg",
    viewBox="0 0 1304 560",
    width="1304",
    height="560",
    style="font-family:Arial,'Noto Sans CJK SC',sans-serif",
)
xml.SubElement(svg, "title").text = "泉腔台罗双拼键位图，橙色声母，蓝色韵母"
ink, teal, red = "#182e40", "#036476", "#bb4319"


def label(x, y, text, size, color=ink, weight=500, align="start"):
    attr = {"font-size": str(size), "font-weight": str(weight), "text-anchor": align}
    xml.SubElement(svg, "text", x=str(x), y=str(y), fill=color, **attr).text = text


def rect(x, y, w, h, color, r=0):
    xml.SubElement(
        svg,
        "rect",
        x=str(x),
        y=str(y),
        width=str(w),
        height=str(h),
        fill=color,
        rx=str(r),
    )


rect(0, 0, 1304, 560, "#edf3f5", 18)
label(32, 54, "泉腔台罗双拼", 32, weight=700)
label(246, 52, "方案 C  /  试排 01", 20)
label(806, 52, "首键  声母", 21, red, 700)
label(975, 52, "次键  韵母", 21, teal, 700)
label(1144, 52, "Ø  零声母", 21)
for r, (start, row) in enumerate(
    [(28, "qwertyuiop"), (61, "asdfghjkl"), (128, "zxcvbnm")]
):
    for j, k in enumerate(row):
        x, y = start + 126 * j, 83 + 131 * r
        rect(x, y + 3, 114, 119, "#d6e0e3", 12)
        rect(x, y, 114, 119, "#ffffff", 12)
        label(x + 12, y + 33, k.upper(), 27, weight=700)
        label(x + 101, y + 32, initials.get(k, ""), 23, red, 700, "end")
        parts = layout["finals"][k].split()
        # 在两行之间平衡字符长度，长韵母仍能完整显示。
        choices = [
            (" ".join(parts[:i]), " ".join(parts[i:])) for i in range(1, len(parts) + 1)
        ]
        lines = min(choices, key=lambda p: max(map(len, p)))
        for idx, line in enumerate(lines):
            label(
                x + 57,
                y + 69 + idx * 30,
                line,
                min(21, 172 // max(1, len(line))),
                teal,
                600,
                "middle",
            )
for j, (w, ss) in enumerate(
    [
        ("泉州", "tsuan tsiu"),
        ("來去", "lai khir"),
        ("內科", "lai kher"),
        ("食飯", "tsiah perng"),
    ]
):
    x = 60 + 316 * j
    label(x, 524, w, 23, weight=600)
    label(
        x + 82,
        524,
        "  ".join(code(s, mapping).upper() for s in ss.split()),
        24,
        teal,
        700,
    )
xml.indent(svg)
xml.ElementTree(svg).write(ROOT / "keyboard.svg", encoding="utf-8")
