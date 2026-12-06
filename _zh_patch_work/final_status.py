import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(ROOT, r"_zh_patch_work\patch_project")
INST = os.path.join(ROOT, "data")
ORIG = os.path.join(ROOT, r"_zh_patch_backup\data")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac, is_clean_japanese


def parts(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = raw[e["offset"]:e["offset"] + e["size"]]
    s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
    return s.split("\x00")


for fn in ["text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac"]:
    o = parts(os.path.join(ORIG, "story", "text", "jpn", fn))
    i = parts(os.path.join(INST, "story", "text", "jpn", fn))
    print(fn, "changed", sum(1 for a, b in zip(o, i) if a != b), "clean_ja", sum(1 for x in o if is_clean_japanese(x)))

p_ui = os.path.join(INST, "text", "jpn", "jpn_idlist.txt")
p_uio = os.path.join(ORIG, "text", "jpn", "jpn_idlist.txt")
a = open(p_uio, "rb").read().decode("utf-16", errors="replace").splitlines()
b = open(p_ui, "rb").read().decode("utf-16", errors="replace").splitlines()
print("jpn_idlist changed lines", sum(1 for x, y in zip(a, b) if x != y), "total", len(a))

for p in [os.path.join(INST, "story", "text", "jpn", "text_00_0-02.pac"), p_ui]:
    print("mtime", os.path.basename(p), os.path.getmtime(p))
