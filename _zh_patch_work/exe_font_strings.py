import os
import re

exe = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\Getsuei.exe"
d = open(exe, "rb").read()
print("size", len(d))

patterns = [b"font", b"Font", b"FONT", b"glyph", b"Glyph", b".ttf", b".TTF", b"hip", b"HIP", b"abc", b"ABC", b"jpn_glyph", b"WSA", b"atf", b"ATF"]
for p in patterns:
    idxs = []
    start = 0
    while len(idxs) < 12:
        i = d.find(p, start)
        if i < 0:
            break
        idxs.append(i)
        start = i + 1
    print(p, "count sample", len(idxs), idxs[:8])

# ascii strings containing font/glyph
ss = re.findall(rb"[ -~]{4,}", d)
hits = [s for s in ss if b"font" in s.lower() or b"glyph" in s.lower() or b".ttf" in s.lower()]
print("ascii hits:", len(hits))
for s in hits[:80]:
    print("  ", s.decode("ascii", "replace"))

# utf16 strings containing font/glyph
ss2 = re.findall(rb"(?:[ -~]\x00){4,}", d)
hits2 = [s for s in ss2 if b"f\x00o\x00n\x00t\x00" in s.lower() or b"g\x00l\x00y\x00p\x00h\x00" in s.lower()]
print("utf16 hits:", len(hits2))
for s in hits2[:60]:
    print("  ", s.decode("utf-16le", "replace"))
