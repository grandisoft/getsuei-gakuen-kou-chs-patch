# -*- coding: utf-8 -*-
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = [
    (r"F:/Font/简中字体/澹雅明体A.ttf", "DanyaMingA"),
    (r"F:/Font/简中字体/汇文明朝体.otf", "HuiwenMincho"),
    (r"F:/Font/简中字体/LXGWWenKai-Regular.ttf", "LXGWWenKai"),
    (r"F:/Font/简中字体/仓耳今楷01-W05.ttf", "CangerJinkai"),
]
text = "桃生町笼罩在晨雾中的景色。朦胧的街景被蓝天笼罩，显露出本来的面貌。"
rows = []
for path, name in FONTS:
    if not os.path.exists(path):
        print("missing", path); continue
    f = ImageFont.truetype(path, 40)
    # dry run: first check glyph coverage via getmask emptiness
    img = Image.new("RGBA", (760, 60), (18, 18, 18, 255))
    y = 8; x = 4
    for ch in text:
        adv = int(round(f.getlength(ch))) + 2
        if x + adv > 750:
            x = 4; y += 50
        if y > 40: break
        # white fill
        w = Image.new("L", (adv, 49), 0)
        ImageDraw.Draw(w).text((adv//2, 24), ch, font=f, fill=255, anchor="mm")
        a = Image.new("L", (adv, 49), 0)
        ImageDraw.Draw(a).text((adv//2, 24), ch, font=f, fill=255, anchor="mm", stroke_width=2, stroke_fill=255)
        layer = Image.new("RGBA", (adv, 49), (0,0,0,0))
        px = layer.load()
        wn = np.asarray(w); an = np.asarray(a)
        arr = np.zeros((49, adv, 4), np.uint8)
        full = an >= 128
        arr[..., 0] = np.where(full, wn, 0)
        arr[..., 1] = np.where(full, wn, 0)
        arr[..., 2] = np.where(full, wn, 0)
        arr[..., 3] = an
        sub = Image.fromarray(arr, "RGBA")
        img.alpha_composite(sub, (x, y))
        x += adv
    rows.append(np.asarray(img)[:60])
canvas = np.concatenate(rows, axis=0)
im = Image.fromarray(canvas)
im = im.resize((im.width*2, im.height*2), Image.LANCZOS)
im.save(os.path.join(HERE, "font_styles.png"))
print("wrote font_styles.png")
print("order:", [n for p, n in FONTS if os.path.exists(p)])
