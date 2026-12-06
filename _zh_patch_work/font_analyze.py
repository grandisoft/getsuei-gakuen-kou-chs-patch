import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
sys.path.insert(0, os.path.join(WORK, "patch_project"))
from patch_tools import parse_fpac

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"

pac = os.path.join(ROOT, r"story\text\jpn\text_10_1-01.pac")
raw = open(pac, "rb").read()
info = parse_fpac(raw)
blobs = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

hip = blobs["font.hip"]
abc = blobs["font.abc"]

# parse leading u32 table of hip
u32 = struct.unpack("<%dI" % (len(hip)//4), hip[:len(hip)//4*4])
print("font.hip size", len(hip))
print("first 20 u32:", [hex(x) for x in u32[:20]])

# print values as codepoints until they stop looking like plausible codepoints
vals = [x for x in u32[3:]]
print("u32 count", len(u32))
for i in range(0, min(len(vals), 400), 20):
    chunk = vals[i:i+20]
    print(f"{i+3:04d}:", " ".join(f"{x:04x}" for x in chunk), " ".join(chr(x) if 32 <= x < 0x3000 else "." for x in chunk))

# find where "HIP" appears, if any
for name, b in (("hip", hip), ("abc", abc)):
    for magic in (b"HIP", b" WSA", b"ATF"):
        idx = b.find(magic)
        print(name, magic, "at", idx)

# analyze abc: find " WSA" offset then u32 fields
i = abc.find(b" WSA")
print("abc WSA at", i)
a = struct.unpack("<%dI" % ((len(abc)-i)//4), abc[i:i+(len(abc)-i)//4*4])
print("abc after WSA first 24:", [hex(x) for x in a[:24]])

# Save blobs for external inspection
for name, b in blobs.items():
    out = os.path.join(WORK, "font_" + name.replace(".", "_"))
    open(out, "wb").write(b)
    print("saved", out)
