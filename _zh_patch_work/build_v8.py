# -*- coding: utf-8 -*-
"""v8 build -- same abc layout as v7 (trailer holds the glyph count), but the
glyphs are now painted with the pack's own palette instead of a flat black.

The atlas is an 8-bit colour-mapped TGA (image type 9) whose 256-entry palette
is laid out as

    0        : (0,0,0,0)        fully transparent
    1..N     : (0,0,0,a)        black ink with rising alpha  (outer AA)
    B        : (0,0,0,255)      solid black                  (outline)
    G..G+14  : (g,g,g,255)      alpha-255 grey ramp 104->255 (white fill AA)

so a retail glyph is two rasterisations composited into one image: a white fill
and a black outline.  Painting everything with index 0 (the old alpha-ramp
lookup, which always resolved 255 to the first alpha-255 entry, i.e. solid
black) is exactly why the added characters came out solid black.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import numpy as np                                     # noqa: E402
from PIL import Image, ImageDraw, ImageFont            # noqa: E402

import build_baked as bb                               # noqa: E402
import abcfile                                         # noqa: E402
from patch_tools import parse_fpac, is_clean_japanese, _FORCE_OK  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
REC = abcfile.REC
RECT = abcfile.RECT
STRIDE = abcfile.STRIDE
CELL_H = abcfile.CELL_H
PITCH = abcfile.PITCH
TTF = bb.TTF
PAD = 1
# 原版所有 font.hip 图集最宽只有 1024 —— 游戏引擎按 1024 列采样，
# 一旦拓宽到 2048，x>=1024 的字形会显示成横条纹。
# 因此宁可回退字号，也绝不能把图集加宽。可用环境变量临时覆盖做实验。
MAX_W = int(os.environ.get("V8_MAX_W", "1024"))
MAX_H = int(os.environ.get("V8_MAX_H", "2048"))
# 原版图集最高只有 2048。4096 高的图集虽然数据合法，但 quad 归一化值是
# 按 4096 算的，游戏按 2048 采样时会取到错误位置（画面上只剩零星几个字）。
# V8_FLAT=1：丢掉原字形位置，从 y=1 紧凑重排全部译文用字，保证塞进 2048。
FLAT = os.environ.get("V8_FLAT") == "1"
# V8_KEEP_ORIG=1：图集尺寸严格沿用原版，不允许放大（只允许缩字号）。
KEEP_ORIG = os.environ.get("V8_KEEP_ORIG") == "1"
STROKE = 2


# ----------------------------------------------------------------- palette
def palette_luts(p):
    """Split the 256-entry palette into the four roles the renderer needs."""
    pal = np.frombuffer(p["pal"], dtype=np.uint8).reshape(-1, 4).astype(np.int32)
    n = pal.shape[0]
    gray = pal[:, 0]                       # B == G == R everywhere
    alpha = pal[:, 3]

    semi = sorted((int(alpha[i]), i) for i in range(n)
                  if gray[i] == 0 and 0 < alpha[i] < 255)
    opaque = sorted((int(gray[i]), i) for i in range(n)
                    if alpha[i] == 255 and gray[i] > 0)
    black = [i for i in range(n) if alpha[i] == 255 and gray[i] == 0]
    if not semi or not opaque or not black:
        raise ValueError("unexpected palette layout")

    # grey ramp with an explicit "solid black" entry in front
    gw = np.array([0] + [g for g, _ in opaque], dtype=np.int32)
    gi = np.array([black[0]] + [i for _, i in opaque], dtype=np.uint8)
    return (np.array([a for a, _ in semi], dtype=np.int32),
            np.array([i for _, i in semi], dtype=np.uint8),
            gw, gi)


def nearest(table, values):
    """Index of the closest entry in a sorted table (ties go to the lower one)."""
    k = np.searchsorted(table, values)
    k = np.clip(k, 1, len(table) - 1)
    left = np.abs(table[k - 1] - values)
    right = np.abs(table[k] - values)
    return np.where(left <= right, k - 1, k)


def colorize(white, cover, luts):
    """white: fill coverage 0..255, cover: outline+fill coverage 0..255."""
    semi_a, semi_i, gray_w, gray_i = luts
    out = np.zeros(white.shape, dtype=np.uint8)

    # A hairline stroke (e.g. the em dash at small sizes) never saturates its
    # own fill coverage, so every pixel would fall into the translucent-black
    # branch and the glyph would come out dim.  Stretch such a glyph so its
    # densest pixel becomes solid white again.
    wmax = int(white.max())
    if 160 <= wmax < 255:
        white = np.clip(white.astype(np.int32) * 255 // wmax, 0, 255).astype(np.uint8)

    edge = (cover > 0) & (cover < 255)
    if edge.any():
        out[edge] = semi_i[nearest(semi_a, cover[edge].astype(np.int32))]

    solid = cover >= 255
    if solid.any():
        w = white[solid].astype(np.int32)
        out[solid] = gray_i[nearest(gray_w, w)]
    return out


# ----------------------------------------------------------------- raster
def make_fonts(size):
    return ImageFont.truetype(TTF, size)


def render(ch, font, adv):
    """Return (index image, advance) for one character in the pack's palette."""
    pos = (adv // 2, CELL_H // 2)
    fill = Image.new("L", (adv, CELL_H), 0)
    ImageDraw.Draw(fill).text(pos, ch, font=font, fill=255, anchor="mm")
    both = Image.new("L", (adv, CELL_H), 0)
    ImageDraw.Draw(both).text(pos, ch, font=font, fill=255, anchor="mm",
                              stroke_width=STROKE, stroke_fill=255)
    return np.asarray(fill), np.asarray(both)


def cells_for(chars, size, luts):
    font = make_fonts(size)
    out = []
    for ch in chars:
        adv = int(round(font.getlength(ch))) + 2
        w, a = render(ch, font, adv)
        out.append((ch, colorize(w, a, luts), adv))
    return CELL_H, out


def rows_for(cells, width):
    x, n = 0, 1
    for _, _, adv in cells:
        if x + adv > width:
            x, n = 0, n + 1
        x += adv + PAD
    return n


def layout(chars, W, H, bottom, luts, max_size=40):
    cands = []
    if KEEP_ORIG:
        # 图集尺寸与原版保持一致（不放大）。宁可回退字号，也不给引擎一个
        # 它没见过的图集尺寸 —— 2026-12-12 的竖条纹缺陷正是 enlargement 引起。
        cands.append((W, H))
    else:
        for c in ((W, H), (min(MAX_W, max(W, 1024)), MAX_H), (MAX_W, MAX_H)):
            if c not in cands:
                cands.append(c)
    # 优先用原版字号（abc f32@16，全部 237 包都是 42）；字号定了再看能否
    # 收紧行距挤进 1024x2048 —— 行距下限按**实测字墨范围**算（墨底-墨顶+3），
    # 压得再紧也不会让相邻两行的笔画相碰。
    global PITCH
    base = CELL_H + 1
    for size in range(max_size, 13, -1):
        row_h, cells = cells_for(chars, size, luts)
        ink_top, ink_bot = CELL_H, -1
        for _, pix, _ in cells:
            rows = np.where(pix.any(axis=1))[0]
            if len(rows):
                ink_top = min(ink_top, int(rows[0]))
                ink_bot = max(ink_bot, int(rows[-1]))
        min_pitch = max(1, ink_bot - ink_top) if ink_bot >= 0 else base
        pitches = [p for p in range(base, max(min_pitch - 1, base - 12), -1)]
        for pitch in pitches:
            for cw, chh in cands:
                top = -(-bottom // pitch) * pitch + 1
                need_h = 1 + (rows_for(cells, cw) - 1) * pitch + CELL_H
                if top - 1 + need_h <= chh:
                    PITCH = pitch
                    return size, row_h, top, cells, cw, chh
    raise SystemExit("no layout for %d glyphs" % len(chars))


# ----------------------------------------------------------------- build
def blobs_of(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


_REF_PAL = None


def _ref_palette():
    """借一个正常 TGA 字体包的调色板（HIP 包自己没有可解析的调色板）。"""
    global _REF_PAL
    if _REF_PAL is None:
        _, _, ob = blobs_of(os.path.join(GAME, "_zh_patch_backup", REL,
                                         "text_00_0-01.pac"))
        _, _REF_PAL = bb.tga_decode(ob["font.hip"])
    return _REF_PAL


def squeeze_x(abc, ah, old_w, new_w):
    """把 abc 里所有字形矩形 / quad 的 x 压进 new_w 列。

    个别 HIP 包的图集是 2048 宽，而 TGA 只有 1024 列会被采样；
    重建成 TGA 时必须换到 1024 宽，于是把所有 rect 按比例缩进去
    （原字形内容本来就会变空白，位置重叠没有影响）。
    """
    nc = struct.unpack_from("<H", abc, 20)[0]
    rs = 22 + nc * 2 + 6
    k = (len(abc) - rs) // STRIDE
    rec = rs + k * REC
    for g in range(k):
        x0, x1, y0, y1 = struct.unpack_from("<4i", abc, rec + g * RECT)
        nx0 = max(0, min(new_w - 1, x0 * new_w // old_w))
        nx1 = max(nx0 + 1, min(new_w, x1 * new_w // old_w))
        struct.pack_into("<4i", abc, rec + g * RECT, nx0, nx1, y0, y1)
        struct.pack_into("<4f", abc, rs + g * REC,
                         nx0 / new_w, y0 / ah, nx1 / new_w, y1 / ah)


class RawFont(object):
    """HIP 容器字体包的替身。

    `bb.Font` 靠 `FLOAT_SIG`（第 2 个 float 必须是 49.0 的格高）认头部，
    HIP 包的格高是 45.0，直接被判成「header signature not found」。
    这里绕开签名识别直接按 abc 的固定布局解析；图集是一张全透明画布
    （HIP 的私有压缩解不开），原有字形位置保持空白，新字形追加在其后。
    对「文本已全中文」的补丁来说没有损失。
    """

    def __init__(self, abc, w, h, p):
        self.abc = abc
        self.img = np.zeros((h, w), dtype=np.uint8)
        self.p = p
        self.aw, self.ah = w, h
        nc = struct.unpack_from("<H", abc, 20)[0]
        self.he = 22
        self.rs = self.he + nc * 2 + 6
        self.table = np.frombuffer(abc[self.he:self.he + nc * 2],
                                   dtype=np.uint16).copy()
        self.count = (len(abc) - self.rs) // STRIDE
        self.trailer = abc[self.rs + self.count * REC:]
        self.n = nc


def build(name, atf_src, outdir, verbose=True, force_chars=None):
    raw, info, ob = blobs_of(os.path.join(GAME, "_zh_patch_backup", REL, name + ".pac"))
    _, _, sb = blobs_of(atf_src)

    global CELL_H, PITCH
    is_hip = ob["font.hip"][:4] == b"HIP\x00"
    flat = is_hip or FLAT
    abc = bytearray(ob["font.abc"])
    flat_pal = None
    if is_hip:
        hw, hh = struct.unpack_from("<II", ob["font.hip"], 16)
    elif flat:
        im0, flat_pal = bb.tga_decode(ob["font.hip"])
        hh, hw = im0.shape
    if flat:
        # GLSL 包的调色板必须用它自己的；只有 HIP 容器没法解出调色板，
        # 才退而借用正常包的那一份。借错调色板会把笔画画成方块花纹。
        pal = _ref_palette() if is_hip else flat_pal
        # 格高写在 abc 头部 f32@4（45 或 49 两种），行距 = 格高 + 1
        ch = int(round(struct.unpack_from("<f", abc, 4)[0]))
        if not 30 <= ch <= 60:
            raise SystemExit("%s: implausible cell height %.2f" % (name, ch))
        CELL_H, PITCH = ch, ch + 1
        if hw > MAX_W:
            squeeze_x(abc, hh, hw, MAX_W)
            hw = MAX_W
        f = RawFont(bytes(abc), hw, hh, pal)
    else:
        CELL_H, PITCH = abcfile.CELL_H, abcfile.PITCH
        f = bb.Font(bytes(abc), ob["font.hip"])
    W, H = f.aw, f.ah
    luts = palette_luts(f.p)
    he, rs, k, n_cp = abcfile.parse(bytes(abc), H)

    table = np.frombuffer(bytes(abc[he:he + n_cp * 2]), dtype=np.uint16).copy()

    # Only the string pool holds displayed dialogue.  The zip-era translations
    # rebuilt the id/name tables in front of it with a different number of NULs,
    # so splitting the whole blob gives a false "slot mismatch".
    oa, oblen = struct.unpack_from("<II", ob["string.atf"], 48)
    za, zblen = struct.unpack_from("<II", sb["string.atf"], 48)
    ooff, zoff = oa + oblen, za + zblen
    op = ob["string.atf"][ooff:].decode("utf-16le", "replace").split("\x00")
    zp = sb["string.atf"][zoff:].decode("utf-16le", "replace").split("\x00")
    if len(op) != len(zp):
        raise SystemExit("%s: pool slot mismatch %d vs %d" % (name, len(op), len(zp)))
    _force = _FORCE_OK()
    shown = [i for i, s in enumerate(op)
             if len(s) > 1 and (is_clean_japanese(s) or s in _force)]

    def covered(c):
        cp = ord(c)
        if cp < n_cp:
            return table[cp] != 0
        if cp == n_cp:
            return struct.unpack_from("<H", abc, rs - 6)[0] != 0
        return False

    # HIP 包用空白画布，池里出现过的字符都得烘焙，
    # 不能只取被识别成「原日文」的槽位（否则「青/俺針」这类
    # 早已译好、没被 is_clean_japanese 抓到的字会留成空白）。
    if flat:
        used = set("".join(zp)) - set("\r\n")
    else:
        used = set("".join(zp[i] for i in shown)) - set("\r\n")

    # cp > n_cp 完全没有映射，只能替换成别的字符。
    # cp == n_cp 走 trailer 的末位字形槽——非 FLAT 原图集里本来就有字形，
    # 原样保留；FLAT 用空白画布时该槽是空的，于是把那个字符（「～」或「？」）
    # 直接烘进末位槽，而不是把文字改成「〜」/「?」。
    eq_char = None
    if flat:
        eqs = [c for c in used if ord(c) == n_cp]
        if len(eqs) == 1:
            eq_char = eqs[0]
    if flat:
        bad = sorted(c for c in used
                     if ord(c) > n_cp or (ord(c) == n_cp and eq_char is None))
    else:
        bad = sorted(c for c in used if ord(c) > n_cp)
    atf2 = sb["string.atf"]
    if bad:
        subs = {"～": "〜", "？": "?", "！": "!", "：": ":", "；": ";", "（": "(",
                "）": ")", "％": "%", "＆": "&", "＠": "@"}
        header = atf2[:zoff]
        txt = atf2[zoff:].decode("utf-16le", "replace")
        for ch in bad:
            txt = txt.replace(ch, subs.get(ch, " "))
        atf2 = header + txt.encode("utf-16le", "replace")
        zp = atf2[zoff:].decode("utf-16le", "replace").split("\x00")
        # HIP 包用空白画布，池里出现过的字符都得烘焙，
    # 不能只取被识别成「原日文」的槽位（否则「青/俺針」这类
    # 早已译好、没被 is_clean_japanese 抓到的字会留成空白）。
    if flat:
        used = set("".join(zp)) - set("\r\n")
    else:
        used = set("".join(zp[i] for i in shown)) - set("\r\n")

    # HIP 包的图集是空白画布：原 table 里已有的映射指向的也是空白像素，
    # 所以必须把译文用字全部重新烘焙，不能只看 covered()（那会漏掉一大半）。
    if flat:
        # eq_char 单独烘进末位槽（见下），不能进 need —— 码点表没有 cp==n_cp 的位置。
        need = sorted(c for c in used if ord(c) > 0x20 and c != eq_char)
    else:
        need = sorted(c for c in used if ord(c) > 0x20 and not covered(c))
    if force_chars is not None:
        need = list(force_chars)

    bottom = 0
    if flat:
        # 空白画布上原字形位置没有内容，从顶行紧凑重排，
        # 全部新字形才能塞进 1024x2048（原版最高高度）。
        pass
    else:
        for g in range(k):
            oi = rs + k * REC + g * RECT
            y1 = struct.unpack_from("<4i", abc, oi)[3]
            if y1 > bottom:
                bottom = y1

    if need:
        # 原版字号写在 abc f32@16，237 个包统一是 42.0；烘焙必须照这个来，
        # 否则中文会比原日文小一圈（layout 以前从 40 起试，全线缩了 5%）。
        fsz = int(round(struct.unpack_from("<f", abc, 16)[0]))
        if not 24 <= fsz <= 64:
            fsz = 40
        size, row_h, top, cells, nw, nh = layout(need + ["\u4e2d"], W, H, bottom,
                                                 luts, max_size=fsz)
        cells = cells[:-1]
    else:
        size, top, cells, nw, nh = 40, 0, [], W, H

    img = f.img.copy()
    if (nw, nh) != (W, H):
        canvas = np.zeros((nh, nw), dtype=np.uint8)
        canvas[:H, :W] = img
        img = canvas
        for g in range(k):
            oi = rs + k * REC + g * RECT
            x0, x1, y0, y1 = struct.unpack_from("<4i", abc, oi)
            struct.pack_into("<4f", abc, rs + g * REC,
                             x0 / nw, y0 / nh, x1 / nw, y1 / nh)

    # The 6 bytes before the glyph array are `(k-1, k, 0)`.  Growing the array
    # moves the count, so the character that owns the last slot is appended once
    # more and its pixels are copied verbatim (index for index, no re-quantise).
    if need:
        if eq_char is not None:
            # 末位槽就是 cp==n_cp 的字符（「～」/「？」）的落点：直接把它的字形
            # 烘在这儿，trailer 的首 u16 会指向它，译文不用改字。
            _, one = cells_for([eq_char], size, luts)
            cells.append((None, one[0][1], one[0][2]))
        else:
            o_last = rs + k * REC + (k - 1) * RECT
            lx0, lx1, ly0, ly1 = struct.unpack_from("<4i", abc, o_last)
            cells.append((None, f.img[ly0:ly1, lx0:lx1].copy(), lx1 - lx0))

    quads, rects, placed = [], [], []
    x, y = 0, top
    for i, (ch, pix, adv) in enumerate(cells):
        if x + adv > nw:
            x, y = 0, y + PITCH
        if y + CELL_H > nh:
            raise SystemExit("%s: atlas full at %r" % (name, ch))
        # 行距可能小于格高（收紧行距保字号）：整格覆盖会把上一行底部擦掉，
        # 只写有笔画的位置，靠 layout 保证两行字墨不相交。
        blk = img[y:y + CELL_H, x:x + adv]
        if PITCH < CELL_H:
            nz = pix > 0
            blk[nz] = pix[nz]
        else:
            img[y:y + CELL_H, x:x + adv] = pix
        quads.append(struct.pack("<4f4h", x / nw, y / nh, (x + adv) / nw, (y + CELL_H) / nh,
                                 0, adv, adv, 0))
        rects.append(struct.pack("<4i4i", x, x + adv, y, y + CELL_H, 0, 0, 0, 0))
        placed.append((ch, k + i, x, y, adv))
        x += adv + PAD

    k2 = k + len(placed)
    head = bytearray(abc[:rs])
    struct.pack_into("<3H", head, rs - 6, k2 - 1, k2, 0)

    if flat:
        # 紧凑重排会把原字形区覆盖掉：gid 0 本来是透明空字形（空格和
        # 未映射字符都指向它），被塞进真汉字后每个空格都画出一个字，
        # 满屏重复字形就是「大花纹/横条纹」。旧 gid 一律指向保留的
        # 透明 1x1 单元，adv 原样保留（不画东西但不影响排版宽度）。
        rx, ry = nw - 1, nh - 1
        old_q, old_r = bytearray(), bytearray()
        for g in range(k):
            a0, a1, a2, a3 = struct.unpack_from("<4h", abc, rs + g * REC + 16)
            old_q += struct.pack("<4f4h", rx / nw, ry / nh, (rx + 1) / nw,
                                 (ry + 1) / nh, a0, a1, a2, a3)
            old_r += struct.pack("<4i4i", rx, rx + 1, ry, ry + 1, 0, 0, 0, 0)
        img[ry, rx] = 0
        oq, orr = bytes(old_q), bytes(old_r)
    else:
        oq = bytes(abc[rs:rs + k * REC])
        orr = bytes(abc[rs + k * REC:rs + k * STRIDE])

    abc2 = bytes(head) + oq + b"".join(quads) + orr + b"".join(rects)
    if len(abc2) != len(abc) + len(placed) * STRIDE:
        raise SystemExit("%s: length bookkeeping broke" % name)

    tbl = np.frombuffer(bytes(abc2[he:he + n_cp * 2]), dtype=np.uint16).copy()
    for ch, g, _, _, _ in placed:
        if ch is not None:
            tbl[ord(ch)] = g
    abc2 = bytearray(abc2)
    abc2[he:he + n_cp * 2] = tbl.tobytes()

    hip2 = bb.tga_encode(img, f.p)
    order = [e["name"] for e in info["entries"]]
    blob = dict(ob)
    blob["font.abc"] = bytes(abc2)
    blob["font.hip"] = hip2
    blob["string.atf"] = bytes(atf2)
    pac = bb.rebuild_pac([(nm, blob[nm]) for nm in order], raw[:info["header_size"]])

    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, name + ".pac")
    open(dst, "wb").write(pac)
    if verbose:
        print("%-14s k=%4d -> %4d (+%d)  atlas %dx%d->%dx%d  size=%d  abclen %d->%d"
              % (name, k, k2, len(placed), W, H, nw, nh, size, len(abc), len(abc2)))
    return dst


DEFAULT = ["text_00_0-02", "text_00_0-03", "text_00_0-04",
           "text_10_1-01", "text_10_1-02", "text_10_1-04", "text_10_1-08"]


def main():
    atf_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "zh_installed")
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "v8")
    names = sys.argv[3:] or DEFAULT
    for nm in names:
        build(nm, os.path.join(atf_dir, nm + ".pac"), outdir)


if __name__ == "__main__":
    main()
