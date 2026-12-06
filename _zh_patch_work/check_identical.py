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
    print("=" * 70, fn)
    for p in parts(os.path.join(ORIG, fn)):
        if is_clean_japanese(p) and p in t and t[p] == p:
            print("  ", repr(p[:100]))
