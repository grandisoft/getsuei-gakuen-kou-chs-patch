# -*- coding: utf-8 -*-
"""Extract the real dialogue lines from every text_*.pac in game order.

Writes:
  script/index.json      [{pac, idx, jp}]  (only translatable dialogue lines)
  script/txt/<pac>.txt   numbered readable dump, one line per record
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
from patch_tools import parse_fpac, is_clean_japanese  # noqa: E402

GAME = os.path.dirname(HERE)
OUT = os.path.join(HERE, "script")

JP_ANY = __import__("re").compile(r"[\u3040-\u30ff\u4e00-\u9fff\u3005\u3006]")
BAD = __import__("re").compile(r"[\u3130-\u318f\u3200-\u33ff\ufffd\ufff0-\uffff\u2660-\u267f]")
PUNCT = set("…‥―─—‐-ー。、・「」『』（）()!?！？,.，．・ 　~～")


def pristine(rel):
    bak = os.path.join(GAME, "_zh_patch_backup", rel)
    if os.path.exists(bak):
        return bak
    return os.path.join(GAME, rel)


def text_start(parts):
    """Anchor on a dense run of dialogue lines, then walk backwards over the
    short / punctuation-only entries that precede it inside the same pool."""
    start = None
    for i in range(max(0, len(parts) - 6)):
        if not is_clean_japanese(parts[i]):
            continue
        if sum(1 for p in parts[i:i + 6] if is_clean_japanese(p)) >= 5:
            start = i
            break
    if start is None:
        return len(parts)
    j = start - 1
    while j >= 0:
        p = parts[j]
        if BAD.search(p):
            break
        if p.strip() and not (len(p) <= 14 and (JP_ANY.search(p) or p.isascii())) \
                and not all(c in PUNCT or c.isspace() for c in p):
            break
        j -= 1
    return j + 1


def pac_lines(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    blobs = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}
    atf = blobs.get("string.atf")
    if not atf:
        return []
    parts = atf.decode("utf-16le", "replace").split("\x00")
    start = text_start(parts)
    return [(i, p) for i, p in enumerate(parts)
            if i >= start and p.strip() and JP_ANY.search(p)]


def main():
    os.makedirs(os.path.join(OUT, "txt"), exist_ok=True)
    index = []
    stats = []
    rel_dir = "data/story/text/jpn"
    for path in sorted(glob.glob(os.path.join(GAME, rel_dir, "*.pac"))):
        name = os.path.basename(path)
        rel = rel_dir + "/" + name
        lines = pac_lines(pristine(rel))
        for i, jp in lines:
            index.append({"pac": name, "idx": i, "jp": jp})
        with open(os.path.join(OUT, "txt", name + ".txt"), "w", encoding="utf-8") as f:
            for i, jp in lines:
                f.write("%05d\t%s\n" % (i, jp.replace("\r\n", "\\n")))
        stats.append((name, len(lines), sum(len(x) for _, x in lines)))
    json.dump(index, open(os.path.join(OUT, "index.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    tot = sum(s[1] for s in stats)
    print("pacs with text:", sum(1 for s in stats if s[1]), "lines:", tot,
          "chars:", sum(s[2] for s in stats))
    for row in sorted(stats, key=lambda r: -r[1])[:12]:
        print("  %-28s %5d lines %7d chars" % row)


if __name__ == "__main__":
    main()
