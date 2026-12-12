# -*- coding: utf-8 -*-
"""补齐 build_all_size42.py 里因「A/B 都 < 42」被判失败的包。

这些包的原版图集本来就装不下中文全字表，42 号是物理上做不到的。
既然本轮目标改成「图集尺寸与原版一致」，字号退让是可接受的：
取 A / B 里字号更大的那一份（都合法、都已写盘），而不是直接丢弃。

用法：python fix_size42_rest.py  （读 build_keeporig.log 里的 FAIL 名单）
"""
import io
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
sys.path.insert(0, HERE)

import build_v8 as v8

GAME = os.path.dirname(HERE)
DEP = os.path.join(GAME, "data", "story", "text", "jpn")
OUT = os.environ.get("S42_OUT", os.path.join(HERE, "out", "zh_keeporig"))
DIR_A = os.environ.get("S42_A", os.path.join(HERE, "out", "_ko_a"))
DIR_B = os.environ.get("S42_B", os.path.join(HERE, "out", "_ko_b"))
PAT = re.compile(r"atlas (\d+)x(\d+)->(\d+)x(\d+)\s+size=(\d+)")
TARGET = 42

NAMES = ["text_10_1-05", "text_10_4-04", "text_10_4-06", "text_10_7-02",
         "text_11_1-05_er", "text_14_02_rr", "text_15_03_st", "text_15_04_st",
         "text_30_03", "text_30_05"]


def build_one(name, src, outdir, flat):
    v8.FLAT = flat
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    try:
        v8.build(name, src, outdir, verbose=True)
    finally:
        sys.stdout = old
    m = PAT.search(buf.getvalue())
    if not m:
        raise RuntimeError("no metric: " + buf.getvalue()[:160])
    _, _, nw, nh, size = (int(x) for x in m.groups())
    return size, nw, nh


def main():
    rows = []
    for i, name in enumerate(NAMES, 1):
        src = os.path.join(DEP, name + ".pac")
        got = []
        for flat, d, tag in ((False, DIR_A, "A"), (True, DIR_B, "B")):
            try:
                s, w, h = build_one(name, src, d, flat)
                got.append((s, tag, w, h))
            except BaseException as e:
                if not isinstance(e, SystemExit):
                    raise
                print("   %s %s: %s" % (name, tag, e), flush=True)
        if not got:
            print("[%2d] %-18s 两种排法都失败" % (i, name), flush=True)
            continue
        s, tag, w, h = max(got)
        pick = DIR_A if tag == "A" else DIR_B
        shutil.copyfile(os.path.join(pick, name + ".pac"),
                        os.path.join(OUT, name + ".pac"))
        rows.append((name, s, w, h, tag))
        print("[%2d/%d] %-18s %s size=%2d atlas %dx%d"
              % (i, len(NAMES), name, tag, s, w, h), flush=True)

    print("\n=== 汇总 ===")
    for r in rows:
        print("  %-18s size=%2d atlas %dx%d (%s)" % (r[0], r[1], r[2], r[3], r[4]))
    print("补齐 %d / %d" % (len(rows), len(NAMES)))


if __name__ == "__main__":
    from pipelock import pipelock
    with pipelock():
        main()
