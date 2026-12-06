# -*- coding: utf-8 -*-
import os, sys, json, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
tm = json.load(open("tm.json", encoding="utf-8"))
for p in glob.glob("batches/*.json"):
    tm.update(json.load(open(p, encoding="utf-8")))
idx = json.load(open("script/index.json", encoding="utf-8"))
by = collections.defaultdict(set)
for r in idx:
    by[r["pac"]].add(r["jp"])
rows = []
for pac, ss in by.items():
    done = sum(1 for s in ss if s in tm)
    rows.append((done / max(1, len(ss)), done, len(ss), pac))
rows.sort()
print("packs with any coverage: %d / %d" %
      (sum(1 for r in rows if r[1]), len(rows)))
print("--- 0%% covered, biggest ---")
for pct, done, tot, pac in [r for r in rows if r[1] == 0][-15:][::-1]:
    print("  %-30s %4d lines" % (pac, tot))
print("--- partially covered ---")
for pct, done, tot, pac in [r for r in rows if 0 < pct < 1]:
    print("  %-30s %4d/%4d = %3.0f%%" % (pac, done, tot, 100*pct))
