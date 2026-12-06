import os
import re
import struct

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
REL = r"story\text\jpn\text_10_1-01.pac"
p = os.path.join(ROOT, REL)

def parse_fpac(path):
    data = open(path, "rb").read()
    assert data[:4] == b"FPAC"
    hdr, total, count = struct.unpack_from("<III", data, 4)
    entries = []
    for i in range(count):
        off = 0x20 + i * 0x30
        name = data[off:off+0x28].split(b"\0", 1)[0].decode("ascii", "replace")
        size, crc = struct.unpack_from("<II", data, off+0x28)
        entries.append((name, size, crc))
    out = []
    pos = hdr
    for name, size, crc in entries:
        out.append((name, data[pos:pos+size], crc))
        pos += size
    return hdr, total, entries, out

hdr, total, entries, blobs = parse_fpac(p)
print("hdr", hex(hdr), "total", total, "entries", entries)

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]")
for name, blob, crc in blobs:
    print("=" * 80)
    print(name, "size", len(blob))
    print("head:", " ".join(f"{x:02x}" for x in blob[:256]))
    s = blob.decode("utf-16le", errors="ignore")
    runs = [m.group() for m in re.finditer(r"[\u3040-\u30ff\u4e00-\u9fff\u3000-\u303f\uff01-\uff60]{2,}", s)]
    print("utf16 jp runs:", len(runs))
    for r in runs[:80]:
        print("  ", r[:200])

    # Also try to locate UTF-16LE text by scanning for BOM-like or known phrase
    for needle in ["御月", "英理", "うん", "そう"]:
        b = needle.encode("utf-16le")
        idx = blob.find(b)
        print("needle", needle, "at", idx)
