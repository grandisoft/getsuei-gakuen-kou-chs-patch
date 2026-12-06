import json
import os
import struct
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
sys.path.insert(0, os.path.join(WORK, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese
from opencc import OpenCC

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

pac = os.path.join(ROOT, r"story\text\jpn\text_00_0-02.pac")
raw = open(pac, "rb").read()
info = parse_fpac(raw)
blobs = {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}
scene_cs = charset_from_abc(blobs["font.abc"])

corpus = json.load(open(os.path.join(WORK, "corpus", "all_japanese.json"), encoding="utf-8"))
scene_records = [f for f in corpus if f["file"] == "text_00_0-02.pac"][0]["records"]
jp_text = "\n".join(r["text"] for r in scene_records if is_clean_japanese(r["text"]))
jp_chars = {ord(c) for c in jp_text if ord(c) > 0x7f}
print("Japanese dialogue chars:", len(jp_chars))
print("  covered by scene font:", len(jp_chars & scene_cs), "/", len(jp_chars))
print("  covered by global font:", len(jp_chars & global_cs), "/", len(jp_chars))

tr = json.load(open(os.path.join(WORK, "patch_project", "machine_translations.json"), encoding="utf-8"))
zh_text = "\n".join(tr.values())
zh_chars = {ord(c) for c in zh_text if ord(c) > 0x7f}
print("Chinese translation chars:", len(zh_chars))
print("  covered by global font:", len(zh_chars & global_cs), "/", len(zh_chars))

cc_s2t = OpenCC("s2t")
cc_t2jp = OpenCC("t2jp")
converted = {k: cc_t2jp.convert(cc_s2t.convert(v)) for k, v in tr.items()}
conv_chars = {ord(c) for c in "\n".join(converted.values()) if ord(c) > 0x7f}
print("Converted-to-Japanese-kanji chars:", len(conv_chars))
print("  covered by global font:", len(conv_chars & global_cs), "/", len(conv_chars))

print("samples:")
for k in list(tr)[:12]:
    print("  ", tr[k], "=>", converted[k])
