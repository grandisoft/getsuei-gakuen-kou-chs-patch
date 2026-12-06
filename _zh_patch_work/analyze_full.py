# -*- coding: utf-8 -*-
import os, sys, glob, hashlib, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

files = sorted(glob.glob(os.path.join(HERE, "out", "zh_full", "*.pac")))
cat = {"TGA": [], "HIP": [], "same_as_retail": [], "different": []}
for p in files:
    nm = os.path.basename(p)
    b = blobs(p)
    hip = b.get("font.hip", b"")
    bp = os.path.join(BK, nm)
    if not os.path.exists(bp):
        cat["different"].append((nm, "no backup")); continue
    ob = blobs(bp)
    h = hashlib.md5(b["string.atf"]).hexdigest()
    h0 = hashlib.md5(ob["string.atf"]).hexdigest()
    kind = "HIP" if hip[:4] == b"HIP\x00" else "TGA"
    cat[kind].append(nm)
    cat["same_as_retail" if h == h0 else "different"].append(nm)

print("total=%d  TGA=%d  HIP=%d  atf-changed=%d  atf-same=%d"
      % (len(files), len(cat["TGA"]), len(cat["HIP"]),
         len(cat["different"]), len(cat["same_as_retail"])))
print("HIP packs:", " ".join(cat["HIP"]))
print("atf unchanged:", " ".join(x if isinstance(x, str) else x[0] for x in cat["same_as_retail"]))
# compare the 7 in zh_installed against zh_full
z7 = os.path.join(HERE, "out", "zh_installed")
for p in sorted(glob.glob(os.path.join(z7, "*.pac"))):
    nm = os.path.basename(p)
    q = os.path.join(HERE, "out", "zh_full", nm)
    if os.path.exists(q):
        a = hashlib.md5(blobs(p)["string.atf"]).hexdigest()
        b = hashlib.md5(blobs(q)["string.atf"]).hexdigest()
        if a != b:
            print("ATF DIFFERS (7-pack vs zip):", nm)
