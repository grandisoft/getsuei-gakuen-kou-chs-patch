import os
import re

import struct
pac = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn\text_10_1-01.pac"
raw = open(pac, "rb").read()
hdr, total, count = struct.unpack_from("<III", raw, 4)
pos = hdr
blobs = {}
for i in range(count):
    off = 0x20 + i * 0x30
    name = raw[off:off+0x28].split(b"\0", 1)[0].decode("ascii", "replace")
    size, crc = struct.unpack_from("<II", raw, off+0x28)
    blobs[name] = raw[pos:pos+size]
    pos += size
d = blobs["string.atf"]
p = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\extracted\string.atf"
os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, "wb").write(d)
print("size", len(d))

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60\u0020-\u007e]")
for base in (0, 1):
    s = d[base:].decode("utf-16le", errors="ignore")
    runs = [m.group() for m in re.finditer(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]{3,}", s)]
    print("=" * 70, "base", base, "jp runs", len(runs))
    for r in runs[:60]:
        print("  ", r[:200])

# dump around found "そう"
for needle in ["そう", "英理", "御月", "あ", "です"]:
    b = needle.encode("utf-16le")
    start = 0
    while True:
        i = d.find(b, start)
        if i < 0:
            break
        print("needle", needle, "at", i)
        print("  ctx utf16:", d[max(0,i-40):i+80].decode("utf-16le", errors="replace"))
        print("  ctx hex:", " ".join(f"{x:02x}" for x in d[max(0,i-24):i+48]))
        start = i + 1

# save full decode at both alignments
for base in (0, 1):
    out = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\atf_decode_%d.txt" % base
    with open(out, "w", encoding="utf-8") as f:
        f.write(d[base:].decode("utf-16le", errors="replace"))
    print("saved", out)
