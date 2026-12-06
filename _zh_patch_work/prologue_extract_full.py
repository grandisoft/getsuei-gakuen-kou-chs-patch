import json
import os
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(ROOT, r"_zh_patch_work\patch_project")
ORIG = os.path.join(ROOT, r"_zh_patch_backup\data\story\text\jpn")
sys.path.insert(0, PROJ)
from patch_tools import parse_fpac

FILES = ["text_00_0-01.pac", "text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac"]


def parts(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    e = [x for x in info["entries"] if x["name"] == "string.atf"][0]
    b = raw[e["offset"]:e["offset"] + e["size"]]
    s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
    return s.split("\x00")


out = []
for fn in FILES:
    ps = parts(os.path.join(ORIG, fn))
    recs = []
    for i, p in enumerate(ps):
        if not p:
            continue
        # keep any part containing Japanese chars or meaningful text
        if any("\u3040" <= c <= "\u30ff" or "\u4e00" <= c <= "\u9fff" for c in p) or len(p.strip()) > 1:
            recs.append({"idx": i, "text": p})
    out.append({"file": fn, "records": recs})
    print(fn, "segments", len(recs), "of", len(ps))

json.dump(out, open(os.path.join(PROJ, "prologue_full.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
with open(os.path.join(PROJ, "prologue_full.txt"), "w", encoding="utf-8") as f:
    for fo in out:
        f.write("### " + fo["file"] + "\n")
        for r in fo["records"]:
            f.write(f'{r["idx"]:05d}\t{r["text"]}\n')
print("saved", os.path.join(PROJ, "prologue_full.txt"))
