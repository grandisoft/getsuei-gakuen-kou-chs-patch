import csv
import json
import os
import shutil

from patch_tools import patch_text_pac_file, patch_utf16_text_file
from terms import ALL_TERMS, UI_TRANSLATIONS, BGM_TRANSLATIONS, CAST_TRANSLATIONS

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
PROJ = os.path.join(BASE, r"_zh_patch_work\patch_project")
OUT = os.path.join(PROJ, "out")
BACKUP = os.path.join(PROJ, "backup")
TEXT_DIR = os.path.join(BASE, r"data\story\text\jpn")
os.makedirs(OUT, exist_ok=True)
os.makedirs(BACKUP, exist_ok=True)


def pristine(rel):
    """Return the original file path, preferring the saved backup."""
    saved = os.path.join(BACKUP, rel)
    if os.path.exists(saved):
        return saved
    return os.path.join(BASE, rel)


def load_json(name):
    path = os.path.join(PROJ, name)
    if os.path.exists(path):
        return json.load(open(path, encoding="utf-8"))
    return {}


translations = dict(ALL_TERMS)
translations.update(load_json("machine_translations.json"))
translations.update(load_json("user_translations.json"))

# 1) UI / system string bank
src_ui = pristine(r"data\text\jpn\jpn_idlist.txt")
dst_ui = os.path.join(OUT, r"data\text\jpn\jpn_idlist.txt")
bak_ui = os.path.join(BACKUP, r"data\text\jpn\jpn_idlist.txt")
os.makedirs(os.path.dirname(bak_ui), exist_ok=True)
if not os.path.exists(bak_ui):
    shutil.copy2(src_ui, bak_ui)
ui_trans = {}
for d in (UI_TRANSLATIONS, BGM_TRANSLATIONS, CAST_TRANSLATIONS):
    for src in d:
        ui_trans[src] = translations.get(src, d[src])
n_ui = patch_utf16_text_file(src_ui, dst_ui, ui_trans)

# 2) All dialogue archives; only emit files whose content actually changed.
stats = {"changed": 0, "truncated": 0}
changed_files = []
for fn in sorted(os.listdir(TEXT_DIR)):
    if not fn.lower().endswith(".pac"):
        continue
    src = pristine(os.path.join(r"data\story\text\jpn", fn))
    dst = os.path.join(OUT, r"data\story\text\jpn", fn)
    bak = os.path.join(BACKUP, r"data\story\text\jpn", fn)
    before = {"changed": 0, "truncated": 0}
    tmp = os.path.join(OUT, fn + ".tmp")
    patch_text_pac_file(src, tmp, translations, before)
    if before["changed"] == 0:
        os.remove(tmp)
        continue
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    if not os.path.exists(bak):
        shutil.copy2(src, bak)
    os.replace(tmp, dst)
    stats["changed"] += before["changed"]
    stats["truncated"] += before["truncated"]
    changed_files.append((fn, before["changed"]))

# 3) Translation table for review / further editing
csv_path = os.path.join(OUT, "translations_applied.csv")
with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["source_ja", "translation_zh", "origin"])
    for src, dst in translations.items():
        if src in ALL_TERMS:
            origin = "term"
        elif src in load_json("machine_translations.json"):
            origin = "machine"
        else:
            origin = "user"
        w.writerow([src, dst, origin])

print("UI lines changed:", n_ui)
print("ATF strings changed:", stats["changed"], "truncated:", stats["truncated"])
print("dialogue files patched:", len(changed_files))
for fn, n in changed_files:
    print("  ", fn, n)
print("output:", OUT)
