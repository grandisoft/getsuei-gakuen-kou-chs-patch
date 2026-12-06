import os
import re

base = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work\extracted"
for fn in ["scr_00.pac__00.bin", "scr_10_1-01.pac__10_1-01.bin", "scr_10_1-01.pac__10_1-01_File.bin"]:
    p = os.path.join(base, fn)
    d = open(p, "rb").read()
    print("=" * 80)
    print(fn, "size", len(d))
    # ASCII strings
    ss = re.findall(rb"[ -~]{4,}", d)
    print("ascii strings:", len(ss))
    for s in ss[:120]:
        print("  ", s.decode("ascii", "replace"))
    # UTF-16LE ASCII strings
    ss2 = re.findall(rb"(?:[ -~]\x00){4,}", d)
    print("utf16 ascii strings:", len(ss2))
    for s in ss2[:120]:
        print("  ", s.decode("utf-16le", "replace"))
