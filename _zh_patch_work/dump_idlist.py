import os

p = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\text\jpn\jpn_idlist.txt"
s = open(p, "rb").read().decode("utf-16", errors="replace")
lines = s.splitlines()
out = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\jpn_idlist_dump.txt"
with open(out, "w", encoding="utf-8") as f:
    for i, ln in enumerate(lines):
        f.write(f"{i:05d}\t{ln}\n")
print("wrote", out, "lines", len(lines))

import re
jp = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
jlines = [(i, ln) for i, ln in enumerate(lines) if jp.search(ln)]
print("japanese lines:", len(jlines))
out2 = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\jpn_idlist_japanese.txt"
with open(out2, "w", encoding="utf-8") as f:
    for i, ln in jlines:
        f.write(f"{i:05d}\t{ln}\n")
print("wrote", out2)
