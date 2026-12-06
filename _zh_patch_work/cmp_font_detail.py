import sys, os, struct, io, hashlib
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"
NAME = "text_00_0-02.pac"

def blobs(p):
    raw = open(p, 'rb').read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}, info

o, oi = blobs(G + "/_zh_patch_backup/data/story/text/jpn/" + NAME)
n, ni = blobs("out/zh_installed/" + NAME)

for tag, b in (("orig", o), ("new", n)):
    hip = b["font.hip"]; abc = b["font.abc"]
    p = bb.tga_parts(hip)
    print("=== %s  hip=%d abc=%d" % (tag, len(hip), len(abc)))
    print("   hdr18 : %s" % hip[:18].hex())
    print("   idlen=%d cmap=%d typ=%d first=%d length=%d esz=%d w=%d h=%d attr=0x%02x data_off=%d"
          % (p["idlen"], p["typ"], p["typ"], p["first"], p["length"], p["esz"], p["w"], p["h"], p["attr"], p["data_off"]))
    print("   pal_nz_alpha=%d / %d   tail26=%s" % (
        sum(1 for i in range(p["length"]) if p["pal"][i * 4 + 3]), p["length"], hip[-26:].hex()))
    print("   data_off..+16 : %s" % hip[p["data_off"]:p["data_off"] + 16].hex())
    he = bb.abc_head_end(abc)
    print("   abc hdr(%d): %s" % (he, abc[:he].hex()))
    print("   abc len-he=%d  mod24=%d  (len-he)/24=%s" % (len(abc) - he, (len(abc) - he) % 24, (len(abc) - he) / 24.0))

print()
print("hip identical:", o["font.hip"] == n["font.hip"])
print("abc identical:", o["font.abc"] == n["font.abc"])

# abc header diff
ho = bb.abc_head_end(o["font.abc"]); hn = bb.abc_head_end(n["font.abc"])
print("head_end orig=%d new=%d" % (ho, hn))
print("orig hdr:", o["font.abc"][:ho].hex())
print("new  hdr:", n["font.abc"][:hn].hex())

# table region compare
fo = bb.Font(o["font.abc"], o["font.hip"]); fn = bb.Font(n["font.abc"], n["font.hip"])
print("orig he=%d rs=%d count=%d n=%d atlas=%dx%d" % (fo.he, fo.rs, fo.count, fo.n, fo.aw, fo.ah))
print("new  he=%d rs=%d count=%d n=%d atlas=%dx%d" % (fn.he, fn.rs, fn.count, fn.n, fn.aw, fn.ah))
