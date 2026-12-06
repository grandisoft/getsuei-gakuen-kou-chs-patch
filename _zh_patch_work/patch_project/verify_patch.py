import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from patch_tools import parse_fpac

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(BASE, r"_zh_patch_work\patch_project")
OUT = os.path.join(PROJ, "out")


def atf_text(path):
    d = open(path, "rb").read()
    info = parse_fpac(d)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = d[e["offset"]:e["offset"] + e["size"]]
    return b[:len(b) // 2 * 2].decode("utf-16le", errors="replace")


for fn in ["text_00_0-01.pac", "text_00_0-02.pac"]:
    src = os.path.join(BASE, r"data\story\text\jpn", fn)
    dst = os.path.join(OUT, r"data\story\text\jpn", fn)
    a, b = open(src, "rb").read(), open(dst, "rb").read()
    print("=" * 70)
    print(fn, "size equal:", len(a) == len(b), len(a))
    ia, ib = parse_fpac(a), parse_fpac(b)
    print("entries identical:", ia == ib)
    ta, tb = atf_text(src), atf_text(dst)
    pa, pb = ta.split("\x00"), tb.split("\x00")
    diffs = [(x, y) for x, y in zip(pa, pb) if x != y]
    print("changed parts:", len(diffs))
    for x, y in diffs[:8]:
        print("  JA:", repr(x[:80]))
        print("  ZH:", repr(y[:80]))

ui_src = os.path.join(BASE, r"data\text\jpn\jpn_idlist.txt")
ui_dst = os.path.join(OUT, r"data\text\jpn\jpn_idlist.txt")
a = open(ui_src, "rb").read().decode("utf-16", errors="replace").splitlines()
b = open(ui_dst, "rb").read().decode("utf-16", errors="replace").splitlines()
print("=" * 70)
print("jpn_idlist lines:", len(a), len(b))
diffs = [(x, y) for x, y in zip(a, b) if x != y]
print("changed lines:", len(diffs))
for x, y in diffs[:10]:
    print("  JA:", repr(x))
    print("  ZH:", repr(y))
