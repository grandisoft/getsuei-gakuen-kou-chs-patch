import os
import struct

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"

files = {
    "global_abc": os.path.join(WORK, "font_jpn_glyph_abc") if os.path.exists(os.path.join(WORK, "font_jpn_glyph_abc")) else r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\text\jpn\jpn_glyph.abc",
    "scene_abc": os.path.join(WORK, "font_font_abc"),
}

for label, p in files.items():
    if not os.path.exists(p):
        print(label, "missing", p)
        continue
    d = open(p, "rb").read()
    print("=" * 70)
    print(label, p, "size", len(d))
    for base in (0, 1, 2, 14, 16):
        if base + 2 > len(d):
            continue
        u = struct.unpack("<%dH" % ((len(d)-base)//2), d[base:base+(len(d)-base)//2*2])
        nz = sum(1 for x in u if x)
        # find runs of consecutive integers
        runs = []
        start = 0
        for i in range(1, min(len(u), 3000)):
            if u[i] == u[i-1] + 1:
                pass
            else:
                if i - start >= 8 and u[start] < 200:
                    runs.append((start, i-start, u[start], u[i-1]))
                start = i
        if len(runs) >= 1:
            print(" base", base, "nonzero", nz, "runs", runs[:8])
            for st, ln, v0, v1 in runs[:2]:
                print("   at u16[%d] len %d values %d..%d" % (st, ln, v0, v1))
