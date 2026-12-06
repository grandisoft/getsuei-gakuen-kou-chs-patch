# -*- coding: utf-8 -*-
"""Composite real dialogue lines with the pack's palette, over dark and light
backgrounds, so the actual on-screen colours can be judged."""
import os
import sys
import struct

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_baked as bb          # noqa: E402
import abcfile                    # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "v8"))
SCALE = int(os.environ.get("SCALE", "2"))


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def pool(atf):
    a, b = struct.unpack_from("<II", atf, 48)
    return atf[a + b:]


def palette_rgba(p):
    pal = np.frombuffer(p["pal"], dtype=np.uint8).reshape(-1, 4).astype(np.float32)
    return pal[:, [2, 1, 0, 3]] / 255.0          # B G R A -> R G B A


def sheet(nm, count=6, width=760):
    o = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    n = blobs(os.path.join(OUT, nm + ".pac"))
    img, p = bb.tga_decode(n["font.hip"])
    pal = palette_rgba(p)
    ah, aw = img.shape
    he, rs, k, nc = abcfile.parse(n["font.abc"], ah)
    table = struct.unpack_from("<%dH" % nc, n["font.abc"], he)
    rect = [struct.unpack_from("<4i", n["font.abc"], rs + k * 24 + g * 32) for g in range(k)]

    opa = pool(o["string.atf"]).decode("utf-16le", "replace").split("\x00")
    zp = pool(n["string.atf"]).decode("utf-16le", "replace").split("\x00")
    sel = [i for i, s in enumerate(opa) if len(s) > 3 and is_clean_japanese(s)][:count]

    rows = []
    for i in sel:
        parts = []
        for ch in zp[i].replace("\r\n", ""):
            cp = ord(ch)
            g = table[cp] if cp < nc else None
            if g is None or g >= k or g == 0:
                parts.append(np.zeros((49, 14, 4), np.float32))
                continue
            x0, x1, y0, y1 = rect[g]
            if x1 <= x0 or y1 <= y0:
                continue
            parts.append(pal[img[y0:y1, x0:x1]])
        rows.append(parts)

    h = 60 * SCALE
    out = []
    for bgv in (18, 210):
        H = h * len(rows)
        canvas = np.full((H, width * SCALE, 3), bgv / 255.0, np.float32)
        for r, parts in enumerate(rows):
            x = 4 * SCALE
            for pa in parts:
                if x >= canvas.shape[1]:
                    break
                ph, pw = pa.shape[:2]
                if ph > h - 4:
                    pa = pa[:h - 4]
                a = pa[..., 3:4]
                sub = pa[..., :3] * a + canvas[r * h + 4:r * h + 4 + ph, x:x + pw] * (1 - a)
                canvas[r * h + 4:r * h + 4 + ph, x:x + pw] = sub
                x += pw
        out.append(canvas)
    canvas = np.concatenate(out, axis=0)
    im = Image.fromarray((np.clip(canvas, 0, 1) * 255).astype(np.uint8))
    im = im.resize((im.width * SCALE, im.height * SCALE), Image.LANCZOS)
    dst = os.path.join(HERE, "v8_%s.png" % nm.replace("/", "_"))
    im.save(dst)
    return dst


for nm in (sys.argv[1:] or ["text_00_0-02"]):
    print(sheet(nm))
