import sys, os, struct
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"
NAME = "text_00_0-02.pac"

def blobs(p):
    raw = open(p, 'rb').read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

o = blobs(G + "/_zh_patch_backup/data/story/text/jpn/" + NAME)
n = blobs("out/zh_installed/" + NAME)

for tag, b in (("orig", o), ("new", n)):
    f = bb.Font(b["font.abc"], b["font.hip"])
    tbl = f.table
    ref = np.zeros(f.count, bool)
    for g in np.unique(tbl):
        if g < f.count:
            ref[g] = True
    # validity of each record
    bad = []
    for g in range(f.count):
        if f.quad(g) is None:
            bad.append(g)
    badset = set(bad)
    ref_bad = sorted(set(int(g) for g in np.unique(tbl) if g < f.count and g in badset))
    zero_rec = [g for g in range(f.count) if f.abc[f.rs + g * 24:f.rs + g * 24 + 24] == b"\x00" * 24]
    print("== %s  count=%d n=%d" % (tag, f.count, f.n))
    print("   table max gid=%d  distinct referenced=%d  unreferenced gids=%d"
          % (int(tbl.max()), int(ref.sum()), int((~ref).sum())))
    print("   glyph 0 quad:", f.quad(0), " table[0]=%d table[32]=%d" % (tbl[0], tbl[32]))
    print("   invalid-quad records: %d   of which STILL referenced by table: %d"
          % (len(bad), len(ref_bad)))
    if ref_bad:
        cps = [int(cp) for cp in range(f.n) if int(tbl[cp]) in set(ref_bad)][:20]
        print("   sample cps pointing at invalid gid:", cps, "".join(chr(c) if 32 <= c < 0x10000 else "?" for c in cps))
    print("   all-zero records: %d" % len(zero_rec))
    print("   min/max gid referenced: %d / %d" % (min(int(g) for g in np.unique(tbl)), int(tbl.max())))
