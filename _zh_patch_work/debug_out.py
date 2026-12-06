import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
PROJ = os.path.join(WORK, "patch_project")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac

for label, p in [
    ("out", os.path.join(PROJ, "out", "data", "story", "text", "jpn", "text_00_0-02.pac")),
    ("installed", r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn\text_00_0-02.pac"),
]:
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = raw[e["offset"]:e["offset"]+e["size"]]
    s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
    print("=" * 60, label, os.path.getsize(p))
    for x in s.split("\x00"):
        if "桃生町" in x or "笼罩" in x or "籠罩" in x:
            print("  ", repr(x[:120]))
