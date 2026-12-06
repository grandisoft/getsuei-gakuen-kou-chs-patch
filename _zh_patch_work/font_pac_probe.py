import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
sys.path.insert(0, os.path.join(WORK, "patch_project"))
from patch_tools import parse_fpac

p = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\cmn\font.pac"
raw = open(p, "rb").read()
print("size", len(raw), "magic", raw[:4])
info = parse_fpac(raw)
print(info)
for e in info["entries"]:
    b = raw[e["offset"]:e["offset"]+e["size"]]
    print("---", e["name"], e["size"])
    print(" ".join(f"{x:02x}" for x in b[:96]))
    out = os.path.join(WORK, "cmn_" + e["name"])
    open(out, "wb").write(b)
    print("saved", out)
