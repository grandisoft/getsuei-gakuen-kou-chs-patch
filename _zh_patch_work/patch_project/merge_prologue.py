import json
import os
import re
from opencc import OpenCC

PROJ = os.path.dirname(os.path.abspath(__file__))
prologue = json.load(open(os.path.join(PROJ, "prologue_translations.json"), encoding="utf-8"))
user = json.load(open(os.path.join(PROJ, "user_translations.json"), encoding="utf-8"))

cc = OpenCC("s2t")
# Prologue translations override existing; convert to Japanese kanji forms
merged = dict(user)
for k, v in prologue.items():
    merged[k] = cc.convert(v)

json.dump(merged, open(os.path.join(PROJ, "user_translations.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("merged user_translations entries:", len(merged))
