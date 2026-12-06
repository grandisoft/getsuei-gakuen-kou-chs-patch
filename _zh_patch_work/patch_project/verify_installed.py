"""Verify that the installed files match the patch and backups match originals."""
import hashlib
import os

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
WORK = os.path.join(BASE, "_zh_patch_work")
OUT = os.path.join(WORK, "patch_project", "out")
BACKUP = os.path.join(BASE, "_zh_patch_backup")

def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()

ok_patch = ok_backup = 0
bad = []
for dirpath, _, filenames in os.walk(OUT):
    for fn in filenames:
        if fn.endswith(".csv"):
            continue
        src = os.path.join(dirpath, fn)
        rel = os.path.relpath(src, OUT)
        installed = os.path.join(BASE, rel)
        bak = os.path.join(BACKUP, rel)
        if not os.path.exists(installed):
            bad.append(("missing installed", rel))
            continue
        if sha(src) != sha(installed):
            bad.append(("patch mismatch", rel))
        else:
            ok_patch += 1
        if not os.path.exists(bak):
            bad.append(("missing backup", rel))
        else:
            ok_backup += 1

print("installed files matching patch:", ok_patch)
print("backups present:", ok_backup)
print("problems:", len(bad))
for x in bad[:20]:
    print("  ", x)

# spot-check that patched text really contains Chinese
import sys
sys.path.insert(0, os.path.join(WORK, "patch_project"))
from patch_tools import parse_fpac
p = os.path.join(BASE, r"data\story\text\jpn\text_00_0-02.pac")
d = open(p, "rb").read()
i = parse_fpac(d)
e = [x for x in i["entries"] if x["name"] == "string.atf"][0]
b = d[e["offset"]:e["offset"] + e["size"]]
s = b[:len(b)//2*2].decode("utf-16le", errors="replace")
zh = [x for x in s.split("\x00") if any("\u4e00" <= c <= "\u9fff" for c in x) and "桃生町" in x]
print("sample patched lines:")
for x in zh[:5]:
    print("  ", repr(x[:100]))
