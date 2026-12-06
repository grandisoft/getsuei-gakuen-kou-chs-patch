# -*- coding: utf-8 -*-
import os, sys, json, glob, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese

def load(p):
    return json.load(open(p, encoding="utf-8"))

tm = load("tm.json")
mt = load("patch_project/machine_translations.json")
batches = {}
for p in sorted(glob.glob("batches/*.json")):
    batches[os.path.basename(p)] = load(p)
corpus = load("corpus/all_japanese.json")
print("tm=%d machine=%d batches=%d" % (len(tm), len(mt), sum(len(v) for v in batches.values())))
for k, v in batches.items(): print("  %-24s %d" % (k, len(v)))
print("corpus files=%d" % len(corpus))
total = sum(len(f["records"]) for f in corpus)
chars = sum(len(r["text"]) for f in corpus for r in f["records"])
print("corpus records=%d chars=%d" % (total, chars))

# how many records have a translation available
alltr = {}
for d in (batches.values().__iter__(),):
    pass
for v in batches.values(): alltr.update(v)
alltr.update(tm)
uniq = set()
for f in corpus:
    for r in f["records"]: uniq.add(r["text"])
print("unique strings=%d" % len(uniq))
print("covered by tm/batches=%d (%.1f%% of unique)" %
      (sum(1 for s in uniq if s in alltr), 100.0*sum(1 for s in uniq if s in alltr)/max(1,len(uniq))))
# currently installed packs: how many strings still look Japanese
G = os.path.dirname(HERE)
D = os.path.join(G, "data/story/text/jpn")
zh = 0; jp = 0
for p in glob.glob(os.path.join(D, "*.pac")):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    for e in info["entries"]:
        if e["name"] != "string.atf": continue
        atf = raw[e["offset"]:e["offset"]+e["size"]]
        a,b = struct.unpack_from("<II", atf, 48)
        txt = atf[a+b:].decode("utf-16le", "replace")
        for s in txt.split("\x00"):
            if not is_clean_japanese(s): continue
            if any("\u3040" <= c <= "\u30ff" for c in s): jp += 1
            elif any("\u4e00" <= c <= "\u9fff" for c in s): zh += 1
print("installed dialogue slots: japanese=%d chinese=%d" % (jp, zh))
