import struct

p = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\text\jpn\jpn_glyph.abc"
d = open(p, "rb").read()
print("size", len(d))
print("first 128:", " ".join(f"{x:02x}" for x in d[:128]))

# Interpret as u16 array and print regions where values look like glyph indices
u = struct.unpack("<%dH" % (len(d)//2), d[:len(d)//2*2])
print("u16 count", len(u))
for start in range(0, 128, 16):
    print(f"u16[{start:04x}]:", " ".join(f"{x:04x}" for x in u[start:start+16]))

# Find longest ascending-by-1 run
best_start = best_len = 0
cur_start = cur_len = 0
for i in range(1, len(u)):
    if u[i] == u[i-1] + 1:
        cur_len += 1
    else:
        if cur_len > best_len:
            best_len, best_start = cur_len, cur_start
        cur_start, cur_len = i, 1
if cur_len > best_len:
    best_len, best_start = cur_len, cur_start
print("longest ascending run:", best_start, best_len, "values", u[best_start], u[best_start+best_len-1])

# Look for sections with values in Unicode JP range
jp_ranges = [(0x3040,0x30ff),(0x4e00,0x9fff),(0xff01,0xff60),(0x3000,0x303f)]
for lo, hi in jp_ranges:
    idxs = [i for i, x in enumerate(u) if lo <= x <= hi]
    print(f"range {lo:04x}-{hi:04x}: count={len(idxs)} first idxs={idxs[:20]} first vals={[hex(u[i]) for i in idxs[:20]]}")

# dump tail
print("last 128:", " ".join(f"{x:02x}" for x in d[-128:]))
