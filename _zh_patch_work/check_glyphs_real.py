# -*- coding: utf-8 -*-
"""check_glyphs_real.py <pack> [...]

check_missing_glyphs.py 只判断 ord(c) > nc（码点表覆盖范围），
但码点表里值为 0 表示「空字形」—— 那种字渲染出来是空白，
它却算作有字。本脚本按 glyph id 判断：g<=0 或越界都算缺。

HIP 容器字体包（v8 构建器不支持，字体仍是原版日文字库）会大面积命中。
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac  # noqa: E402

OUT = os.path.join(HERE, "out", "zh_all_v8")


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
            for e in info["entries"]}


def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


def table_of(abc):
    nc = struct.unpack_from("<H", abc, 20)[0]
    tbl = struct.unpack_from("<%dH" % nc, abc, 22)
    rs = 22 + nc * 2 + 6
    k = (len(abc) - rs) // 56
    last = struct.unpack_from("<H", abc, 22 + nc * 2)[0]   # trailer 首 u16
    return nc, tbl, k, last


def check(nm):
    z = blobs(os.path.join(OUT, nm + ".pac"))
    nc, tbl, k, last = table_of(z["font.abc"])
    txt = pool(z["string.atf"]).decode("utf-16le", "replace")
    chars = {c for c in txt if ord(c) > 0x20 and c not in "\r\n"}
    miss = set()
    for c in chars:
        cp = ord(c)
        if cp < nc:
            g = tbl[cp]
        elif cp == nc:
            g = last
        else:
            g = 0
        if g <= 0 or g >= k:
            miss.add(c)
    if miss:
        print("%-22s nc=%-6d k=%-5d MISSING=%-3d %s"
              % (nm, nc, k, len(miss), "".join(sorted(miss))))
    return miss


if __name__ == "__main__":
    names = sys.argv[1:]
    if not names:
        names = [f[:-4] for f in os.listdir(OUT) if f.endswith(".pac")]
    tot = 0
    bad = 0
    for nm in sorted(names):
        try:
            m = check(nm)
            if m:
                bad += 1
                tot += len(m)
        except Exception as e:
            print("%-22s ERROR %s" % (nm, e))
    print("---")
    print("受影响包 %d / %d ，缺字种类合计 %d" % (bad, len(names), tot))
