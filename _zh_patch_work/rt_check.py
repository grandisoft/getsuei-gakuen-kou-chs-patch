# -*- coding: utf-8 -*-
"""Round trip: rebuild every retail pack without changing anything."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"]+e["size"]] for e in info["entries"]}

files = sorted(x for x in os.listdir(D) if x.endswith(".pac"))
bad = []; ok = 0; abc_same = 0; pac_same = 0; probs = []
for fn in files:
    raw, info, b = blobs(os.path.join(D, fn))
    ah = struct.unpack_from("<H", b["font.hip"], 14)[0]
    if not ah:
        bad.append(fn + "(ah0)")
        continue
    try:
        s = abcfile.split(b["font.abc"], ah)
    except ValueError:
        bad.append(fn); continue
    ok += 1
    same = abcfile.join(s["head"], s["table"], s["quads"], s["rects"], s["tail"]) == b["font.abc"]
    abc_same += same
    if not same: probs.append((fn, "abc"))
    order = [e["name"] for e in info["entries"]]
    pac = bb.rebuild_pac([(nm, b[nm]) for nm in order], raw[:info["header_size"]])
    pac_same += pac == raw
    if pac != raw: probs.append((fn, "pac %d->%d" % (len(raw), len(pac))))
print("packs=%d parsed=%d unparsed=%d" % (len(files), ok, len(bad)))
print("abc identical=%d  pac identical=%d" % (abc_same, pac_same))
if bad: print("unparsed:", bad[:12])
if probs: print("mismatch:", probs[:8])
