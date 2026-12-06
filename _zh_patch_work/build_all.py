# -*- coding: utf-8 -*-
"""Build every text_*.pac that is (almost) fully translated, then install them.

Usage:
  python build_all.py                 # build + install pacs with >=95% coverage
  python build_all.py --min 0.8       # lower the coverage bar
  python build_all.py --no-install
  python build_all.py --check         # only report coverage / length problems
"""
import glob
import json
import os
import shutil
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_baked as bb  # noqa: E402
from patch_tools import parse_fpac  # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"
OUT = os.path.join(HERE, "out")
TM_PATH = os.path.join(HERE, "tm.json")
NO_FONT = {"text_10_2-08.pac", "text_14_04_rr.pac", "text_15_01_st.pac",
           "text_15_03_st.pac", "text_17_2-03_ky.pac", "text_18_03_ak.pac"}


def pristine(rel):
    bak = os.path.join(GAME, "_zh_patch_backup", rel)
    return bak if os.path.exists(bak) else os.path.join(GAME, rel)


def main():
    tm = json.load(open(TM_PATH, encoding="utf-8"))
    check_only = "--check" in sys.argv
    min_cov = 0.95
    if "--min" in sys.argv:
        min_cov = float(sys.argv[sys.argv.index("--min") + 1])

    index = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))
    by_pac = {}
    for e in index:
        by_pac.setdefault(e["pac"], []).append(e["jp"])

    overlong = []
    built = 0
    pending = 0
    total_trans = 0
    for pac in sorted(by_pac):
        lines = by_pac[pac]
        tr = {}
        for jp in lines:
            zh = tm.get(jp)
            if not zh:
                continue
            total_trans += 1
            if len(zh) > len(jp):
                overlong.append((pac, jp, zh))
            tr[jp] = zh
        cov = sum(1 for jp in lines if jp in tm) / float(len(lines)) if lines else 0
        if cov < min_cov or not tr:
            if cov > 0.05:
                pending += 1
            continue
        if check_only:
            continue
        if pac in NO_FONT:
            continue
        src = pristine(REL + "/" + pac)
        dst = os.path.join(OUT, REL, pac)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        try:
            st = bb.process(src, dst, tr)
        except Exception:
            print("  !! %s failed" % pac)
            traceback.print_exc()
            continue
        built += 1
        print("  %-30s lines %4d  cov %3.0f%%  baked %4d  changed %4d  cut %d" % (
            pac, len(tr), cov * 100, st["added"], st["changed"], st["truncated"]))

    print("built pacs:", built, "| translated lines:", total_trans, "/", len(index),
          "| partially done pacs:", pending)
    if overlong:
        print("OVERLONG (would be truncated):", len(overlong))
        for pac, jp, zh in overlong[:20]:
            print("   %s %d>%d %s => %s" % (pac, len(jp), len(zh), jp[:30], zh[:30]))

    if "--no-install" in sys.argv or check_only:
        return
    n = 0
    keep = set()
    for src in glob.glob(os.path.join(OUT, REL, "*.pac")):
        rel = os.path.relpath(src, OUT)
        keep.add(os.path.basename(src))
        dst = os.path.join(GAME, rel)
        bak = os.path.join(GAME, "_zh_patch_backup", rel)
        os.makedirs(os.path.dirname(bak), exist_ok=True)
        if not os.path.exists(bak):
            shutil.copy2(dst, bak)
        shutil.copy2(src, dst)
        n += 1
    # a pac that used to be patched but is not in OUT this round must go back to
    # the original, otherwise a stale build keeps breaking the game
    back = 0
    for bak in glob.glob(os.path.join(GAME, "_zh_patch_backup", REL, "*.pac")):
        name = os.path.basename(bak)
        if name in keep:
            continue
        dst = os.path.join(GAME, REL, name)
        if os.path.exists(dst) and open(dst, "rb").read() != open(bak, "rb").read():
            shutil.copy2(bak, dst)
            back += 1
    print("installed", n, "pac files", ("| reverted %d stale" % back) if back else "")


if __name__ == "__main__":
    main()
