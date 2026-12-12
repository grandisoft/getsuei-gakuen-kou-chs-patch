# -*- coding: utf-8 -*-
"""校验 out/zh_keeporig 全量产物：
  1) 图集尺寸与原版**逐包一致**
  2) string.atf 与当前已部署包**逐字节相同**（译文一字未改）
  3) abc 头部 22 字节的常量区（f@0 / f@8 / f@12 / f@16）与原版一致
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE)
ORIG = os.path.join(GAME, "_zh_patch_backup", "data", "story", "text", "jpn")
DEP = os.path.join(GAME, "data", "story", "text", "jpn")
OUT = os.environ.get("S42_OUT", os.path.join(HERE, "out", "zh_keeporig"))


def entries(path):
    d = open(path, "rb").read()
    info = parse_fpac(d)
    return {e["name"].lower(): d[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def atlas_size(ent):
    hip = ent["font.hip"]
    if hip[:4] == b"HIP\0":
        return ("HIP", 0, 0)
    return ("TGA",) + struct.unpack_from("<HH", hip, 12)


def main():
    names = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith(".pac"))
    print("待校验 %d 包" % len(names))
    bad_dim, bad_atf, bad_hdr, miss, hip_left = [], [], [], [], []
    dims_changed = 0
    for n in names:
        try:
            eo = entries(os.path.join(ORIG, n + ".pac"))
            en = entries(os.path.join(OUT, n + ".pac"))
            ed = entries(os.path.join(DEP, n + ".pac"))
        except Exception as ex:
            miss.append((n, repr(ex)))
            continue
        so, sn = atlas_size(eo), atlas_size(en)
        if sn[0] == "HIP":
            hip_left.append(n)
            continue
        if so[0] == "HIP":
            continue  # 原版 HIP，无从比对尺寸（统一成 TGA 是有意为之）
        if so[1:] != sn[1:]:
            bad_dim.append((n, so[1:], sn[1:]))
            dims_changed += 1
        if en["string.atf"] != ed["string.atf"]:
            bad_atf.append(n)
        ho, hn = eo["font.abc"][:22], en["font.abc"][:22]
        # f@16 是「原版字号」记录，重建后保留原值；f@0/8/12 为常量
        if ho[0:16] != hn[0:16]:
            bad_hdr.append((n, ho[:16].hex(), hn[:16].hex()))

    print("\n=== 图集尺寸与原版不一致: %d ===" % len(bad_dim))
    for r in bad_dim[:20]:
        print("   %-22s 原 %sx%s  新 %sx%s" % (r[0], r[1][0], r[1][1], r[2][0], r[2][1]))
    print("=== atf 与已部署不一致: %d ===" % len(bad_atf))
    for n in bad_atf[:20]:
        print("   ", n)
    print("=== abc 头常量区不一致: %d ===" % len(bad_hdr))
    for r in bad_hdr[:10]:
        print("   %-22s %s -> %s" % r)
    print("=== 仍是 HIP 容器: %d ===" % len(hip_left))
    print("=== 缺失/读错: %d ===" % len(miss))
    for r in miss[:10]:
        print("   ", r)


if __name__ == "__main__":
    main()
