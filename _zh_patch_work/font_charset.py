import os
import struct
import json

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"

# ABC: find the u16 table that maps char code -> glyph index.
# Heuristic: scan every alignment for the longest run where u16[i] maps
# ASCII printable chars to small consecutive glyph indices.

def load_abc_charset(path):
    d = open(path, "rb").read()
    best = None
    for base in range(0, 40):
        n = (len(d) - base) // 2
        if n < 0x1000:
            continue
        u = struct.unpack_from("<%dH" % n, d, base)
        # score: how many ASCII letters map to nonzero distinct values
        score = sum(1 for c in range(0x41, 0x5b) if u[c] != 0)
        score += sum(1 for c in range(0x61, 0x7b) if u[c] != 0)
        if best is None or score > best[0]:
            best = (score, base, u)
    score, base, u = best
    charset = {c for c in range(min(len(u), 0x10000)) if u[c] != 0}
    return charset, base, score, len(u)

for label, path in [
    ("global", os.path.join(ROOT, r"text\jpn\jpn_glyph.abc")),
    ("scene", os.path.join(WORK, "font_font_abc")),
]:
    cs, base, score, n = load_abc_charset(path)
    print("=" * 60)
    print(label, "base", base, "score", score, "table len", n, "chars", len(cs))
    kana = {c for c in cs if 0x3040 <= c <= 0x30ff}
    kanji = {c for c in cs if 0x4e00 <= c <= 0x9fff}
    print("kana", len(kana), "kanji", len(kanji))
    print("kanji sample:", "".join(chr(c) for c in sorted(kanji)[:80]))
    if label == "global":
        json.dump(sorted(cs), open(os.path.join(WORK, "font_charset.json"), "w"), ensure_ascii=False)

# Count characters used in our translations that are missing from global font
tr = json.load(open(os.path.join(WORK, "patch_project", "machine_translations.json"), encoding="utf-8"))
terms_path = os.path.join(WORK, "patch_project", "terms.py")
missing = {}
for src, dst in tr.items():
    for ch in dst:
        cp = ord(ch)
        if cp < 0x80:
            continue
        if cp not in cs:
            missing[ch] = missing.get(ch, 0) + 1
print("=" * 60)
print("missing chars in translations:", len(missing))
print("top missing:", sorted(missing.items(), key=lambda x: -x[1])[:60])
json.dump(missing, open(os.path.join(WORK, "font_missing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
