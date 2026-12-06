import os
import struct
from PIL import Image

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"

for label, path in [
    ("global", r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\text\jpn\jpn_glyph.hip"),
    ("cmn_fullimg", os.path.join(WORK, "cmn_fullimg.pac")),
]:
    if label == "cmn_fullimg":
        # nested FPAC: extract Font00.hip
        import sys
        sys.path.insert(0, os.path.join(WORK, "patch_project"))
        from patch_tools import parse_fpac
        raw = open(path, "rb").read()
        info = parse_fpac(raw)
        e = info["entries"][0]
        inner = raw[e["offset"]:e["offset"]+e["size"]]
        info2 = parse_fpac(inner)
        e2 = info2["entries"][0]
        d = inner[e2["offset"]:e2["offset"]+e2["size"]]
        print(label, "inner name", e2["name"], "size", len(d))
        print(" ".join(f"{x:02x}" for x in d[:64]))
        path2 = os.path.join(WORK, "Font00.hip")
        open(path2, "wb").write(d)
    else:
        d = open(path, "rb").read()
        print(label, "size", len(d))

    if d[:4] == b"HIP\0":
        ver, count, total, unk, w, h, unk2, unk3 = struct.unpack_from("<8I", d, 4)
        print("  HIP fields:", hex(ver), count, total, hex(unk), w, h, hex(unk2), hex(unk3))
        payload = d[32:]
        print("  payload", len(payload), "w*h", w*h, "ratio", len(payload)/(w*h) if w*h else 0)
        # try 8-bit grayscale at width w
        if w > 0 and len(payload) >= w:
            hh = min(h, len(payload)//w)
            img = Image.frombytes("L", (w, hh), payload[:w*hh])
            out = os.path.join(WORK, f"hip_view_{label}.png")
            img.save(out)
            print("  saved", out, img.size)
    else:
        print("  non-HIP header:", " ".join(f"{x:02x}" for x in d[:32]))
