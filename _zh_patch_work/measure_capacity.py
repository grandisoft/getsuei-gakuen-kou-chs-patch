import sys, os, struct
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"
PACS = ["text_00_0-02.pac", "text_00_0-03.pac", "text_00_0-04.pac",
        "text_10_1-01.pac", "text_10_1-02.pac", "text_10_1-04.pac", "text_10_1-08.pac"]

for NAME in PACS:
    p = G + "/_zh_patch_backup/data/story/text/jpn/" + NAME
    if not os.path.exists(p):
        print("missing", NAME); continue
    raw = open(p, 'rb').read()
    i = parse_fpac(raw)
    b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in i["entries"]}
    f = bb.Font(b["font.abc"], b["font.hip"])
    used_max = int(f.table.max())
    # per-band used width from the used glyphs only
    bands = {}
    for g in range(used_max + 1):
        r = f._rect(g)
        if not r:
            continue
        band = r[1] // 50
        bands.setdefault(band, []).append((r[0], r[2]))
    slack = 0
    for band in sorted(bands):
        mx = max(x1 for x0, x1 in bands[band])
        slack += f.aw - mx
        # also inter-glyph gaps are contiguous only at the right; ignore
    empty_rows = (f.ah - (max(bands) + 1) * 50) // 50 if bands else 0
    tail = empty_rows * f.aw
    print("%-18s atlas=%dx%d used=%d bands=%d tail_rows=%d slack=%d tail=%d total=%d  (44px each -> %d glyphs)"
          % (NAME, f.aw, f.ah, used_max + 1, len(bands), empty_rows, slack, tail,
             slack + tail, (slack + tail) // 44))
