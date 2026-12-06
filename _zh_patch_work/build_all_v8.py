# -*- coding: utf-8 -*-
"""Build the palette-correct v8 font into every pack that actually has Chinese
dialogue.  Translation source priority: the hand-fixed 7-pack set first, then
the full 100-pack set extracted from the patch zip."""
import os
import sys
import glob
import hashlib
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_v8 as v8                          # noqa: E402
from patch_tools import parse_fpac             # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
ATF_FIXED = os.path.join(HERE, "out", "zh_installed")
ATF_FULL = os.path.join(HERE, "out", "zh_full")
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "zh_all_v8"))
LIMIT = int(os.environ.get("LIMIT", "0"))


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def atf_path(name):
    fixed = os.path.join(ATF_FIXED, name + ".pac")
    if os.path.exists(fixed):
        return fixed, "fixed"
    full = os.path.join(ATF_FULL, name + ".pac")
    if os.path.exists(full):
        return full, "zip"
    return None, "missing"


def main():
    todo = []
    for p in sorted(glob.glob(os.path.join(ATF_FULL, "*.pac"))):
        name = os.path.splitext(os.path.basename(p))[0]
        bp = os.path.join(BK, name + ".pac")
        if not os.path.exists(bp):
            continue
        src, origin = atf_path(name)
        if src is None:
            continue
        try:
            raw = open(bp, "rb").read()
            info = parse_fpac(raw)
            ob = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
            if hashlib.md5(blobs(src)["string.atf"]).digest() == \
                    hashlib.md5(ob["string.atf"]).digest():
                continue                       # no translation in this pack
            if ob.get("font.hip", b"")[:4] == b"HIP\x00":
                print("SKIP HIP %-22s (has translation, font unsupported)" % name)
                continue
        except Exception as e:
            print("SKIP ERR %-22s %s" % (name, e))
            continue
        todo.append((name, src, origin))

    if LIMIT:
        todo = todo[:LIMIT]
    print("build %d packs into %s" % (len(todo), OUT))
    good, bad = [], []
    for i, (name, src, origin) in enumerate(todo, 1):
        try:
            dst = v8.build(name, src, OUT, verbose=False)
            good.append(name)
            print("[%3d/%3d] OK   %-22s src=%s" % (i, len(todo), name, origin), flush=True)
        except BaseException as e:
            bad.append((name, str(e)))
            print("[%3d/%3d] FAIL %-22s %s: %s"
                  % (i, len(todo), name, type(e).__name__, e), flush=True)
    print("DONE good=%d bad=%d" % (len(good), len(bad)))
    for name, err in bad:
        print("  %s: %s" % (name, err))


if __name__ == "__main__":
    main()
