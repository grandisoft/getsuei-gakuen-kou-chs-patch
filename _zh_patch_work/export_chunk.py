# -*- coding: utf-8 -*-
"""Export untranslated strings of one pack, split into chunks of N."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
tm = json.load(open(os.path.join(HERE, "tm.json"), encoding="utf-8"))
for p in os.listdir(os.path.join(HERE, "batches")):
    if p.endswith(".json"):
        tm.update(json.load(open(os.path.join(HERE, "batches", p), encoding="utf-8")))
idx = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))

pac = sys.argv[1]
size = int(sys.argv[2]) if len(sys.argv) > 2 else 120
seen, todo = set(), []
for r in idx:
    if r["pac"] != pac:
        continue
    s = r["jp"]
    if s in seen or s in tm:
        continue
    seen.add(s)
    todo.append(s)
base = pac.replace(".pac", "")
for i in range(0, len(todo), size):
    part = todo[i:i + size]
    dst = os.path.join(HERE, "todo_%s_%02d.json" % (base, i // size + 1))
    json.dump(part, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s  %d strings  %d chars" % (os.path.basename(dst), len(part), sum(map(len, part))))
print("total todo", len(todo))
