# -*- coding: utf-8 -*-
"""Diagnostic build: map EVERY displayed character to one known-good original glyph.

If the dialogue then shows the same character repeated for every position, the
character table we write IS what the engine reads, and the missing glyphs are
purely about gid range / record acceptance.

If the dialogue still shows the old "half blank" pattern, the engine never reads
our table at all.
"""
import os
import sys
import struct

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_baked as bb
from patch_tools import parse_fpac, is_clean_japanese

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
REC = bb.REC
NAMES = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
         "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def blobs(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}, [e["name"] for e in info["entries"]]


def run(name, target_cp="\u6843"):
    raw, info, b, order = blobs(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    cur = os.path.join(HERE, "out", "append", name + ".pac")
    _, _, cb, _ = blobs(cur)

    f = bb.Font(b["font.abc"], b["font.hip"])
    # pick a glyph that definitely exists and has visible pixels
    g_target = 0
    best = 0
    for g in f._refs():
        r = f._rect(g)
        if not r:
            continue
        sub = f.img[r[1]:r[3], r[0]:r[2]]
        ink = int((sub > 0).sum())
        if ink > best:
            best = ink
            g_target = g
    if not g_target:
        raise SystemExit("%s: no usable glyph" % name)

    abc = bytearray(b["font.abc"])
    table = bytearray(abc[f.he:f.rs])

    op = b["string.atf"].decode("utf-16le", "replace").split("\x00")
    zp = cb["string.atf"].decode("utf-16le", "replace").split("\x00")
    shown = [k for k, s in enumerate(op) if len(s) > 1 and is_clean_japanese(s)]
    chars = set("".join(zp[k] for k in shown)) - set("\r\n")

    n = 0
    for c in chars:
        cp = ord(c)
        if cp <= 0x20 or cp >= f.n:
            continue
        struct.pack_into("<H", table, cp * 2, g_target)
        n += 1

    abc[f.he:f.rs] = table
    out_b = dict(b)
    out_b["font.abc"] = bytes(abc)
    out_b["font.hip"] = b["font.hip"]          # pristine atlas, untouched
    out_b["string.atf"] = cb["string.atf"]      # Chinese text
    out = bb.rebuild_pac([(k, out_b[k]) for k in order], raw)
    dst = os.path.join(HERE, "out", "diag", name + ".pac")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "wb").write(out)
    print("%-18s mapped %d chars -> gid %d (%s)   %d bytes"
          % (name, n, g_target, target_cp, len(out)))


if __name__ == "__main__":
    for nm in (sys.argv[1:] or NAMES):
        run(nm.replace(".pac", ""))
