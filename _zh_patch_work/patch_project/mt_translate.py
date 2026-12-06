"""Machine-translate a small opening subset via the free MyMemory API.

This is deliberately capped at the anonymous daily quota (~5000 chars).
"""
import json
import os
import re
import time
import urllib.parse
import urllib.request

CORPUS = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\corpus\all_japanese.json"
OUT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\patch_project\machine_translations.json"
TARGET_FILES = {"text_00_0-01.pac", "text_00_0-02.pac"}
LIMIT_CHARS = 4700

JP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
CTRL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ufff0-\uffff]")

records = json.load(open(CORPUS, encoding="utf-8"))
targets = []
for f in records:
    if f["file"] not in TARGET_FILES:
        continue
    for r in f["records"]:
        t = r["text"]
        if len(t) < 4 or len(t.encode("utf-8")) > 450:
            continue
        if not JP.search(t) or CTRL.search(t):
            continue
        if t not in [x[0] for x in targets]:
            targets.append((t, 0))
print("candidate strings:", len(targets))

translations = {}
used = 0
for i, (src, _) in enumerate(targets):
    if used + len(src) > LIMIT_CHARS:
        print("quota cap reached at", i, "used", used)
        break
    url = "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({
        "q": src, "langpair": "ja|zh-CN",
    })
    try:
        with urllib.request.urlopen(url, timeout=20) as resp:
            data = json.load(resp)
        dst = data["responseData"]["translatedText"]
        if not dst or data.get("quotaFinished"):
            print("quota finished at", i)
            break
        translations[src] = dst
        used += len(src)
    except Exception as e:
        print("error at", i, type(e).__name__, str(e)[:100])
        break
    if (i + 1) % 25 == 0:
        print("translated", i + 1, "used chars", used)
    time.sleep(0.08)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(translations, f, ensure_ascii=False, indent=1)
print("saved", OUT, "entries", len(translations), "chars", used)
