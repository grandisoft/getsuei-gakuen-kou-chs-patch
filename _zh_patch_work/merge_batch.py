# -*- coding: utf-8 -*-
"""Merge batch/*.json into tm.json and validate the result.

Batch files are plain {"<japanese>": "<chinese>"} maps written by hand.
Rules enforced here:
  * the key must be a real dialogue line
  * the Chinese must fit into the original byte budget (len(zh) <= len(jp))
  * the number of explicit line breaks must not exceed the original
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TM = os.path.join(HERE, "tm.json")
BATCH = os.path.join(HERE, "batches")


def main():
    index = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))
    srcs = {e["jp"] for e in index}
    tm = json.load(open(TM, encoding="utf-8")) if os.path.exists(TM) else {}

    added = 0
    for path in sorted(glob.glob(os.path.join(BATCH, "*.json"))):
        data = json.load(open(path, encoding="utf-8"))
        for k, v in data.items():
            if k not in srcs:
                print("!! unknown key in %s: %r" % (os.path.basename(path), k[:40]))
                continue
            if not v:
                continue
            if tm.get(k) != v:
                added += 1
            tm[k] = v

    over = [(k, v) for k, v in tm.items()
            if k in srcs and len(v) > len(k)]
    brk = [(k, v) for k, v in tm.items()
           if k in srcs and v.count("\r\n") > k.count("\r\n")]
    json.dump(tm, open(TM, "w", encoding="utf-8"), ensure_ascii=False, indent=0)

    uniq = len({e["jp"] for e in index})
    done = sum(1 for k in tm if k in srcs)
    occ = sum(1 for e in index if e["jp"] in tm)
    print("tm: %d/%d unique lines (%.1f%%), %d/%d occurrences (%.1f%%)"
          % (done, uniq, done * 100.0 / uniq, occ, len(index), occ * 100.0 / len(index)))
    print("updated entries:", added)
    if over:
        print("OVERLONG %d:" % len(over))
        for k, v in over[:40]:
            print("   %2d > %2d  %s  =>  %s" % (len(v), len(k), k[:44].replace("\r\n", "/"), v))
    if brk:
        print("TOO MANY BREAKS %d:" % len(brk))
        for k, v in brk[:20]:
            print("   ", k[:40].replace("\r\n", "/"))


if __name__ == "__main__":
    main()
