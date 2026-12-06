# -*- coding: utf-8 -*-
"""把 index.json 未覆盖的剧本包扫一遍，生成补充语料 script/index2.json。

结构与 index.json 相同：[{"pac": "text_xx.pac", "jp": "台词"}, ...]
只保留看起来是日文台词的字符串（跳过 id、变量名、纯符号）。
"""
import glob
import json
import os
import re
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac                      # noqa: E402

BK = os.path.join(os.path.dirname(HERE), "_zh_patch_backup", "data/story/text/jpn")
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
ALLOWED = re.compile(
    r"[\t\n\r\x20-\x7e\u2000-\u206f\u3000-\u303f\u3040-\u30ff"
    r"\u4e00-\u9fff\uff01-\uff60\u266a\u2665]+")


def strings(blob):
    a = struct.unpack_from("<I", blob, 48)[0]
    b = struct.unpack_from("<I", blob, 52)[0]
    if a + b <= 0 or a + b >= len(blob):
        return []
    text = blob[a + b:].decode("utf-16-le", "replace")
    return [s for s in text.split("\x00") if s]


def main():
    idx = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))
    have = {r["pac"].replace(".pac", "") for r in idx}
    allp = sorted({os.path.splitext(os.path.basename(p))[0]
                   for p in glob.glob(os.path.join(BK, "*.pac"))})
    miss = [n for n in allp if n not in have]

    out = []
    seen = set()
    per = []
    for name in miss:
        raw = open(os.path.join(BK, name + ".pac"), "rb").read()
        info = parse_fpac(raw)
        ent = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
               for e in info["entries"]}
        blob = ent.get("string.atf")
        if not blob:
            continue
        n = 0
        for s in strings(blob):
            if not JP.search(s) or not ALLOWED.fullmatch(s):
                continue
            if re.fullmatch(r"[a-z0-9_\-]+", s) or s in seen:
                continue
            seen.add(s)
            out.append({"pac": name + ".pac", "jp": s})
            n += 1
        if n:
            per.append((n, name))

    dst = os.path.join(HERE, "script", "index2.json")
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("补充语料 %d 条，来自 %d 个包 -> %s" % (len(out), len(per), dst))
    per.sort(reverse=True)
    for n, name in per[:12]:
        print("  %-24s %d" % (name, n))


if __name__ == "__main__":
    main()
