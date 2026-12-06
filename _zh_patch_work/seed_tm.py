# -*- coding: utf-8 -*-
"""Seed the translation memory from the existing prologue/UI translations."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "patch_project"))

PROJ = os.path.join(HERE, "patch_project")
TM = os.path.join(HERE, "tm.json")

index = json.load(open(os.path.join(HERE, "script", "index.json"), encoding="utf-8"))
srcs = {e["jp"] for e in index}

tm = {}
for name in ("user_translations.json", "translations_simplified.json",
             "prologue_final.json", "machine_translations.json"):
    path = os.path.join(PROJ, name)
    if not os.path.exists(path):
        continue
    data = json.load(open(path, encoding="utf-8"))
    for k, v in data.items():
        if k in srcs and v:
            tm[k] = v
if os.path.exists(TM):
    old = json.load(open(TM, encoding="utf-8"))
    old.update(tm)
    tm = old
json.dump(tm, open(TM, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("tm entries:", len(tm), "of", len(srcs), "unique lines")
