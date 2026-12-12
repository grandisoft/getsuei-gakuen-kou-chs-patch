# -*- coding: utf-8 -*-
"""check_rendered_glyphs.py <pack> [...]

比 check_glyphs_real.py 更严：不仅要求 table[cp] 指向有效字形，
还要求那块图集区域真的有非零像素。

HIP 包重建时图集是全透明画布，原字形位置全部留空；如果某个字
的码点原本就有映射（日文汉字常见），构建器会认为「已覆盖」而
不重新烘焙 —— 数据上 0 缺字，实际渲染是空白。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac  # noqa: E402
import build_baked as bb            # noqa: E402

OUT = os.environ.get("CRG_OUT", os.path.join(HERE, "out", "zh_all_v8"))


def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


def check(nm):
    raw = open(os.path.join(OUT, nm + ".pac"), "rb").read()
    z = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
         for e in parse_fpac(raw)["entries"]}
    abc = z["font.abc"]
    nc = struct.unpack_from("<H", abc, 20)[0]
    rs = 22 + nc * 2 + 6
    k = (len(abc) - rs) // 56
    tbl = struct.unpack_from("<%dH" % nc, abc, 22)
    last = struct.unpack_from("<H", abc, 22 + nc * 2)[0]
    img, _ = bb.tga_decode(z["font.hip"])

    txt = pool(z["string.atf"]).decode("utf-16le", "replace")
    # 全角空格本来就应该是空白，不计入
    chars = {c for c in txt if ord(c) > 0x20 and c not in "\r\n\u3000"}
    blank = []
    for c in chars:
        cp = ord(c)
        g = tbl[cp] if cp < nc else (last if cp == nc else 0)
        if g <= 0 or g >= k:
            blank.append(c)
            continue
        x0, x1, y0, y1 = struct.unpack_from("<4i", abc, rs + k * 24 + g * 32)
        if x1 <= x0 or y1 <= y0:
            blank.append(c)
            continue
        if not img[y0:y1, x0:x1].any():
            blank.append(c)
    if blank:
        print("%-22s 空白字形 %-4d %s"
              % (nm, len(blank), "".join(sorted(blank))[:70]))
    return blank


if __name__ == "__main__":
    names = sys.argv[1:]
    if not names:
        names = [f[:-4] for f in os.listdir(OUT) if f.endswith(".pac")]
    tot = 0
    bad = 0
    for nm in sorted(names):
        try:
            b = check(nm)
            if b:
                bad += 1
                tot += len(b)
        except Exception as e:
            print("%-22s ERROR %s" % (nm, e))
    print("---")
    print("受影响包 %d / %d ，空白字形合计 %d" % (bad, len(names), tot))
