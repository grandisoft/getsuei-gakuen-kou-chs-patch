# -*- coding: utf-8 -*-
"""check_missing_glyphs.py <pack> [<pack> ...]
比对 out/zh_all_v8 里译文用字与该包 font.abc 码点表，找出字体里没有的字。
HIP 容器字体包无法新增字形，译文必须只用原字体已有的字。
"""
import os, sys, struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
OUT = os.path.join(HERE, "out", "zh_all_v8")


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


def check(nm):
    z = blobs(os.path.join(OUT, nm + ".pac"))
    abc = z["font.abc"]
    nc = struct.unpack_from("<H", abc, 20)[0]
    txt = pool(z["string.atf"]).decode("utf-16le", "replace")
    chars = {c for c in txt if ord(c) > 0x20 and c not in "\r\n"}
    # 码点表覆盖 0..nc-1，末位字形（码点 == nc）由 trailer 首 u16 映射，
    # 所以 ord(c) == nc 仍然有字形；只有严格大于 nc 才是真缺字。
    need = sorted(c for c in chars if ord(c) > nc)
    print("%-20s nc=%-6d chars=%-5d MISSING=%-3d %s"
          % (nm, nc, len(chars), len(need), "".join(need)))
    return need


if __name__ == "__main__":
    names = sys.argv[1:]
    if not names:
        names = [f[:-4] for f in os.listdir(OUT) if f.endswith(".pac")]
    tot = 0
    for nm in names:
        try:
            tot += len(check(nm))
        except Exception as e:
            print("%-20s ERROR %s" % (nm, e))
    print("TOTAL MISSING %d" % tot)
