"""Per-archive font charset extraction.

font.abc layout (discovered):
   [header  ~42 bytes]  (WSA floats: size, ?, ?, cell)
   [u16 table]          index = codepoint, value = glyph id (0 = absent)
   [glyph records]      N records of ~40 bytes (metrics; not needed here)

The table is 65536 entries in most archives, but the header size varies,
so we locate it by scoring candidate offsets against the archive text.
"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patch_tools import parse_fpac

TEXT_DIR = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn"
GRID = 42.666666666666664


def load_entries(path):
    raw = open(path, "rb").read()
    info = parse_fpac(raw)
    return raw, info, {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}


def grid_size(hip):
    w, h = struct.unpack("<HH", hip[12:16])
    if w == 0 or h == 0:
        return 0, 0, 0
    cols = int(round(w / GRID))
    rows = int(round(h / GRID))
    return cols, rows, cols * rows


def find_table(abc, chars, nglyph):
    """Return (offset, table) for the codepoint->glyph table."""
    best = (0, -1)
    limit = min(len(abc) - 2 * 0x10000, 4096)
    if limit <= 0:
        limit = min(len(abc) - 2, 4096)
    for p in range(0, max(limit, 2), 2):
        end = p + 2 * 0x10000
        if end > len(abc):
            break
        hit = 0
        for cp in chars:
            v = struct.unpack("<H", abc[p + 2 * cp: p + 2 * cp + 2])[0]
            if 0 < v <= max(nglyph, 1):
                hit += 1
        score = hit / max(len(chars), 1)
        if score > best[1]:
            best = (p, score)
    p = best[0]
    if p + 2 * 0x10000 <= len(abc):
        table = struct.unpack("<65536H", abc[p:p + 131072])
    else:
        n = (len(abc) - p) // 2
        table = struct.unpack("<%dH" % n, abc[p:p + 2 * n])
    return p, table, best[1]


def archive_info(path):
    raw, info, blobs = load_entries(path)
    abc = blobs["font.abc"]
    hip = blobs["font.hip"]
    cols, rows, nglyph = grid_size(hip)
    atf = blobs["string.atf"]
    text = atf[: len(atf) // 2 * 2].decode("utf-16le", errors="replace")
    chars = {ord(c) for c in text if ord(c) > 0x1F and c != "\ufffd"}
    p, table, score = find_table(abc, chars, nglyph)
    supported = {cp for cp, g in enumerate(table) if g}
    return {
        "cols": cols, "rows": rows, "nglyph": nglyph,
        "table_offset": p, "score": score,
        "chars": chars, "supported": supported, "table": table,
    }


if __name__ == "__main__":
    import glob
    files = sorted(glob.glob(os.path.join(TEXT_DIR, "*.pac")))
    tot = 0
    bad = 0
    for f in files:
        try:
            d = archive_info(f)
        except Exception as e:
            print("ERR", os.path.basename(f), e)
            continue
        miss = len(d["chars"] - d["supported"])
        tot += 1
        if miss:
            bad += 1
        print(f"{os.path.basename(f):28s} grid={d['cols']}x{d['rows']} "
              f"glyphs={d['nglyph']:4d} off={d['table_offset']:4d} "
              f"score={d['score']:.2f} supported={len(d['supported']):4d} "
              f"textchars={len(d['chars']):4d} missing={miss}")
    print("files", tot, "with-missing", bad)
