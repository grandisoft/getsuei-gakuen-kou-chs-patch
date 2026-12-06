import os

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
needles = [b"10_1-01_01_001", "10_1-01_01_001".encode("utf-16le")]

hits = []
for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "data")):
    for fn in filenames:
        p = os.path.join(dirpath, fn)
        try:
            sz = os.path.getsize(p)
            if sz > 200 * 1024 * 1024:
                continue
            d = open(p, "rb").read()
        except Exception:
            continue
        for needle in needles:
            idx = d.find(needle)
            if idx >= 0:
                hits.append((os.path.relpath(p, ROOT), needle, idx, d[max(0,idx-64):idx+len(needle)+64]))
for rel, needle, idx, ctx in hits[:50]:
    print("=" * 70)
    print(rel, "needle", needle[:20], "at", idx)
    print(" ".join(f"{x:02x}" for x in ctx))
print("hits", len(hits))

p = os.path.join(ROOT, r"data\text\jpn\jpn_glyph.hip")
d = open(p, "rb").read()
print("=" * 70)
print("jpn_glyph.hip size", len(d))
print(" ".join(f"{x:02x}" for x in d[:192]))
