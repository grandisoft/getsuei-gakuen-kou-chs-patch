import json
import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
PROJ = os.path.join(WORK, "patch_project")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac

def charset_from_abc(d):
    best = None
    for base in range(0, 40):
        n = (len(d)-base)//2
        if n < 0x1000:
            continue
        u = struct.unpack_from("<%dH" % n, d, base)
        score = sum(1 for c in range(0x41, 0x5b) if u[c]) + sum(1 for c in range(0x61, 0x7b) if u[c])
        if best is None or score > best[0]:
            best = (score, u)
    return {c for c in range(min(len(best[1]), 0x10000)) if best[1][c]}

global_cs = charset_from_abc(open(os.path.join(ROOT, r"text\jpn\jpn_glyph.abc"), "rb").read())

mt = json.load(open(os.path.join(PROJ, "machine_translations.json"), encoding="utf-8"))
user = json.load(open(os.path.join(PROJ, "user_translations.json"), encoding="utf-8"))

print("mt entries", len(mt), "user entries", len(user))
print("keys identical:", set(mt) == set(user))

mt_chars = {ord(c) for c in "".join(mt.values()) if ord(c) > 0x7f}
user_chars = {ord(c) for c in "".join(user.values()) if ord(c) > 0x7f}
print("simplified chars:", len(mt_chars), "covered", len(mt_chars & global_cs))
print("kanji chars:", len(user_chars), "covered", len(user_chars & global_cs))

# verify installed file
p = os.path.join(ROOT, r"story\text\jpn\text_00_0-02.pac")
raw = open(p, "rb").read()
info = parse_fpac(raw)
e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
b = raw[e["offset"]:e["offset"]+e["size"]]
s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
zh = [x for x in s.split("\x00") if any("\u4e00" <= c <= "\u9fff" for c in x) and "桃生町" in x]
print("installed sample:")
for x in zh[:5]:
    print("  ", repr(x[:100]))
