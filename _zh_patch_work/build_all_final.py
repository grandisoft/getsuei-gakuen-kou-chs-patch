# -*- coding: utf-8 -*-
"""全量最终构建：把合并后的完整译文表打到每一个剧本包上。

- 源数据始终是原版备份 `_zh_patch_backup/data/story/text/jpn`
- 有译文的包：重建 string.atf → 重建 v8 字体（HIP 容器包只换 atf）
- 没有译文的包：跳过

用法:
    python build_all_final.py            # 全量
    python build_all_final.py text_20_01 # 指定包
"""
import glob
import json
import os
import sys
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_v8 as v8                                  # noqa: E402
from patch_tools import (parse_fpac, patch_atf_bytes,   # noqa: E402
                         patch_atf_pool)

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
OUT = os.path.join(HERE, "out", "zh_all_v8")
TMP = os.path.join(HERE, "out", "zh_new_atf")


def load_tr():
    tr = json.load(open(os.path.join(HERE, "tm.json"), encoding="utf-8"))
    bdir = os.path.join(HERE, "batches")
    for fn in sorted(os.listdir(bdir)):
        if fn.endswith(".json"):
            try:
                tr.update(json.load(open(os.path.join(bdir, fn), encoding="utf-8")))
            except Exception as e:
                print("skip batch", fn, e)
    return tr


def main():
    tr = load_tr()
    print("译文表 %d 条" % len(tr))
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(TMP, exist_ok=True)

    if len(sys.argv) > 1:
        names = [os.path.basename(a).replace(".pac", "") for a in sys.argv[1:]]
    else:
        names = [os.path.splitext(os.path.basename(p))[0]
                 for p in sorted(glob.glob(os.path.join(BK, "*.pac")))]

    good, skip, bad, hip = [], [], [], []
    for i, name in enumerate(names, 1):
        bp = os.path.join(BK, name + ".pac")
        if not os.path.exists(bp):
            print("MISS %s" % name)
            continue
        try:
            raw = open(bp, "rb").read()
            info = parse_fpac(raw)
            ob = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                  for e in info["entries"]}
            stats = {"changed": 0, "truncated": 0}
            new_atf = patch_atf_bytes(ob["string.atf"], tr, stats)
            if not stats["changed"]:
                # 池前有奇数长度二进制导言时整体解码会错位，改从池边界处理
                st2 = {"changed": 0, "truncated": 0}
                alt = patch_atf_pool(ob["string.atf"], tr, st2)
                if alt is not None and st2["changed"]:
                    new_atf, stats = alt, st2
            if not stats["changed"]:
                skip.append(name)
                print("[%3d/%3d] --   %-22s 无译文" % (i, len(names), name), flush=True)
                continue
            blob = dict(ob)
            blob["string.atf"] = new_atf
            pac = v8.bb.rebuild_pac(
                [(e["name"], blob[e["name"]]) for e in info["entries"]],
                raw[:info["header_size"]])
            src = os.path.join(TMP, name + ".pac")
            open(src, "wb").write(pac)
            if ob.get("font.hip", b"")[:4] == b"HIP\x00":
                # build_v8 现在能用同尺寸空白图集顶上 HIP 容器，
                # 把译文用字全部重新烘焙进 TGA 图集。
                try:
                    v8.build(name, src, OUT, verbose=False)
                    good.append(name)
                    print("[%3d/%3d] OK   %-22s changed=%d truncated=%d"
                          % (i, len(names), name, stats["changed"], stats["truncated"]),
                          flush=True)
                except BaseException as e:
                    open(os.path.join(OUT, name + ".pac"), "wb").write(pac)
                    hip.append(name)
                    print("[%3d/%3d] HIP  %-22s changed=%d truncated=%d (%s)"
                          % (i, len(names), name, stats["changed"],
                             stats["truncated"], e),
                          flush=True)
            else:
                try:
                    v8.build(name, src, OUT, verbose=False)
                    good.append(name)
                    print("[%3d/%3d] OK   %-22s changed=%d truncated=%d"
                          % (i, len(names), name, stats["changed"], stats["truncated"]),
                          flush=True)
                except BaseException as e:
                    # 字体结构特殊（测试/特效包）：只换 atf，字体保持原版
                    open(os.path.join(OUT, name + ".pac"), "wb").write(pac)
                    hip.append(name)
                    print("[%3d/%3d] ATF  %-22s 字体不支持(%s)，只装译文"
                          % (i, len(names), name, type(e).__name__), flush=True)
        except BaseException as e:
            bad.append((name, "%s: %s" % (type(e).__name__, e)))
            print("[%3d/%3d] FAIL %-22s %s: %s"
                  % (i, len(names), name, type(e).__name__, e), flush=True)
            traceback.print_exc()

    print("\nDONE  字体重建=%d  HIP包=%d  跳过=%d  失败=%d"
          % (len(good), len(hip), len(skip), len(bad)))
    for name, err in bad:
        print("  FAIL %s: %s" % (name, err))


if __name__ == "__main__":
    from pipelock import pipelock
    with pipelock():
        main()
