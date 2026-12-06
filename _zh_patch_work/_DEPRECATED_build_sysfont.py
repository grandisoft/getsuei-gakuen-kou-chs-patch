# -*- coding: utf-8 -*-
"""重建系统字体 data/text/jpn/jpn_glyph.abc + .hip（版权画面 / 菜单 / BGM 标题 / 制作人员表都用它）。

背景：原版这套字体是日文子集（2860 字形），只能画日文。我们把 jpn_idlist.txt 译成中文后，
凡是日文里不存在的字形（學/內/戰/瑪/咖/啡…）全部画成空白。

做法：整张图集重新烘焙 ——
  * 字符集 = 原字体码点表覆盖的全部码点 ∪ jpn_idlist.txt 里出现的字符 ∪ ASCII/假名
    （取并集是为了不破坏当前已经能正常显示的其它 UI 文本）
  * 图集改用 TGA（游戏对 .hip 的加载器本来就同时吃 TGA 和 HIP 容器：剧本包里的
    font.hip 全是 TGA），几何保持原版：格高 39、行距 40、宽度 2048
  * 调色板取自原版剧本包字体，保证仍是「白字黑描边」
  * abc 头 22 字节原样保留（字号 39.0、码点数 65509 都不动），只换码点表与字形表

用法:
    python build_sysfont.py                # 构建到 out/sysfont/
    python build_sysfont.py --install       # 直接装进 data/text/jpn/
    python build_sysfont.py --preview "文本" # 用新图集拼一张预览图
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
import build_v8 as b8                                  # noqa: E402
from patch_tools import parse_fpac                     # noqa: E402

GAME = os.path.abspath(os.path.join(HERE, ".."))
SYS = os.path.join(GAME, "data", "text", "jpn")
ABC = os.path.join(SYS, "jpn_glyph.abc")
HIP = os.path.join(SYS, "jpn_glyph.hip")
IDL = os.path.join(SYS, "jpn_idlist.txt")
BAK = os.path.join(HERE, "sysfont_backup")

NC = 65509          # 原字体码点表长度，保持不变
CELL_H = 39         # 实测：rect 高 39
PITCH = 40          # 实测：行距 40
WIDTH = 2048        # 原图集宽度（系统字体不受剧本包 1024 列限制）
HEIGHT = 4096
PAD = 1
SIZE = 32
STROKE = 1

SUBST = {"~": "～", "\u00b5": "μ", "\u0192": "f", "\u220f": "Π", "\u2264": "≦",
         "\u2265": "≧", "\u2329": "＜", "\u232a": "＞", "\u25ca": "◇",
         "\u3000": "\u3000"}
ZW = {"\u200b", "\u200c", "\u200d", "\u200e", "\u200f", "\ufeff"}

TEMPLATE_PAC = os.path.join(GAME, "_zh_patch_backup", "data", "story", "text", "jpn",
                            "text_00_0-02.pac")


def load_orig():
    d = open(ABC, "rb").read()
    head = d[:22]
    table = struct.unpack_from("<%dH" % NC, d, 22)
    rs = 22 + NC * 2 + 6
    k = (len(d) - rs) // 56
    if k * 56 != len(d) - rs:
        raise SystemExit("abc 结构异常：rest=%d" % (len(d) - rs))
    return head, table, k


def charset(table):
    cps = {cp for cp, v in enumerate(table) if v}
    txt = open(IDL, "rb").read().decode("utf-16-le")
    cps |= {ord(c) for c in txt if ord(c) >= 0x20}
    cps |= set(range(0x20, 0x7f))
    cps |= set(range(0x3041, 0x3097)) | set(range(0x30a1, 0x30fb))
    cps |= {0x3000, 0x3001, 0x3002, 0x300c, 0x300d, 0x30fb, 0x2015, 0x2026,
            0xff01, 0xff1f, 0xff08, 0xff09, 0xff0c, 0xff1a, 0xff1b, 0xff1e,
            0xff5e, 0xff0e, 0x2190, 0x2191, 0x2192, 0x2193, 0x2190, 0x25cb}
    return {c for c in cps if 0x20 <= c < NC}


def palette_from_template():
    raw = open(TEMPLATE_PAC, "rb").read()
    info = parse_fpac(raw)
    blob = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    f = bb.Font(blob["font.abc"], blob["font.hip"])
    return f.p


def bake(cps, pal):
    luts = b8.palette_luts(pal)
    ttf = ImageFont.truetype(bb.TTF, SIZE)
    cmap = set()
    from fontTools.ttLib import TTFont
    tf = TTFont(bb.TTF, fontNumber=0)
    for t in tf["cmap"].tables:
        cmap |= set(t.cmap)

    glyphs, skipped = [], []
    for cp in sorted(cps):
        ch = chr(cp)
        src = ch
        if cp not in cmap:
            src = SUBST.get(ch)
            if src is None or ord(src) not in cmap:
                if ch in ZW:
                    continue
                skipped.append(ch)
                continue
        adv = int(round(ttf.getlength(src))) + 2
        if adv < 3:
            adv = 3
        if adv > WIDTH:
            adv = WIDTH
        pos = (adv // 2, CELL_H // 2)
        fill = Image.new("L", (adv, CELL_H), 0)
        ImageDraw.Draw(fill).text(pos, src, font=ttf, fill=255, anchor="mm")
        both = Image.new("L", (adv, CELL_H), 0)
        ImageDraw.Draw(both).text(pos, src, font=ttf, fill=255, anchor="mm",
                                  stroke_width=STROKE, stroke_fill=255)
        glyphs.append((cp, b8.colorize(np.asarray(fill), np.asarray(both), luts), adv))
    return glyphs, skipped


def pack(glyphs):
    img = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    quads, rects = [], []
    # 0 号字形固定为空白，供未覆盖的码点兜底
    img[1:1 + CELL_H, 1:2] = 0
    quads.append(struct.pack("<4f4h", 1 / WIDTH, 1 / HEIGHT, 2 / WIDTH,
                             (1 + CELL_H) / HEIGHT, 0, 1, 1, 0))
    rects.append(struct.pack("<4i4i", 1, 2, 1, 1 + CELL_H, 0, 0, 0, 0))
    x, y = 3, 1
    for cp, pix, adv in glyphs:
        if x + adv > WIDTH:
            x, y = 1, y + PITCH
        if y + CELL_H > HEIGHT:
            raise SystemExit("图集放不下：需要更高，请调 HEIGHT")
        img[y:y + CELL_H, x:x + adv] = pix
        g = len(quads)
        quads.append(struct.pack("<4f4h", x / WIDTH, y / HEIGHT,
                                 (x + adv) / WIDTH, (y + CELL_H) / HEIGHT, 0, adv, adv, 0))
        rects.append(struct.pack("<4i4i", x, x + adv, y, y + CELL_H, 0, 0, 0, 0))
        cp2g[cp] = g
        x += adv + PAD
    return img, quads, rects


cp2g = {}


def build():
    head, table, k = load_orig()
    cps = charset(table)
    pal = palette_from_template()
    print("字符集 %d 个；原字体字形 %d 个；模板调色板 %s"
          % (len(cps), k, pal.get("pal")[:4].hex() if isinstance(pal.get("pal"), bytes) else "?"))
    glyphs, skipped = bake(cps, pal)
    print("烘焙 %d 个字，字体缺 %d 个：%s"
          % (len(glyphs), len(skipped), "".join(skipped[:40])))
    img, quads, rects = pack(glyphs)
    n = len(quads)

    tbl = np.zeros(NC, dtype=np.uint16)
    for cp, g in cp2g.items():
        if cp < NC:
            tbl[cp] = g
    trailer = struct.pack("<3H", n - 1, n, 0)
    abc = head + tbl.tobytes() + trailer + b"".join(quads) + b"".join(rects)
    hip = bb.tga_encode(img, pal)

    out = os.path.join(HERE, "out", "sysfont")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "jpn_glyph.abc"), "wb").write(abc)
    open(os.path.join(out, "jpn_glyph.hip"), "wb").write(hip)
    print("字形 %d 个，abc %d B，hip %d B（图集 %dx%d）"
          % (n, len(abc), len(hip), WIDTH, HEIGHT))
    covered = sum(1 for cp in cps if tbl[cp])
    print("码点覆盖 %d/%d" % (covered, len(cps)))
    return out


def install(out):
    os.makedirs(BAK, exist_ok=True)
    for name in ("jpn_glyph.abc", "jpn_glyph.hip"):
        src = os.path.join(SYS, name)
        if os.path.exists(src) and not os.path.exists(os.path.join(BAK, name)):
            open(os.path.join(BAK, name), "wb").write(open(src, "rb").read())
        open(src, "wb").write(open(os.path.join(out, name), "rb").read())
        print("installed", name)


def preview(text, out):
    from fontTools.ttLib import TTFont
    abc = open(os.path.join(out, "jpn_glyph.abc"), "rb").read()
    hip = open(os.path.join(out, "jpn_glyph.hip"), "rb").read()
    img, pal = bb.tga_decode(hip)
    table = struct.unpack_from("<%dH" % NC, abc, 22)
    rs = 22 + NC * 2 + 6
    k = (len(abc) - rs) // 56
    pad = 4
    cols = max(len(line) for line in text.split("\n"))
    canvas = Image.new("L", (cols * (CELL_H + 2) + pad * 2, len(text.split("\n")) * (PITCH + 6)), 0)
    for r, line in enumerate(text.split("\n")):
        for i, ch in enumerate(line):
            g = table[ord(ch)] if ord(ch) < NC else 0
            x0, x1, y0, y1 = struct.unpack_from("<4i", abc, rs + k * 24 + g * 32)
            sub = Image.fromarray(img[y0:y1, x0:x1])
            canvas.paste(sub, (pad + i * (CELL_H + 2), pad + r * (PITCH + 6)))
    canvas = canvas.resize((canvas.width * 2, canvas.height * 2), Image.NEAREST)
    p = os.path.join(HERE, "_sysfont_preview.png")
    canvas.save(p)
    print("preview ->", p)


def main():
    out = build()
    if "--install" in sys.argv:
        install(out)
    if "--preview" in sys.argv:
        preview(sys.argv[sys.argv.index("--preview") + 1], out)


if __name__ == "__main__":
    main()
