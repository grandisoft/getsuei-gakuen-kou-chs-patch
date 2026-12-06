# -*- coding: utf-8 -*-
"""校验 out/zh_all_v8_s42b：尺寸、缺字、atf 是否与已部署版逐字节相同。"""
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "patch_project"))
import build_baked as bb
import patch_tools as pt

HERE = os.path.dirname(os.path.abspath(__file__))
GAME = os.path.dirname(HERE)
DEP = os.path.join(GAME, "data", "story", "text", "jpn")
NEW = os.path.join(HERE, "out", "zh_all_v8_s42b")


def entries(p):
    d = open(p, "rb").read()
    t = pt.parse_fpac(d)
    return {e["name"]: d[e["offset"]:e["offset"] + e["size"]] for e in t["entries"]}


def main():
    names = sorted(os.path.splitext(os.path.basename(p))[0]
                   for p in glob.glob(os.path.join(NEW, "*.pac")))
    bad_size, bad_blank, bad_atf, bad_tr = [], [], [], []
    tot_blank = 0
    for name in names:
        E = entries(os.path.join(NEW, name + ".pac"))
        img, _ = bb.tga_decode(E["font.hip"])
        h, w = img.shape
        if w > 1024 or h > 2048:
            bad_size.append((name, w, h))
        abc = E["font.abc"]
        nc = struct.unpack_from("<H", abc, 20)[0]
        rs = 22 + nc * 2 + 6
        k = (len(abc) - rs) // 56
        tr = struct.unpack_from("<3h", abc, rs - 6)
        if tr != (k - 1, k, 0):
            bad_tr.append((name, tr, k))
        tbl = __import__("numpy").frombuffer(abc[22:22 + nc * 2], dtype="uint16")
        atf = E["string.atf"]
        a, b = struct.unpack_from("<II", atf, 48)
        txt = atf[a + b:].decode("utf-16-le", "ignore")
        chars = {c for c in txt if ord(c) > 0x20 and c != "\u3000"}
        blank = 0
        for c in chars:
            cp = ord(c)
            g = int(tbl[cp]) if cp < nc else (tr[0] if cp == nc else 0)
            if g <= 0 or g >= k:
                blank += 1
                continue
            x0, x1, y0, y1 = struct.unpack_from("<4i", abc, rs + k * 24 + g * 32)
            if not img[y0:y1, x0:x1].any():
                blank += 1
        if blank:
            bad_blank.append((name, blank))
            tot_blank += blank
        old = os.path.join(DEP, name + ".pac")
        if os.path.exists(old):
            if entries(old)["string.atf"] != atf:
                bad_atf.append(name)

    print("包数 %d" % len(names))
    print("尺寸超限 %d %s" % (len(bad_size), bad_size[:6]))
    print("trailer 异常 %d %s" % (len(bad_tr), bad_tr[:6]))
    print("缺字包 %d，空白字形合计 %d %s" % (len(bad_blank), tot_blank, bad_blank[:8]))
    print("atf 与已部署版不同 %d %s" % (len(bad_atf), bad_atf[:8]))


if __name__ == "__main__":
    main()
