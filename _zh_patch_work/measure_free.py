import sys, os
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"
NAMES = ["text_00_0-02.pac", "text_00_0-03.pac", "text_10_1-01.pac", "text_10_1-02.pac"]

for NAME in NAMES:
    raw = open(G + "/_zh_patch_backup/data/story/text/jpn/" + NAME, 'rb').read()
    i = parse_fpac(raw)
    b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in i["entries"]}
    f = bb.Font(b["font.abc"], b["font.hip"])
    img = f.img
    nz = img > 0
    ys, xs = np.where(nz)
    print("== %s atlas=%dx%d used gids=%d" % (NAME, f.aw, f.ah, int(f.table.max()) + 1))
    print("   content bbox y=%d..%d  x=%d..%d   nonzero=%d (%.1f%%)"
          % (ys.min(), ys.max(), xs.min(), xs.max(), nz.sum(), 100.0 * nz.sum() / nz.size))
    # per 50px band fill
    bands = []
    H = f.ah
    for y in range(0, H, 50):
        cnt = int(nz[y:y + 50].sum())
        bands.append(cnt)
    print("   band fill (50px):", bands)
    # free width available in the empty bottom part
    y_last = ys.max()
    print("   rows fully empty below y=%d: %d rows -> capacity %d px"
          % (y_last, H - 1 - y_last, (H - 1 - y_last) // 50 * f.aw))
    # free slots in abc: gids with zero quad
    free = [g for g in range(f.count) if f.quad(g) is None]
    print("   free glyph slots: %d" % len(free))
