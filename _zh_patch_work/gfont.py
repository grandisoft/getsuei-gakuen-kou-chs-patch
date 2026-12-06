# -*- coding: utf-8 -*-
"""Getsuei Gakuen bitmap font (abc/hip) reader and baker.

Layout of a .abc file:
    header (variable, glyph table bytes start at 34)
    table  : u16[N]   codepoint-4 -> glyph id
    records: 24 bytes per glyph, four float32 normalised quad coords (x0,y0,x1,y1)

The atlas (.hip) is a TGA, either raw or wrapped in a "HIP\\0" container.
Glyphs are baked as lines of proportional text, 50px row pitch.
"""
import struct
import io

from PIL import Image

ROW_H = 50.0
TABLE_BASE = 34
REC = 24


def _tga_from_hip(blob):
    """Return raw TGA bytes from a .hip file (raw or HIP container)."""
    if blob[:4] != b"HIP\x00":
        return blob
    # container: magic, count, then entries (offset,size,name?) - locate TGA by magic byte 0x00/0x02 + cmap type
    best = None
    for off in range(4, min(len(blob) - 18, 4096), 4):
        typ = blob[off + 2]
        if typ in (1, 2, 3, 9, 10, 11):
            w, h = struct.unpack("<HH", blob[off + 12:off + 16])
            if w and h and w <= 4096 and h <= 8192:
                best = off
                break
    if best is None:
        raise ValueError("no TGA found inside HIP container")
    return blob[best:]


def decode_tga(blob):
    blob = _tga_from_hip(blob)
    idlen, cmap, typ = blob[0], blob[1], blob[2]
    first, length, esz = struct.unpack("<HHB", blob[3:8])
    x0, y0, w, h = struct.unpack("<HHHH", blob[8:16])
    depth, attr = blob[16], blob[17]
    off = 18 + idlen
    pal_bytes = blob[off:off + length * esz // 8]
    off += length * esz // 8
    if depth == 8:
        pix = bytearray()
        need = w * h
        if typ in (1, 9):
            while len(pix) < need and off < len(blob):
                pkt = blob[off]
                off += 1
                c = (pkt & 0x7F) + 1
                if pkt & 0x80:
                    pix += blob[off:off + 1] * c
                    off += 1
                else:
                    pix += blob[off:off + c]
                    off += c
        else:
            pix = bytearray(blob[off:off + need])
        rgb = bytearray()
        step = max(esz // 8, 3)
        for k in range(length):
            b, g, r = pal_bytes[k * step:k * step + 3]
            rgb += bytes((r, g, b))
        img = Image.frombytes("P", (w, h), bytes(pix[:need]))
        img.putpalette(bytes(rgb) + bytes(768 - len(rgb)))
        img = img.convert("L")
    elif depth == 32:
        img = Image.frombytes("RGBA", (w, h), blob[off:off + w * h * 4]).convert("L")
    else:
        raise ValueError("unsupported TGA depth %d" % depth)
    if not (attr & 0x20):
        img = img.transpose(Image.FLIP_TOP_BOTTOM)
    return img, (w, h)


class GameFont:
    def __init__(self, abc, hip):
        self.abc = abc
        self.img, (self.aw, self.ah) = decode_tga(hip)
        self.rs = self._find_records()
        self.n = (self.rs - TABLE_BASE) // 2
        self.table = struct.unpack("<%dH" % self.n, abc[TABLE_BASE:TABLE_BASE + 2 * self.n])
        self.count = (len(abc) - self.rs) // REC

    def _f32(self, o):
        return struct.unpack("<f", self.abc[o:o + 4])[0]

    def _quad(self, g):
        o = self.rs + g * REC
        if o + 16 > len(self.abc):
            return None
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        if abs((y1 - y0) * self.ah - ROW_H) > 8:
            return None
        return (x0, y0, x1, y1)

    def _find_records(self):
        target = ROW_H / self.ah
        best = (0, 0)
        lo = max(TABLE_BASE + 2, len(self.abc) - REC * 4000)
        for o in range(lo, len(self.abc) - REC, 2):
            g = 0
            p = o
            while True:
                q = self._quad_at(p, target)
                if not q:
                    break
                g += 1
                p += REC
            if g > best[0]:
                best = (g, o)
        return best[1]

    def _quad_at(self, o, target):
        if o + 16 > len(self.abc):
            return None
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        if abs((y1 - y0) - target) > 0.004:
            return None
        return True

    def gid(self, ch):
        cp = ord(ch)
        if cp < self.n:
            return self.table[cp]
        return 0

    def crop(self, g):
        q = self._quad(g)
        if not q:
            return None
        x0, y0, x1, y1 = q
        box = (int(x0 * self.aw), int(y0 * self.ah), int(x1 * self.aw), int(y1 * self.ah))
        if box[2] - box[0] < 1 or box[3] - box[1] < 1:
            return None
        return self.img.crop(box)

    def compose(self, text, gap=2):
        pieces = [self.crop(self.gid(c)) for c in text]
        wsum = sum((p.width if p else 16) + gap for p in pieces)
        out = Image.new("L", (max(wsum, 8), int(ROW_H) + 6), 0)
        x = gap
        for p in pieces:
            if p:
                out.paste(p, (x, 2))
                x += p.width + gap
            else:
                x += 18
        return out
