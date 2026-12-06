import json
import os
import re

PROJ = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\patch_project"
t = json.load(open(os.path.join(PROJ, "prologue_translations.json"), encoding="utf-8"))
over = []
for s, v in t.items():
    a = len(s.encode("utf-16le"))
    b = len(v.encode("utf-16le"))
    if b > a:
        over.append((a, b, s, v))
print("prologue translations longer than source:", len(over))
for a, b, s, v in over:
    print(a, "->", b, repr(s[:60]), "=>", repr(v[:60]))
