# -*- coding: utf-8 -*-
"""针对 A 达不到 42 或直接失败的包重跑：A 抛异常也要继续试 B。"""
import io
import os
import re
import shutil
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))
sys.path.insert(0, HERE)

import build_v8 as v8

GAME = os.path.dirname(HERE)
DEP = os.path.join(GAME, "data", "story", "text", "jpn")
OUT = os.path.join(HERE, "out", "zh_all_v8_s42b")
DIR_A = os.path.join(HERE, "out", "_s42_a")
DIR_B = os.path.join(HERE, "out", "_s42_b")
TARGET = 42
PAT = re.compile(r"atlas (\d+)x(\d+)->(\d+)x(\d+)\s+size=(\d+)")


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
        raise RuntimeError(buf.getvalue()[:160])
    _, _, nw, nh, size = (int(x) for x in m.groups())
    return size, nw, nh, buf.getvalue().strip()


def main():
    names = sys.argv[1:] or ["text_14_05_rr", "text_15_03_st", "text_15_04_st"]
    for d in (OUT, DIR_A, DIR_B):
        if not os.path.isdir(d):
            os.makedirs(d)
    for name in names:
        src = os.path.join(DEP, name + ".pac")
        best = None
        for flat, d in ((False, DIR_A), (True, DIR_B)):
            try:
                size, w, h, line = build_one(name, src, d, flat)
            except BaseException as e:
                print("%-14s %s 失败: %s" % (name, "B" if flat else "A", e))
                continue
            print("%-14s %s %s" % (name, "B" if flat else "A", line))
            if best is None or size > best[0]:
                best = (size, w, h, d)
        if best is None:
            print("%-14s 全部失败" % name)
            continue
        size, w, h, d = best
        shutil.copyfile(os.path.join(d, name + ".pac"),
                        os.path.join(OUT, name + ".pac"))
        print("%-14s 采用 size=%d atlas %dx%d%s"
              % (name, size, w, h, "" if size >= TARGET else "  <42"))


if __name__ == "__main__":
    from pipelock import pipelock
    with pipelock():
        main()
