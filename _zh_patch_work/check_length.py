import json
import os
import sys

PROJ = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\patch_project"
t = json.load(open(os.path.join(PROJ, "user_translations.json"), encoding="utf-8"))
data = json.load(open(os.path.join(PROJ, "prologue_full.json"), encoding="utf-8"))

over = []
for f in data:
    for r in f["records"]:
        s = r["text"]
        if s in t:
            a = len(s.encode("utf-16le"))
            b = len(t[s].encode("utf-16le"))
            if b > a:
                over.append((f["file"], r["idx"], a, b, s, t[s]))

print("translations longer than source:", len(over))
for x in over[:80]:
    print(x[0], x[1], x[2], "->", x[3], repr(x[4][:50]), "=>", repr(x[5][:50]))
