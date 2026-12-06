import os
import re
import sys

ROOT = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data"
FILES = [
    r"text\ivy_StringBank.lst",
    r"text\jpn\jpn_idlist.txt",
    r"text\jpn\jpn_glyph.abc",
    r"story\script\scr_00.pac",
    r"story\script\scr_10_1-01.pac",
    r"AE\title\UI_02_title.pac",
    r"text\staff_roll\staff_roll_ak.lst",
]

def hexdump(data, n=192):
    b = data[:n]
    return " ".join(f"{x:02x}" for x in b)

def try_decode(data, enc):
    try:
        return data.decode(enc, errors="replace")
    except Exception as e:
        return f"<decode error {e}>"

for rel in FILES:
    p = os.path.join(ROOT, rel)
    print("=" * 80)
    print(rel, "size=", os.path.getsize(p))
    with open(p, "rb") as f:
        data = f.read()
    print("HEX:", hexdump(data))
    for enc in ("utf-16le", "cp932", "utf-8"):
        s = try_decode(data[:1200], enc)
        printable = "".join(ch if (ch.isprintable() or ch in "\r\n\t") else "." for ch in s)
        print(f"[{enc}]", printable[:600].replace("\n", "\\n"))
