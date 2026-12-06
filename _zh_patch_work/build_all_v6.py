# -*- coding: utf-8 -*-
"""Batch build + verify: every translated pack in a directory.

usage: python build_all_v6.py [atf_dir] [out_dir]
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import abcfile                                         # noqa: E402
import build_v6                                        # noqa: E402
from patch_tools import parse_fpac                     # noqa: E402

GAME = os.path.dirname(HERE)
REL = "data/story/text/jpn"


def blobs_of(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def verify(src, dst):
    """Structural check that the rebuilt pack honours every retail invariant."""
    ob = blobs_of(src)
    nb = blobs_of(dst)
    probs = []
    if ob["font.hip"][:3] == b"HIP":
        return ["HIP container"]
    _, h0 = struct.unpack_from("<HH", ob["font.hip"], 12)
    w1, h1 = struct.unpack_from("<HH", nb["font.hip"], 12)
    he, rs, k0, n = abcfile.parse(ob["font.abc"], h0)
    he2, rs2, k1, n2 = abcfile.parse(nb["font.abc"], h1)
    if (he, rs, n) != (he2, rs2, n2):
        probs.append("layout moved")
    oa, na = ob["font.abc"], nb["font.abc"]
    s0 = abcfile.split(oa, h0)
    s1 = abcfile.split(na, h1)
    if s0["head"] != s1["head"]:
        probs.append("header changed")
    if s0["table"] != s1["table"]:
        t0 = struct.unpack_from("<%dH" % n, s0["table"], 0)
        t1 = struct.unpack_from("<%dH" % n, s1["table"], 0)
        diff = [i for i in range(n) if t0[i] != t1[i]]
        if any(t1[i] > k1 for i in diff):
            probs.append("gid out of range")
    if s0["quads"] != s1["quads"][:k0] and h0 == h1:
        probs.append("original quads changed")
    if s0["rects"] != s1["rects"][:k0]:
        probs.append("original rects changed")
    bad = [g for g in range(k1) if abcfile.rect(s1["rects"], g)[3] - abcfile.rect(s1["rects"], g)[1] != 49]
    if bad:
        probs.append("cell height wrong at gid %d" % bad[0])
    q = [g for g in range(k1)
         if abs(struct.unpack_from("<f", na, rs2 + g * 24 + 12)[0] * h1
                - abcfile.rect(s1["rects"], g)[3]) > 0.6]
    if q:
        probs.append("quad/rect disagree at gid %d" % q[0])
    if (len(na) - rs2) % 56 or (len(na) - rs2) // 56 != k1:
        probs.append("stride broken")
    return probs


def main():
    atf_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "zh_installed")
    outdir = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "out", "v6")
    names = [os.path.splitext(x)[0] for x in sorted(os.listdir(atf_dir)) if x.endswith(".pac")]
    rows = []
    for nm in names:
        src = os.path.join(GAME, "_zh_patch_backup", REL, nm + ".pac")
        if not os.path.exists(src):
            rows.append((nm, "SKIP", "no retail pack"))
            continue
        try:
            dst = build_v6.build(nm, os.path.join(atf_dir, nm + ".pac"), outdir, verbose=False)
        except SystemExit as e:
            rows.append((nm, "FAIL", str(e)))
            continue
        except Exception as e:
            rows.append((nm, "FAIL", "%s: %s" % (type(e).__name__, e)))
            continue
        probs = verify(src, dst)
        rows.append((nm, "OK" if not probs else "CHECK", "; ".join(probs[:2])))
    width = max(len(r[0]) for r in rows) if rows else 10
    for nm, st, msg in rows:
        print("%-*s  %-5s %s" % (width, nm, st, msg))
    ok = sum(1 for r in rows if r[1] == "OK")
    print("\n%d/%d built and verified" % (ok, len(rows)))


if __name__ == "__main__":
    main()
