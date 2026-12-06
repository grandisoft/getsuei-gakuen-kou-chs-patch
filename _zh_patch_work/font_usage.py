import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
sys.path.insert(0, os.path.join(WORK, "patch_project"))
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
            best = (score, base, u)
    _, _, u = best
    return {c for c in range(min(len(u), 0x10000)) if u[c]}

# scene text file
pac = os.path.join(ROOT, r"story\text\jpn\text_00_0-02.pac")
raw = open(pac, "rb").read()
info = parse_fpac(raw)
blobs = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
scene_cs = charset_from_abc(blobs["font.abc"])
atf = blobs["string.atf"].decode("utf-16le", errors="replace")
text_chars = {ord(c) for c in atf if ord(c) > 0x20}

global_cs = charset_from_abc(open(os.path.join(ROOT, r"text\jpn\jpn_glyph.abc"), "rb").read())

print("scene abc chars:", len(scene_cs))
print("text chars:", len(text_chars))
print("scene covers text:", len(text_chars & scene_cs), "/", len(text_chars))
print("global covers text:", len(text_chars & global_cs), "/", len(text_chars))
print("scene kanji:", len({c for c in scene_cs if 0x4e00 <= c <= 0x9fff}))
print("global kanji:", len({c for c in global_cs if 0x4e00 <= c <= 0x9fff}))

missing_in_global = sorted(c for c in text_chars if c not in global_cs)
print("text chars missing in global:", len(missing_in_global))
print("sample:", "".join(chr(c) for c in missing_in_global[:60]))
