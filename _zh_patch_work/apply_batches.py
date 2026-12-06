# -*- coding: utf-8 -*-
"""Regenerate atf from the pristine backup with the full translation table,
then rebuild the v8 font.  Used when new batches are translated."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

import build_v8 as v8                       # noqa: E402
from patch_tools import parse_fpac, patch_atf_bytes  # noqa: E402

GAME = os.path.dirname(HERE)
BK = os.path.join(GAME, "_zh_patch_backup", "data/story/text/jpn")
OUT = os.path.join(HERE, "out", "zh_all_v8")
TMP = os.path.join(HERE, "out", "zh_new_atf")


def blobs(p):
    raw = open(p, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
                       for e in info["entries"]}


def main():
    tr = json.load(open(os.path.join(HERE, "tm.json"), encoding="utf-8"))
    for fn in os.listdir(os.path.join(HERE, "batches")):
        if fn.endswith(".json"):
            tr.update(json.load(open(os.path.join(HERE, "batches", fn), encoding="utf-8")))
    os.makedirs(TMP, exist_ok=True)
    for name in sys.argv[1:]:
        raw, info, ob = blobs(os.path.join(BK, name + ".pac"))
        stats = {"changed": 0, "truncated": 0}
        new_atf = patch_atf_bytes(ob["string.atf"], tr, stats)
        blob = dict(ob)
        blob["string.atf"] = new_atf
        pac = v8.bb.rebuild_pac([(e["name"], blob[e["name"]]) for e in info["entries"]],
                                raw[:info["header_size"]])
        src = os.path.join(TMP, name + ".pac")
        open(src, "wb").write(pac)
        print("%-20s atf changed=%d truncated=%d" % (name, stats["changed"], stats["truncated"]))
        v8.build(name, src, OUT)


if __name__ == "__main__":
    main()
