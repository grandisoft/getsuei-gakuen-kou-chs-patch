import json
import os
import sys

PROJ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJ)
from prologue_manual import PROLOGUE_TRANSLATIONS

data = json.load(open(os.path.join(PROJ, "prologue_full.json"), encoding="utf-8"))
src_all = {r["text"] for f in data for r in f["records"]}

# Only meaningful segments: contain Japanese hiragana/katakana/kanji
import re
JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
meaningful = {s for s in src_all if JP.search(s) and not any("\u3100" <= c <= "\u33ff" for c in s)}

keys = set(PROLOGUE_TRANSLATIONS)
print("translation entries:", len(keys))
print("meaningful source segments:", len(meaningful))
print("matched:", len(keys & meaningful))
print("unmatched keys:", len(keys - meaningful))
for k in sorted(keys - meaningful):
    print("  UNMATCHED:", repr(k[:120]))
print("untranslated meaningful segments:", len(meaningful - keys))
for k in sorted(meaningful - keys):
    if len(k) > 5:
        print("  MISSING:", repr(k[:120]))
