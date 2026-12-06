# -*- coding: utf-8 -*-
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

def find_pool(blob):
    """First even offset whose 1 KB window decodes to mostly readable text."""
    good = set("。、，！？「」『』…ー・～")
    best = None
    for off in range(0, min(len(blob) - 1024, 40000), 2):
        seg = blob[off:off + 1024].decode("utf-16le", "replace")
        n = len(seg)
        ok = sum(1 for c in seg if (0x3040 <= ord(c) <= 0x30ff) or (0x4e00 <= ord(c) <= 0x9fff)
                 or (0x20 <= ord(c) <= 0x7e) or c in good or c in "\r\n")
        if ok / n > 0.95:
            best = off
            break
    return best

for nm in ("text_00_0-02","text_10_1-01","text_00_0-03"):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))["string.atf"]
    p = find_pool(o)
    print("== %s len=%d pool=%s  head16=%s" % (nm, len(o), p, struct.unpack_from("<16I", o, 0)))
    if p:
        txt = o[p:].decode("utf-16le", "replace")
        parts = [s for s in txt.split("\x00")]
        print("   strings=%d chars=%d unique=%d" % (len(parts), len(txt), len(set(txt))))
        print("   first:", repr(parts[0][:40]))
        print("   last :", repr(parts[-1][:40]))
