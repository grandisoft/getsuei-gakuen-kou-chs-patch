import json
import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(ROOT, r"_zh_patch_work\patch_project")
ORIG = os.path.join(ROOT, r"_zh_patch_backup\data\story\text\jpn")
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
    ps = parts(os.path.join(ORIG, fn))
    print("=" * 70, fn)
    n = 0
    for i, p in enumerate(ps):
        if is_clean_japanese(p) and p not in t:
            print(f"{i:05d}\t{p[:160]}")
            n += 1
    print("untranslated clean parts:", n)
