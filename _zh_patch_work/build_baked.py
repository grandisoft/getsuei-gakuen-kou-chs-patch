# -*- coding: utf-8 -*-
"""Bake Chinese glyphs into a scene font and rebuild the FPAC archive.

Usage: python build_baked.py <source.pac> <out.pac> <translations.json>
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, patch_atf_bytes  # noqa: E402

REC = 24
ROW_H = 50
TTF = r"F:\Font\简中字体\澹雅明体A.ttf"
GLYPH_SIZE = 40
STROKE = 1

# The abc header is variable length: some trailing zeros, then five float32
# metrics, then one u16. Detecting that signature fixes the header length
# exactly, which in turn fixes the codepoint table length (rs - head)/2.
FLOAT_SIG = (13.208770751953125, 49.0, 3.0, 4.0, 42.0)
N_MIN, N_MAX = 55000, 70000


def nhash(name):
    h = 0
    for b in name.encode():
        h = (h * 137 + b) & 0xFFFFFFFF
    return h


# ------------------------------------------------------------------ TGA
def tga_parts(blob):
    idlen, cmap, typ = blob[0], blob[1], blob[2]
    first, length, esz = struct.unpack("<HHB", blob[3:8])
    w, h = struct.unpack("<HH", blob[12:16])
    attr = blob[17]
    off = 18 + idlen
    pal = blob[off:off + length * esz // 8]
    off += length * esz // 8
    return dict(idlen=idlen, typ=typ, w=w, h=h, attr=attr, pal=pal,
                first=first, length=length, esz=esz, data_off=off, blob=blob)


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
    # Everything after the RLE stream is the TGA 2.0 footer
    # ("TRUEVISION-XFILE."). The original files all carry it; dropping it is a
    # structural difference the engine may validate against, so keep it.
    p["trailer"] = blob[off:]
    img = idx[:w * h].reshape(h, w)
    if not (p["attr"] & 0x20):
        img = img[::-1]
    return img, p


def tga_encode(img, p):
    if not (p["attr"] & 0x20):
        img = img[::-1]
    flat = img.ravel()
    out = bytearray()
    i = 0
    n = len(flat)
    while i < n:
        run = 1
        while i + run < n and flat[i + run] == flat[i] and run < 128:
            run += 1
        if run >= 2:
            out += bytes((0x80 | (run - 1), int(flat[i])))
            i += run
        else:
            j = i
            while j + 1 < n and flat[j + 1] != flat[j] and (j - i) < 127:
                j += 1
            cnt = j - i + 1
            out += bytes((cnt - 1,))
            out += flat[i:i + cnt].tobytes()
            i += cnt
    h, w = img.shape
    hdr = bytearray(p["blob"][:p["data_off"]])
    struct.pack_into("<HH", hdr, 12, w, h)
    return bytes(hdr) + bytes(out) + p.get("trailer", b"")


# ------------------------------------------------------------------ font
def abc_head_end(abc):
    """Length of the variable abc header, or None when the signature is absent."""
    for st in range(0, 48):
        ok = True
        for i, exp in enumerate(FLOAT_SIG):
            o = st + 4 * i
            if o + 4 > len(abc):
                ok = False
                break
            v = struct.unpack_from("<f", abc, o)[0]
            if abs(v - exp) > max(1e-3, abs(exp) * 1e-4):
                ok = False
                break
        if ok:
            return st + 4 * len(FLOAT_SIG) + 2
    return None


class Font:
    def __init__(self, abc, hip):
        self.abc = abc
        self.img, self.p = tga_decode(hip)
        self.ah, self.aw = self.img.shape
        he = abc_head_end(abc)
        if he is None:
            raise ValueError("abc header signature not found")
        self.he = he
        self.rs = self._locate()
        self.table = np.frombuffer(self.abc[self.he:self.rs], dtype=np.uint16).copy()
        self.count = (len(self.abc) - self.rs) // REC
        self.trailer = self.abc[self.rs + self.count * REC:]

    def _f32(self, o):
        return struct.unpack("<f", self.abc[o:o + 4])[0]

    def _valid(self, o, target):
        if o + 16 > len(self.abc):
            return False
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return False
        return abs((y1 - y0) - target) < 0.004

    def _locate(self):
        """Record area start: longest valid run whose table length is sane.

        A few test packs carry a much smaller code point table (39k instead of
        the retail 65k), so retry once with a relaxed lower bound instead of
        giving up on them.
        """
        target = ROW_H / self.ah
        for lo in (N_MIN, 1000):
            best = (0, 0)
            for o in range(self.he + 2, len(self.abc) - REC, 2):
                n = (o - self.he) // 2
                if not (lo <= n <= N_MAX):
                    continue
                g = 0
                p = o
                while self._valid(p, target):
                    g += 1
                    p += REC
                if g > best[0]:
                    best = (g, o)
            if best[1]:
                return best[1]
        raise ValueError("record area not found")

    @property
    def n(self):
        return (self.rs - self.he) // 2

    def quad(self, g):
        o = self.rs + g * REC
        if o + 16 > len(self.abc):
            return None
        x0, y0, x1, y1 = (self._f32(o + k) for k in (0, 4, 8, 12))
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        return (x0, y0, x1, y1)

    def gid(self, ch):
        cp = ord(ch)
        if cp < self.n:
            return int(self.table[cp])
        return 0

    def has(self, ch):
        g = self.gid(ch)
        return 0 < g < self.count and self.quad(g) is not None

    # -------------------------------------------------- repacking
    def _ramp(self):
        pal = self.p["pal"]
        alphas = np.zeros(self.p["length"], dtype=np.int32)
        for i in range(self.p["length"]):
            alphas[i] = pal[i * 4 + 3]
        return alphas

    def _tga_alpha_ramp(self):
        return self._ramp()

    def _refs(self):
        refs = {}
        for cp in range(self.n):
            g = int(self.table[cp])
            refs.setdefault(g, []).append(cp)
        return refs

    def _rect(self, g):
        q = self.quad(g)
        if not q:
            return None
        aw, ah = self.aw, self.ah
        x0 = max(0, int(round(q[0] * aw)))
        y0 = max(0, int(round(q[1] * ah)))
        x1 = min(aw, int(round(q[2] * aw)))
        y1 = min(ah, int(round(q[3] * ah)))
        if x1 - x0 < 1 or y1 - y0 < 1:
            return None
        return (x0, y0, x1, y1)

    def _tail(self, g):
        o = self.rs + g * REC + 16
        return self.abc[o:o + 8]

    def _render(self, ch, font, adv):
        cell = Image.new("L", (adv, ROW_H), 0)
        d = ImageDraw.Draw(cell)
        d.text((adv // 2, ROW_H // 2), ch, font=font, fill=255, anchor="mm",
               stroke_width=STROKE, stroke_fill=255)
        return np.array(cell)

    def _pack(self, cells, w, h):
        """Shelf-pack [(key, cw, ch, payload)] into w x h.

        Returns {key: (x, y, cw, ch)} or None when it does not fit.
        """
        rows = []
        out = {}
        for key, cw, ch, payload in sorted(cells, key=lambda c: -c[1]):
            ch = min(ch, ROW_H)
            if cw > w:
                return None
            for row in rows:
                if row["used"] + cw <= w:
                    out[key] = (row["used"], row["y"], cw, ch)
                    row["used"] += cw
                    break
            else:
                y = len(rows) * ROW_H
                if y + ch > h:
                    return None
                rows.append({"y": y, "used": cw})
                out[key] = (0, y, cw, ch)
        return out

    def repack(self, chars, final_chars):
        """Rebuild the whole atlas, reusing glyph slots the translation freed.

        Nothing structural changes: the codepoint table keeps its length, the
        record count stays identical, and the texture never grows past the
        largest size the game itself ships (1024x2048). Only pixels, quads and
        table entries move.
        """
        aw, ah0 = self.aw, self.ah
        refs = self._refs()

        def used(g):
            return any(chr(cp) in final_chars for cp in refs.get(g, ()))

        keep = []      # (gid, pixels, tail)
        free = []      # glyph slots nobody needs any more
        for g in range(self.count):
            r = self._rect(g)
            is_used = used(g)
            if g == 0 or is_used:
                if r:
                    x0, y0, x1, y1 = r
                    keep.append((g, self.img[y0:y1, x0:x1].copy(), self._tail(g)))
            else:
                free.append(g)

        alphas = self._ramp()
        maxa = int(alphas.max()) or 255

        def to_index(v):
            target = int(round(v / 255.0 * maxa))
            return int(np.argmin(np.abs(alphas - target)))

        font = ImageFont.truetype(TTF, GLYPH_SIZE)
        newcells = []  # (ch, pixels, adv)
        for ch in chars:
            adv = int(round(font.getlength(ch))) + 2
            arr = self._render(ch, font, adv)
            idx = np.zeros(arr.shape, dtype=np.uint8)
            nz = arr > 8
            if nz.any():
                uniq = np.unique(arr[nz])
                lut = {int(v): to_index(int(v)) for v in uniq}
                idx[nz] = [lut[int(v)] for v in arr[nz]]
            newcells.append((ch, idx, adv))

        if len(newcells) > len(free):
            raise RuntimeError("not enough free glyph slots: need %d have %d"
                               % (len(newcells), len(free)))

        cells = [("k%d" % i, pix.shape[1], pix.shape[0], pix)
                 for i, (_, pix, _) in enumerate(keep)]
        cells += [("n%d" % i, adv, ROW_H, idx)
                  for i, (_, idx, adv) in enumerate(newcells)]

        place = None
        dims = None
        for W, H in self._dim_candidates(aw, ah0):
            place = self._pack(cells, W, H)
            if place is not None:
                dims = (W, H)
                break
        if place is None:
            raise RuntimeError("cannot fit %d glyphs into %dx%d"
                               % (len(cells), aw, ah0))

        W, H = dims
        img = np.zeros((H, W), dtype=np.uint8)
        quads = {}
        for i, (g, pix, tail) in enumerate(keep):
            x, y, cw, ch = place["k%d" % i]
            img[y:y + ch, x:x + cw] = pix
            quads[g] = (x / W, y / H, (x + cw) / W, (y + ch) / H, tail)
        for i, (ch, idx, adv) in enumerate(newcells):
            g = free[i]
            x, y, cw, chh = place["n%d" % i]
            img[y:y + chh, x:x + cw] = idx
            quads[g] = (x / W, y / H, (x + cw) / W, (y + chh) / H,
                        struct.pack("<4h", 0, adv, adv, 0))
            cp = ord(ch)
            if cp < self.n:
                self.table[cp] = g

        self.img = img
        self.aw, self.ah = W, H
        self.quads = quads
        return len(newcells)

    def _dim_candidates(self, aw, ah):
        seen = []
        for w in (aw, min(2048, max(aw, 1024))):
            for h in (ah, 2048 if ah < 2048 else ah):
                if w > 2048 or h > 2048:
                    continue
                if (w, h) not in seen:
                    seen.append((w, h))
        return seen

    def serialize_abc(self):
        """header + table + records + trailer, all at their original lengths."""
        head = bytearray(self.abc[:self.he])
        rec = bytearray()
        for g in range(self.count):
            q = getattr(self, "quads", {}).get(g)
            if q:
                x0, y0, x1, y1, tail = q
                rec += struct.pack("<4f", x0, y0, x1, y1) + tail
            else:
                rec += b"\x00" * REC
        assert len(self.table) == self.n, (len(self.table), self.n)
        assert len(head) + 2 * self.n == self.rs
        assert len(rec) == self.count * REC, (len(rec), self.count * REC)
        return bytes(head) + self.table.astype("<u2").tobytes() + bytes(rec) + self.trailer


def rebuild_pac(entries, orig_header):
    """entries: list of (name, bytes). Reuses the original header verbatim.

    Two things made the game abort while loading a scene:
      * the 16 bytes at 0x10 (flags 0x80000001 + alignment 0x20) were zeroed;
      * each entry carries its own `index` and `rel_offset` right after the
        0x20-byte name, and bodies are 16-byte aligned. The old code treated
        that area as name padding and wrote offset 0 for every entry, so the
        engine read font.abc from the wrong place.
    """
    n = len(entries)
    hs = 0x20 + n * 0x30
    head = orig_header[:hs] if len(orig_header) >= hs else b"\x00" * hs

    metas = []
    pos = hs
    for name, data in entries:
        pos = (pos + 15) & ~15
        metas.append((name, pos - hs, len(data), nhash(name)))
        pos += len(data)
    total = (pos + 15) & ~15

    buf = bytearray(total)
    buf[:hs] = head
    struct.pack_into("<4sIII", buf, 0, b"FPAC", hs, total, n)
    for i, (name, rel, size, crc) in enumerate(metas):
        o = 0x20 + i * 0x30
        buf[o:o + 0x20] = b"\x00" * 0x20
        nb = name.encode()[:0x1f]
        buf[o:o + len(nb)] = nb
        struct.pack_into("<IIII", buf, o + 0x20, i, rel, size, crc)
    for (name, rel, size, crc), (nm, data) in zip(metas, entries):
        buf[hs + rel:hs + rel + size] = data
    return bytes(buf)


def process(src, dst, translations):
    raw = open(src, "rb").read()
    info = parse_fpac(raw)
    blobs = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    order = [e["name"] for e in info["entries"]]

    f = Font(blobs["font.abc"], blobs["font.hip"])
    atf = blobs["string.atf"]

    stats = {"changed": 0, "truncated": 0}
    new_atf = patch_atf_bytes(atf, translations, stats)
    final = new_atf.decode("utf-16le", "replace")
    need = sorted({c for c in final
                   if 0x2000 < ord(c) < 0xFFF0 and not f.has(c)})

    added = f.repack(need, set(final))
    abc = f.serialize_abc()
    assert len(abc) == len(blobs["font.abc"]), (len(abc), len(blobs["font.abc"]))

    blobs["string.atf"] = new_atf
    blobs["font.abc"] = abc
    blobs["font.hip"] = tga_encode(f.img, f.p)
    data = rebuild_pac([(n, blobs[n]) for n in order], raw)
    open(dst, "wb").write(data)
    return dict(base=f.he, added=added, need=len(need), changed=stats["changed"],
                truncated=stats["truncated"], src=len(raw), dst=len(data),
                img="%dx%d" % (f.aw, f.ah))


if __name__ == "__main__":
    src, dst, tpath = sys.argv[1], sys.argv[2], sys.argv[3]
    tr = json.load(open(tpath, encoding="utf-8"))
    print(process(src, dst, tr))
