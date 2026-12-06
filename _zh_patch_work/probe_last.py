# -*- coding: utf-8 -*-
"""What are the last glyphs of the atlas?  Compare with rendered candidates."""
import os, sys, struct
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "patch_project"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import build_baked as bb
import abcfile
from patch_tools import parse_fpac
GAME = os.path.dirname(HERE); REL = "data/story/text/jpn"

def blobs(p):
    raw = open(p, "rb").read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

names = ["text_00_0-02", "text_10_2-01", "text_10_1-09", "text_10_1-01"]
tiles = []
for nm in names:
    b = blobs(os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac"))
    img, p = bb.tga_decode(b["font.hip"])
    ah = img.shape[0]
    s = abcfile.split(b["font.abc"], ah)
    k = s["k"]
    for g in (k - 1, k - 2):
        x0, y0, x1, y1 = abcfile.rect(s["rects"], g)
        crop = img[y0:y1, x0:x1]
        tiles.append((np.array(Image.fromarray(crop).resize((crop.shape[1]*2, crop.shape[0]*2), Image.NEAREST)), "%s g%d" % (nm, g)))

font = ImageFont.truetype(bb.TTF, 40)
for ch in "～？。、":
    cell = Image.new("L", (80, 60), 0)
    ImageDraw.Draw(cell).text((40, 30), ch, font=font, fill=255, anchor="mm")
    tiles.append((np.asarray(cell), ch))

W = max(t[0].shape[1] for t in tiles) + 6
H = sum(t[0].shape[0] + 4 for t in tiles)
canvas = np.zeros((H, W), np.uint8)
y = 0
for arr, label in tiles:
    canvas[y:y + arr.shape[0], :arr.shape[1]] = arr
    y += arr.shape[0] + 4
Image.fromarray(canvas).save(os.path.join(HERE, "last_glyphs.png"))
print("saved", [(l, a.shape) for a, l in tiles])
