# -*- coding: utf-8 -*-
"""Apply new translations to the currently installed packs without touching
fonts -- for packs whose font build was already approved by the user."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "patch_project"))

from patch_tools import parse_fpac, patch_atf_bytes  # noqa: E402
import build_baked as bb                             # noqa: E402

GAME = os.path.dirname(HERE)
SRC = os.path.join(GAME, "data", "story", "text", "jpn")
OUT = os.environ.get("OUTDIR", os.path.join(HERE, "out", "zh_all_v8"))


def main():
    tr = json.load(open(os.path.join(HERE, "tm.json"), encoding="utf-8"))
    for p in glob.glob(os.path.join(HERE, "batches", "*.json")):
        tr.update(json.load(open(p, encoding="utf-8")))
    os.makedirs(OUT, exist_ok=True)
    for name in sys.argv[1:]:
        raw = open(os.path.join(SRC, name + ".pac"), "rb").read()
        info = parse_fpac(raw)
        ob = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]]
              for e in info["entries"]}
        st = {"changed": 0, "truncated": 0}
        blob = dict(ob)
        blob["string.atf"] = patch_atf_bytes(ob["string.atf"], tr, st)
        pac = bb.rebuild_pac([(e["name"], blob[e["name"]]) for e in info["entries"]],
                             raw[:info["header_size"]])
        open(os.path.join(OUT, name + ".pac"), "wb").write(pac)
        print("%-20s changed=%d truncated=%d" % (name, st["changed"], st["truncated"]))


if __name__ == "__main__":
    main()
