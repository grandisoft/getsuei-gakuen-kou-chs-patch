# -*- coding: utf-8 -*-
"""Bake Chinese glyphs into a scene font inside a text_*.pac, keeping byte size identical.

Approach: every scene ships a font containing only the glyphs its script needs.
After translation the set of needed characters changes, so we repaint glyph slots
that are no longer referenced and point the table at them.  Nothing changes size,
so the FPAC offsets and checksums stay valid.
"""
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
sys.path.insert(0, HERE)
from patch_tools import parse_fpac  # noqa: E402

REC = 24
ROW_H = 50.0
TTF = r"F:\Font\简中字体\澹雅明体A.ttf"


# ---------------------------------------------------------------- TGA helpers
def tga_parts(blob):
    idlen, cmap, typ = blob[0], blob[1], blob[2]
    first, length, esz = struct.unpack("<HHB", blob[3:8])
    x0, y0, w, h = struct.unpack("<HHHH", blob[8:16])
    depth, attr = blob[16], blob[17]
    off = 18 + idlen
    pal = blob[off:off + length * esz // 8]
    off += length * esz // 8
    return dict(idlen=idlen, typ=typ, w=w, h=h, depth=depth, attr=attr,
                pal=pal, first=first, length=length, esz=esz, data_off=off)


def tga_decode(blob):
    p = tga_parts(blob)
    w, h, off = p["w"], p["h"], p["data_off"]
    idx = np.zeros(w * h, dtype=np.uint8)
    n = 0
    while n < w * h and off < len(blob):
        pkt = blob[off]
        off += 1
        c = (pkt & 0x7F) + 1
        if pkt & 0x80:
            idx[n:n + c] = blob[off]
            off += 1
        else:
            idx[n:n + c] = np.frombuffer(blob[off:off + c], dtype=np.uint8)
            off += c
        n += c
    img = idx[:w * h].reshape(h, w)
    if not (p["attr"] & 0x20):
        img = img[::-1]
    return img, p


def tga_encode(img, p):
    """RLE encode; returns header+palette+pixels with the same header bytes."""
    h, w = img.shape
    flat = img.ravel()
    out = bytearray()
    i = 0
    n = len(flat)
    while i < n:
        run = 1
        while i + run < n and flat[i + run] == flat[i] and run < 128:
            run += 1
        if run >= 2:
            out += bytes((0x80 | (run - 1), flat[i]))
            i += run
        else:
            j = i
            while j + 1 < n and flat[j + 1] != flat[j] and (j - i) < 127:
                j += 1
            cnt = j - i + 1
            out += bytes((cnt - 1,))
            out += flat[i:i + cnt].tobytes()
            i += cnt
    return out


# ---------------------------------------------------------------- font model
class SceneFont:
    def __init__(self, abc, hip):
        self.abc = abc
        self.img, self.p = tga_decode(hip)
        self.ah, self.aw = self.img.shape
        self.rs = self._find_records(34)
        self.base = 34
        self._load_table()

    def _load_table(self):
        n = (self.rs - self.base) // 2
        self.n = n
        self.table = np.frombuffer(self.abc[self.base:self.base + 2 * n], dtype=np.uint16).copy()
        self.count = (len(self.abc) - self.rs) // REC

    def _f32(self, o):
        return struct.unpack("<f", self.abc[o:o + 4])[0]

    def _valid(self, o, target):
        if o + 16 > len(self.abc):
            return False
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return False
        return abs((y1 - y0) - target) < 0.004

    def _find_records(self, base):
        target = ROW_H / self.ah
        best = (0, 0)
        for o in range(base + 2, len(self.abc) - REC, 2):
            g = 0
            p = o
            while self._valid(p, target):
                g += 1
                p += REC
            if g > best[0]:
                best = (g, o)
        return best[1]

    def quad(self, g):
        o = self.rs + g * REC
        if o + 16 > len(self.abc):
            return None
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        return (x0, y0, x1, y1)

    def rect(self, g):
        q = self.quad(g)
        if not q:
            return None
        x0, y0, x1, y1 = q
        return (int(round(x0 * self.aw)), int(round(y0 * self.ah)),
                int(round(x1 * self.aw)), int(round(y1 * self.ah)))

    def calibrate(self, chars):
        """Pick the table base that makes the scene's own text map injectively."""
        best = None
        for base in range(24, 48, 2):
            n = (self.rs - base) // 2
            if n <= 0:
                continue
            t = np.frombuffer(self.abc[base:base + 2 * n], dtype=np.uint16)
            gids = [int(t[ord(c)]) if ord(c) < n else -1 for c in chars]
            zero = sum(1 for g in gids if g == 0)
            uniq = len(set(gids))
            score = uniq - zero
            if best is None or score > best[0]:
                best = (score, base)
        self.base = best[1]
        self._load_table()
        return self.base


def pack_rle_fixed(payload, target_len, header):
    if len(payload) > target_len:
        return None
    return header + payload + bytes(target_len - len(payload))


def main():
    pac = sys.argv[1] if len(sys.argv) > 1 else None
    if not pac:
        print("usage: bake_font.py <pac>")
        return
    raw = open(pac, "rb").read()
    info = parse_fpac(raw)
    ent = {e["name"]: e for e in info["entries"]}
    abc = raw[ent["font.abc"]["offset"]:ent["font.abc"]["offset"] + ent["font.abc"]["size"]]
    hip = raw[ent["font.hip"]["offset"]:ent["font.hip"]["offset"] + ent["font.hip"]["size"]]
    f = SceneFont(abc, hip)
    print("pac", os.path.basename(pac), "atlas", f.aw, f.ah, "table", f.n, "glyphs", f.count, "rs", f.rs)


if __name__ == "__main__":
    main()
