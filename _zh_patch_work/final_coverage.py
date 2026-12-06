import json
import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(ROOT, r"_zh_patch_work\patch_project")
ORIG = os.path.join(ROOT, r"_zh_patch_backup\data\story\text\jpn")
INST = os.path.join(ROOT, r"data\story\text\jpn")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac, is_clean_japanese

t = json.load(open(os.path.join(PROJ, "user_translations.json"), encoding="utf-8"))


def parts(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = raw[e["offset"]:e["offset"] + e["size"]]
    return b[:len(b)//2*2].decode("utf-16le", errors="replace").split("\x00")


for fn in ["text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac"]:
    o = parts(os.path.join(ORIG, fn))
    i = parts(os.path.join(INST, fn))
    clean = [(a, b) for a, b in zip(o, i) if is_clean_japanese(a)]
    in_table = sum(1 for a, _ in clean if a in t)
    identical = sum(1 for a, _ in clean if a in t and t[a] == a)
    changed = sum(1 for a, b in clean if a != b)
    print(fn, "clean", len(clean), "in table", in_table, "identical names", identical, "changed", changed)

    # show any clean part not properly handled
    bad = [(a, b) for a, b in clean if a in t and t[a] != a and a == b]
    print("  failed to apply:", len(bad))
    for a, b in bad[:10]:
        print("   ", repr(a[:80]), "->", repr(t[a][:80]))
