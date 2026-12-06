import sys, os, struct, collections
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"


class GlobFont:
    """data/text/jpn/jpn_glyph.abc + .hip (HIP container, 2048x2048 page 0)."""

    def __init__(self, abcp, hipp):
        self.abc = open(abcp, 'rb').read()
        d = open(hipp, 'rb').read()
        self.he = 22
        self.rs = 137022
        self.table = np.frombuffer(self.abc[self.he:self.rs], dtype=np.uint16).copy()
        self.n = (self.rs - self.he) // 2
        self.count = (len(self.abc) - self.rs - 8) // 24
        self.img = self._decode(d)

    @staticmethod
    def _decode(d):
        off = 0x20
        total = 2048 * 2048
        out = bytearray(); n = 0
        while n < total:
            pkt = d[off]; off += 1
            c = (pkt & 0x7F) + 1
            if pkt & 0x80:
                out += bytes([d[off]]) * c; off += 1
            else:
                out += d[off:off + c]; off += c
            n += c
        return np.frombuffer(bytes(out[:total]), dtype=np.uint8).reshape(2048, 2048)

    def gid(self, ch):
        cp = ord(ch)
        return int(self.table[cp]) if cp < self.n else 0

    def quad(self, g):
        o = self.rs + g * 24
        if o + 16 > len(self.abc):
            return None
        x0, y0, x1, y1 = struct.unpack_from('<4f', self.abc, o)
        if not (0 <= x0 < x1 <= 1.02 and 0 <= y0 < y1 <= 1.02):
            return None
        return (x0, y0, x1, y1)

    def has(self, ch):
        g = self.gid(ch)
        if not (0 < g < self.count):
            return False
        q = self.quad(g)
        if not q:
            return False
        x0, y0, x1, y1 = [int(v * 2048) for v in q]
        sub = self.img[y0:y1, x0:x1]
        return sub.size > 0 and sub.max() > 0


def scene_font(name):
    raw = open(G + "/_zh_patch_backup/data/story/text/jpn/" + name, 'rb').read()
    i = parse_fpac(raw)
    b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in i["entries"]}
    return bb.Font(b["font.abc"], b["font.hip"])


from patch_tools import is_clean_japanese


def is_text(s):
    return len(s) > 1 and is_clean_japanese(s)


sc = scene_font("text_00_0-02.pac")
gl = GlobFont(G + "/data/text/jpn/jpn_glyph.abc", G + "/data/text/jpn/jpn_glyph.hip")
print("scene font: count=%d refs=%d   glob font: n=%d count=%d" % (sc.count, sc.table.max() + 1, gl.n, gl.count))

raw = open(G + "/_zh_patch_backup/data/story/text/jpn/text_00_0-02.pac", 'rb').read()
i = parse_fpac(raw)
b = {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in i["entries"]}
jp = [s for s in b["string.atf"].decode("utf-16le", "replace").split("\x00") if is_text(s)]
jpchars = set("".join(jp)) - set("\r\n")
print("dialogue lines=%d distinct chars=%d" % (len(jp), len(jpchars)))

for tag, f in (("scene", sc), ("global", gl)):
    ok = {c for c in jpchars if f.has(c)}
    print("  %-6s covers %d/%d = %.1f%%  missing=%s"
          % (tag, len(ok), len(jpchars), 100.0 * len(ok) / len(jpchars),
             "".join(sorted(jpchars - ok))[:50]))
