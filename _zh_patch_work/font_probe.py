import os
import struct

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"

def hx(b, n=128, step=16):
    out = []
    for i in range(0, min(n, len(b)), step):
        chunk = b[i:i+step]
        out.append(f"{i:06x}: " + " ".join(f"{x:02x}" for x in chunk) + "  " + "".join(chr(x) if 32 <= x < 127 else "." for x in chunk))
    return "\n".join(out)

ttf = r"F:\Font\简中字体\澹雅明体A.ttf"
print("TTF exists:", os.path.exists(ttf), "size:", os.path.getsize(ttf) if os.path.exists(ttf) else None)
if os.path.exists(ttf):
    d = open(ttf, "rb").read(128)
    print(hx(d, 128))

print("\n=== jpn_glyph.hip ===")
p = os.path.join(ROOT, r"text\jpn\jpn_glyph.hip")
d = open(p, "rb").read()
print("size", len(d))
print(hx(d[:256], 256))
print("tail:", hx(d[-64:], 64))

print("\n=== jpn_glyph.abc ===")
p = os.path.join(ROOT, r"text\jpn\jpn_glyph.abc")
d = open(p, "rb").read()
print("size", len(d))
print(hx(d[:256], 256))

# font.hip/font.abc from a text pac
print("\n=== text pac embedded fonts ===")
import sys
sys.path.insert(0, os.path.join(WORK, "patch_project"))
from patch_tools import parse_fpac
pac = os.path.join(ROOT, r"story\text\jpn\text_10_1-01.pac")
raw = open(pac, "rb").read()
info = parse_fpac(raw)
for e in info["entries"]:
    b = raw[e["offset"]:e["offset"]+e["size"]]
    print("---", e["name"], e["size"])
    print(hx(b[:192], 192))
