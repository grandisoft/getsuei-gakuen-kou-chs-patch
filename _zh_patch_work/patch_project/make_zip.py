import os
import zipfile

BASE = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
PROJ = os.path.join(BASE, "patch_project")
OUT = os.path.join(PROJ, "out")
ZIP = os.path.join(BASE, "Getsuei_kou_zh_patch_partial.zip")

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for name in [
        "README.md", "install_patch.py", "build_patch.py", "patch_tools.py",
        "terms.py", "mt_translate.py", "verify_patch.py", "machine_translations.json",
        "user_translations.json",
    ]:
        p = os.path.join(PROJ, name)
        if os.path.exists(p):
            z.write(p, "patch_project/" + name)
    for dirpath, _, filenames in os.walk(OUT):
        for fn in filenames:
            p = os.path.join(dirpath, fn)
            z.write(p, os.path.relpath(p, PROJ))
    corpus = os.path.join(BASE, "corpus", "all_japanese.txt")
    if os.path.exists(corpus) and os.path.getsize(corpus) < 20 * 1024 * 1024:
        z.write(corpus, "corpus/all_japanese.txt")

print(ZIP, os.path.getsize(ZIP))
