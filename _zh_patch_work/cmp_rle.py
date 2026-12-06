import sys, os, struct, io
sys.path.insert(0, '.'); sys.path.insert(0, 'patch_project')
import build_baked as bb, numpy as np
from PIL import Image
from patch_tools import parse_fpac

G = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-"
NAME = "text_00_0-02.pac"

def blobs(p):
    raw = open(p, 'rb').read(); info = parse_fpac(raw)
    return {e["name"]: raw[e["offset"]:e["offset"] + e["size"]] for e in info["entries"]}

o = blobs(G + "/_zh_patch_backup/data/story/text/jpn/" + NAME)
n = blobs("out/zh_installed/" + NAME)


def stats(tag, hip):
    p = bb.tga_parts(hip)
    w, h = p["w"], p["h"]; off = p["data_off"]; total = w * h
    cnt = 0; cross = 0; maxrun = 0; runs = {}
    while cnt < total and off < len(hip):
        pkt = hip[off]; off += 1
        c = (pkt & 0x7F) + 1
        if pkt & 0x80:
            off += 1
            maxrun = max(maxrun, c)
        else:
            off += c
        a = cnt // w; b = (cnt + c - 1) // w
        if a != b:
            cross += 1
        runs[c] = runs.get(c, 0) + 1
        cnt += c
    n_pkt = sum(runs.values())
    print("%-5s pixels=%d packets=%d cross_row=%d maxrun=%d avg=%.2f end=%d/%d"
          % (tag, cnt, n_pkt, cross, maxrun, cnt / n_pkt, off, len(hip)))


stats("orig", o["font.hip"])
stats("new ", n["font.hip"])

# our decode
io_ = bb.tga_decode(o["font.hip"])
in_ = bb.tga_decode(n["font.hip"])
print("our decode shapes", io_.shape, in_.shape, "max", io_.max(), in_.max())

# independent decode via Pillow (strip 26-byte footer first, Pillow handles both)
def pil(hip):
    im = Image.open(io.BytesIO(hip)); im.load()
    return im

po = pil(o["font.hip"]); pn = pil(n["font.hip"])
print("pillow orig mode=%s size=%s" % (po.mode, po.size))
print("pillow new  mode=%s size=%s" % (pn.mode, pn.size))
ao = np.array(po); an = np.array(pn)
print("pillow vs our decode: orig equal=%s  new equal=%s" % (np.array_equal(ao, io_), np.array_equal(an, in_)))
print("nonzero: orig ours=%d pillow=%d | new ours=%d pillow=%d"
      % (int((io_ > 0).sum()), int((ao > 0).sum()), int((in_ > 0).sum()), int((an > 0).sum())))
# vertical orientation check
print("orig ours==pillow flipped:", np.array_equal(io_, ao[::-1]))
print("new  ours==pillow flipped:", np.array_equal(in_, an[::-1]))
