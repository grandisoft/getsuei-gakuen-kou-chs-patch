"""Convert Simplified Chinese translations to Japanese kanji forms.

Japanese fonts contain traditional/kyuujitai forms, so converting
simplified -> traditional maximizes glyph coverage.
"""
import json
import os
import sys

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
PROJ = os.path.join(WORK, "patch_project")
sys.path.insert(0, PROJ)

from opencc import OpenCC

# s2t: Simplified Chinese -> Traditional Chinese (closest to Japanese font)
cc = OpenCC("s2t")

mt = json.load(open(os.path.join(PROJ, "machine_translations.json"), encoding="utf-8"))

# Load curated terms
from terms import ALL_TERMS

all_src = dict(ALL_TERMS)
all_src.update(mt)

converted = {}
for src, dst in all_src.items():
    converted[src] = cc.convert(dst)

out = os.path.join(PROJ, "user_translations.json")
json.dump(converted, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("saved", out, "entries", len(converted))
for k in list(converted)[:10]:
    print("  ", all_src[k], "=>", converted[k])
