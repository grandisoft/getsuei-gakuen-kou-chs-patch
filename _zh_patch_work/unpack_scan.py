import os
import re
import struct
import zlib

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
OUT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\extracted"
os.makedirs(OUT, exist_ok=True)

SAMPLES = [
    r"story\script\scr_00.pac",
    r"story\script\scr_10_1-01.pac",
    r"AE\title\UI_02_title.pac",
]

SJIS_TEXT = re.compile(rb"(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|\x20|\x21){4,}")

def parse_fpac(path):
    with open(path, "rb") as f:
        data = f.read()
    assert data[:4] == b"FPAC", path
    hdr_size, total, count = struct.unpack_from("<III", data, 4)
    entries = []
    for i in range(count):
        off = 0x20 + i * 0x30
        name = data[off:off + 0x28].split(b"\0", 1)[0].decode("ascii", "replace")
        size, crc = struct.unpack_from("<II", data, off + 0x28)
        entries.append((name, size, crc))
    blobs = []
    pos = hdr_size
    for name, size, crc in entries:
        blob = data[pos:pos + size]
        blobs.append((name, blob, crc))
        pos += size
    return hdr_size, total, entries, blobs

for rel in SAMPLES:
    p = os.path.join(ROOT, rel)
    hdr, total, entries, blobs = parse_fpac(p)
    print("=" * 90)
    print(rel, "hdr=", hex(hdr), "total=", total, "entries=", entries)
    for name, blob, crc in blobs:
        print("-" * 70)
        print(name, "len=", len(blob), "stored crc=", hex(crc), "zlib.crc32=", hex(zlib.crc32(blob) & 0xffffffff))
        print("head hex:", " ".join(f"{x:02x}" for x in blob[:64]))
        sjis_hits = [m.group() for m in SJIS_TEXT.finditer(blob)]
        print("shift-jis runs:", len(sjis_hits))
        for h in sjis_hits[:25]:
            try:
                print("   ", h.decode("cp932"))
            except Exception:
                print("   ", repr(h))
        outp = os.path.join(OUT, os.path.basename(rel) + "__" + name.replace("/", "_"))
        with open(outp, "wb") as f:
            f.write(blob)
        print("saved:", outp)

print("=" * 90)
p = os.path.join(ROOT, r"text\ivy_StringBank.lst")
raw = open(p, "rb").read().decode("cp932", errors="replace")
lines = raw.splitlines()
nonascii = [ln for ln in lines if any(ord(c) > 127 for c in ln)]
print("ivy_StringBank.lst lines:", len(lines), "non-ascii lines:", len(nonascii))
for ln in nonascii[:60]:
    print("   ", ln)
