# -*- coding: utf-8 -*-
"""Diagnostic build: keep the pristine font, swap in the Chinese string.atf.

Everything that can make the engine reject a font (reordered atlas, new glyph
records, bigger hip) is out of the picture.  Chinese characters that already
exist in the Japanese font will show up; the ones we would have baked stay
blank.  That splits "the text never reaches the renderer" from "our font build
is wrong".
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
import build_baked as bb          # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
PKGS = ["text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac",
        "text_10_1-01.pac", "text_10_1-02.pac", "text_10_1-04.pac",
        "text_10_1-08.pac"]
BAK = os.path.join(HERE, "out", "zh_installed")


def main():
    os.makedirs(BAK, exist_ok=True)
    for name in PKGS:
        ori = os.path.join(GAME, "_zh_patch_backup", REL, name)
        cur = os.path.join(GAME, REL, name)
        raw = open(ori, "rb").read()
        info = parse_fpac(raw)
        blobs = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                 for e in info["entries"]}
        order = [e["name"] for e in info["entries"]]

        cur_raw = open(cur, "rb").read()
        ci = parse_fpac(cur_raw)
        cb = {e["name"]: cur_raw[e["offset"]:e["offset"] + e["size"]]
              for e in ci["entries"]}
        if len(cb["string.atf"]) != len(blobs["string.atf"]):
            print("!! atf size mismatch", name)
            continue

        # stash the working Chinese build so it can be restored in one click
        open(os.path.join(BAK, name), "wb").write(cur_raw)

        blobs["string.atf"] = cb["string.atf"]
        out = bb.rebuild_pac([(n, blobs[n]) for n in order], raw)
        open(cur, "wb").write(out)
        print("%-20s orig font + zh text  (%d bytes)" % (name, len(out)))


if __name__ == "__main__":
    main()
