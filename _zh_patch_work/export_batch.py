# -*- coding: utf-8 -*-
"""Export strings that still need translation, in script order."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
tm = json.load(open(os.path.join(HERE, "tm.json"), encoding="utf-8"))
for p in os.listdir(os.path.join(HERE, "batches")):
    if p.endswith(".json"):
        tm.update(json.load(open(os.path.join(HERE, "batches", p), encoding="utf-8")))
idx = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))

for pac in sys.argv[1:]:
    seen = set()
    todo = []
    for r in idx:
        if r["pac"] != pac:
            continue
        s = r["jp"]
        if s in seen or s in tm:
            continue
        seen.add(s)
        todo.append(s)
    dst = os.path.join(HERE, "todo_%s.json" % pac.replace(".pac", ""))
    json.dump(todo, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s -> %s  (%d strings, %d chars)"
          % (pac, os.path.basename(dst), len(todo), sum(map(len, todo))))
