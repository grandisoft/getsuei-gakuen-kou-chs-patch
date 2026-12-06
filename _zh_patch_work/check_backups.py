import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
sys.path.insert(0, os.path.join(ROOT, r"_zh_patch_work\patch_project"))
from patch_tools import parse_fpac

paths = [
    os.path.join(ROOT, r"_zh_patch_work\patch_project\backup\data\story\text\jpn\text_00_0-02.pac"),
    os.path.join(ROOT, r"_zh_patch_backup\data\story\text\jpn\text_00_0-02.pac"),
]
for p in paths:
    print(p, os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else None)
    if os.path.exists(p):
        raw = open(p, "rb").read()
        info = parse_fpac(raw)
        e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
        b = raw[e["offset"]:e["offset"]+e["size"]]
        s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
        for x in s.split("\x00"):
            if "桃生町" in x and len(x) < 40:
                print("  ", repr(x))
