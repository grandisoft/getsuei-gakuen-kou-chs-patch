# -*- coding: utf-8 -*-
import json, os
from fontTools.ttLib import TTFont
chars = set()
d = json.load(open("font_charset.json", encoding="utf-8"))
print("keys:", list(d)[:5] if isinstance(d, dict) else type(d))
def walk(o):
    if isinstance(o, str):
        chars.update(o)
    elif isinstance(o, list):
        for x in o: walk(x)
    elif isinstance(o, dict):
        for k, v in o.items():
            walk(k); walk(v)
walk(d)
cjk = {c for c in chars if ord(c) > 0x2000 and c not in "\r\n\ufffd"}
print("unique chars: %d  cjk-ish: %d" % (len(chars), len(cjk)))
for path in [r"F:/Font/简中字体/澹雅明体A.ttf", r"F:/Font/简中字体/汇文明朝体.otf"]:
    f = TTFont(path, fontNumber=0, lazy=True)
    cmap = set()
    for t in f["cmap"].tables: cmap |= set(t.cmap.keys())
    missing = sorted(c for c in cjk if ord(c) not in cmap)
    print("%-20s missing=%d  %s" % (os.path.basename(path), len(missing), "".join(missing[:100])))
