import os
from PIL import Image

WORK = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\_zh_patch_work"
d = open(r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\text\jpn\jpn_glyph.hip", "rb").read()
payload = d[32:]
print("payload", len(payload), "div3", len(payload) % 3)

for w in (2048, 1024, 512, 256, 128, 64):
    for off in (0, 2169):
        n = len(payload) - off
        if n % 3:
            continue
        npix = n // 3
        if npix < w:
            continue
        h = npix // w
        if h > 2000:
            continue
        img = Image.frombytes("RGB", (w, h), payload[off:off+w*h*3])
        out = os.path.join(WORK, f"hip_try_w{w}_o{off}.png")
        img.save(out)
        print("saved", out, img.size)
