# -*- coding: utf-8 -*-
"""Rebuild retail packs with nothing added: must come back byte identical."""
import os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_v7 as v7
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"
D = os.path.join(GAME, "_zh_patch_backup", REL)
out = os.path.join(HERE, "out", "selftest")
names = [os.path.splitext(x)[0] for x in sorted(os.listdir(D)) if x.endswith(".pac")][:24]
same = diff = 0
for nm in names:
    src = os.path.join(D, nm + ".pac")
    try:
        dst = v7.build(nm, src, out, verbose=False, force_chars=[])
    except SystemExit as e:
        print("SKIP", nm, e); continue
    a = open(src, "rb").read(); b = open(dst, "rb").read()
    if a == b: same += 1
    else:
        diff += 1
        print("DIFF %-20s %d vs %d" % (nm, len(a), len(b)))
print("identical=%d differing=%d" % (same, diff))
