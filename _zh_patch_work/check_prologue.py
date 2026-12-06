import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(ROOT, r"_zh_patch_work\patch_project")
ORIG = os.path.join(ROOT, r"_zh_patch_backup\data\story\text\jpn")
INST = os.path.join(ROOT, r"data\story\text\jpn")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac, is_clean_japanese


def parts(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = raw[e["offset"]:e["offset"] + e["size"]]
    s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
    return s.split("\x00")


for fn in ["text_00_0-01.pac", "text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac"]:
    o = parts(os.path.join(ORIG, fn))
    i = parts(os.path.join(INST, fn))
    clean = sum(1 for x in o if is_clean_japanese(x))
    changed = sum(1 for a, b in zip(o, i) if a != b)
    clean_changed = sum(1 for a, b in zip(o, i) if a != b and is_clean_japanese(a))
    print(fn, "clean_ja_parts", clean, "translated_parts", changed, "clean_translated", clean_changed)
    for a, b in zip(o, i):
        if a != b and is_clean_japanese(a):
            print("  JA:", repr(a[:70]))
            print("  ZH:", repr(b[:70]))
            break
