import os
import re
import struct
import json

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
TEXTDIR = os.path.join(ROOT, r"story\text\jpn")
OUT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\corpus"
os.makedirs(OUT, exist_ok=True)

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")

def parse_fpac(path):
    data = open(path, "rb").read()
    if data[:4] != b"FPAC":
        return None
    hdr, total, count = struct.unpack_from("<III", data, 4)
    entries = []
    pos = hdr
    for i in range(count):
        off = 0x20 + i * 0x30
        name = data[off:off+0x28].split(b"\0", 1)[0].decode("ascii", "replace")
        size, crc = struct.unpack_from("<II", data, off+0x28)
        entries.append((name, size, crc, pos))
        pos += size
    return data, entries

all_records = []
stats = []
for fn in sorted(os.listdir(TEXTDIR)):
    if not fn.lower().endswith(".pac"):
        continue
    p = os.path.join(TEXTDIR, fn)
    parsed = parse_fpac(p)
    if not parsed:
        continue
    data, entries = parsed
    atf = None
    for name, size, crc, pos in entries:
        if name.lower() == "string.atf":
            atf = data[pos:pos+size]
            break
    if atf is None:
        continue
    s = atf.decode("utf-16le", errors="replace")
    # Split strings by UTF-16 NUL. Keep original byte-equivalent text in Python str.
    parts = s.split("\x00")
    recs = []
    for i, part in enumerate(parts):
        if JP.search(part):
            clean = part.strip("\ufeff")
            if clean.strip():
                recs.append({"id": i, "text": clean})
    all_records.append({"file": fn, "records": recs})
    stats.append((fn, len(atf), len(parts), len(recs), sum(len(r["text"]) for r in recs)))

with open(os.path.join(OUT, "all_japanese.json"), "w", encoding="utf-8") as f:
    json.dump(all_records, f, ensure_ascii=False, indent=1)

print("files:", len(stats))
print("total entries:", sum(x[2] for x in stats))
print("total japanese strings:", sum(x[3] for x in stats))
print("total japanese chars:", sum(x[4] for x in stats))
print("top files by strings:")
for row in sorted(stats, key=lambda x: -x[3])[:20]:
    print("  ", row)

# write a compact readable corpus
with open(os.path.join(OUT, "all_japanese.txt"), "w", encoding="utf-8") as f:
    for fileobj in all_records:
        f.write("### " + fileobj["file"] + "\n")
        for r in fileobj["records"]:
            f.write(f'{r["id"]:05d}\t{r["text"]}\n')
print("saved corpus")
