import os

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
phrase = "朝靄が立ちこめる桃生町の景色。"
needles = [phrase.encode("utf-16le"), phrase.encode("cp932")]
for dirpath, _, filenames in os.walk(ROOT):
    if "_zh_patch_work" in dirpath:
        continue
    for fn in filenames:
        p = os.path.join(dirpath, fn)
        try:
            sz = os.path.getsize(p)
            if sz > 200 * 1024 * 1024:
                continue
            d = open(p, "rb").read()
        except Exception:
            continue
        for needle in needles:
            i = d.find(needle)
            if i >= 0:
                print(os.path.relpath(p, ROOT), "needle", "utf16" if needle == needles[0] else "sjis", "at", i, "size", sz)
