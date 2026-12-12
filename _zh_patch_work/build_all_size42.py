# -*- coding: utf-8 -*-
"""按原版字号（abc f32@16，237 包统一 42.0）重建全部字库。

atf 源用**当前已部署的包**，绝不从译文表重新生成 —— 文字一个字节都不变，
只重烘字体。

两种排法都试，优先保住原版字号：
  A 非 FLAT：保留原日文字形，新字形追加在图集底部之后（可能塞不下 → 缩字号）
  B FLAT  ：丢掉原字形，只把中文用字按原版字号紧凑重排（旧 gid 指向透明单元）
先出到 dirA / dirB，取字号更接近 42 的那份，再落进 OUT。
"""
import glob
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
OUT = os.environ.get("S42_OUT", os.path.join(HERE, "out", "zh_all_v8_s42b"))
DIR_A = os.environ.get("S42_A", os.path.join(HERE, "out", "_s42_a2"))
DIR_B = os.environ.get("S42_B", os.path.join(HERE, "out", "_s42_b2"))

PAT = re.compile(r"atlas (\d+)x(\d+)->(\d+)x(\d+)\s+size=(\d+)")
TARGET = 42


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
    for d in (OUT, DIR_A, DIR_B):
        if not os.path.isdir(d):
            os.makedirs(d)

    names = [os.path.splitext(os.path.basename(p))[0]
             for p in sorted(glob.glob(os.path.join(DEP, "*.pac")))]
    print("待重建 %d 包，目标字号 %d" % (len(names), TARGET), flush=True)

    rows, fails = [], []
    for i, name in enumerate(names, 1):
        src = os.path.join(DEP, name + ".pac")
        try:
            sa = wa = ha = -1
            sb = wb = hb = -1
            try:
                sa, wa, ha = build_one(name, src, DIR_A, False)
            except BaseException as e:
                if not isinstance(e, SystemExit):
                    raise
            if sa < TARGET:
                try:
                    sb, wb, hb = build_one(name, src, DIR_B, True)
                except BaseException as e:
                    if not isinstance(e, SystemExit):
                        raise
            if sa < TARGET and sb < TARGET:
                raise SystemExit("A/B 都放不下（A=%d B=%d）" % (sa, sb))
            if sb > sa:
                pick, tag, size, w, h = DIR_B, "B", sb, wb, hb
            else:
                pick, tag, size, w, h = DIR_A, "A", sa, wa, ha
            shutil.copyfile(os.path.join(pick, name + ".pac"),
                            os.path.join(OUT, name + ".pac"))
            rows.append((name, size, w, h, tag))
            print("[%3d/%3d] %-24s %s size=%2d atlas %dx%d%s"
                  % (i, len(names), name, tag, size, w, h,
                     "" if size >= TARGET else "  <42!"), flush=True)
        except BaseException as e:
            fails.append((name, "%s: %s" % (type(e).__name__, e)))
            print("[%3d/%3d] FAIL %-24s %s" % (i, len(names), name, e), flush=True)
            traceback.print_exc()

    from collections import Counter
    print("\n=== 汇总 ===", flush=True)
    print("字号分布:", sorted(Counter(r[1] for r in rows).items()), flush=True)
    print("未达 42 的包:", [(r[0], r[1]) for r in rows if r[1] < TARGET], flush=True)
    print("超限:", [(r[0], r[2], r[3]) for r in rows if r[2] > 1024 or r[3] > 2048],
          flush=True)
    print("成功 %d  失败 %d" % (len(rows), len(fails)), flush=True)
    for n, e in fails:
        print("  FAIL %s: %s" % (n, e), flush=True)


if __name__ == "__main__":
    from pipelock import pipelock
    with pipelock():
        main()
