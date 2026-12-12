# -*- coding: utf-8 -*-
"""Robust parser for the scene font container.

    header(he) | codepoint table (n * u16) | float quads (k * 24) | int32 rects (k * 32)

Retail invariants (measured over all 237 shipped packs): every quad is
`(x0/nw, y0/nh, x1/nw, y1/nh)` with the pixel height exactly 49, `y0 = 50*row+1`,
and the int32 table mirrors the quads one to one with `(x0, x1, y0, y1)`.
"""
import struct

REC = 24
RECT = 32
STRIDE = REC + RECT
CELL_H = 49
PITCH = 50


def _quad_ok(abc, o, ah, tol=0.004):
    if o + STRIDE > len(abc):
        return False
    x0, y0, x1, y1 = struct.unpack_from("<4f", abc, o)
    if not (0 <= x0 < x1 <= 1.0001 and 0 <= y0 < y1 <= 1.0001):
        return False
    if abs((y1 - y0) - CELL_H / float(ah)) > tol:
        return False
    a0, a1, a2, a3 = struct.unpack_from("<4h", abc, o + 16)
    return a0 == 0 and a3 == 0 and a1 > 0 and a1 == a2


def parse(abc, ah):
    """Return (he, rs, k, n) for  header(22) | table(n*2) | 6B trailer | quads(k*24) | rects(k*32).

    The 6-byte trailer is `(k-1, k, 0)` and stores the glyph count.  Verified on
    all 224 non-HIP retail packs; it is the reason an abc whose array was grown
    without touching it renders nothing (the engine keeps the old count and then
    reads the rect table from the middle of the new quads).
    """
    nc = struct.unpack_from("<H", abc, 20)[0]
    if not (30000 <= nc <= 70000):
        raise ValueError("implausible table size %d" % nc)
    rs = 22 + nc * 2 + 6
    rest = len(abc) - rs
    if rest < 56 or rest % STRIDE:
        raise ValueError("stride mismatch: rest=%d" % rest)
    k = rest // STRIDE

    def _degenerate(o):
        # 重排（V8_FLAT）后 gid 0 是 1x1 的透明占位单元，不是 45x49 的字格。
        x0, y0, x1, y1 = struct.unpack_from("<4f", abc, o)
        return (0 <= x0 < x1 <= 1.0001 and 0 <= y0 < y1 <= 1.0001
                and (y1 - y0) * ah <= 2.0 and (x1 - x0) * ah <= 2.0)

    ok0 = _quad_ok(abc, rs, ah) or _degenerate(rs)
    if not ok0 or not _quad_ok(abc, rs + (k - 1) * REC, ah):
        raise ValueError("glyph records do not look valid")
    if struct.unpack_from("<H", abc, rs - 2)[0] != 0:
        raise ValueError("trailer terminator is not zero")
    return 22, rs, k, nc


def split(abc, ah):
    he, rs, k, n = parse(abc, ah)
    quads = [abc[rs + g * REC:rs + (g + 1) * REC] for g in range(k)]
    rects = [abc[rs + k * REC + g * RECT:rs + k * REC + (g + 1) * RECT] for g in range(k)]
    return dict(he=he, rs=rs, k=k, n=n, head=abc[:he], table=abc[he:he + n * 2],
                trailer=abc[he + n * 2:rs], quads=quads, rects=rects, tail=b"")


def join(head, table, quads, rects, trailer=b"", tail=b""):
    return b"".join([head, table, trailer] + quads + rects + [tail])


def rect(rects, g):
    x0, x1, y0, y1 = struct.unpack_from("<4i", rects[g])
    return x0, y0, x1, y1
