import struct

def parse(path):
    d = open(path, "rb").read()
    hdr, total, count = struct.unpack_from("<III", d, 4)
    pos = hdr
    for i in range(count):
        off = 0x20 + i*0x30
        name = d[off:off+0x28].split(b"\0",1)[0].decode("ascii")
        size, crc = struct.unpack_from("<II", d, off+0x28)
        yield name, d[pos:pos+size], crc
        pos += size

def crc_reflected(data, poly, init, final):
    c = init & 0xffffffff
    for b in data:
        c ^= b
        for _ in range(8):
            if c & 1:
                c = (c >> 1) ^ poly
            else:
                c >>= 1
            c &= 0xffffffff
    return (c ^ final) & 0xffffffff

def crc_normal(data, poly, init, final):
    c = init & 0xffffffff
    for b in data:
        c ^= (b << 24) & 0xffffffff
        for _ in range(8):
            if c & 0x80000000:
                c = ((c << 1) ^ poly) & 0xffffffff
            else:
                c = (c << 1) & 0xffffffff
    return (c ^ final) & 0xffffffff

def fnv1a(data):
    h=0x811c9dc5
    for b in data:
        h=((h^b)*0x01000193)&0xffffffff
    return h

def djb2(data):
    h=5381
    for b in data:
        h=((h*33)+b)&0xffffffff
    return h

def sdbm(data):
    h=0
    for b in data:
        h=(b+(h<<6)+(h<<16)-h)&0xffffffff
    return h

paths = [
    r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn\text_10_1-01.pac",
    r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\script\scr_00.pac",
]
polys = [0x04C11DB7,0x1EDC6F41,0xA833982B,0x814141AB,0x000000AF]
for path in paths:
    print("="*70, path)
    for name, blob, crc in parse(path):
        found=[]
        for poly in polys:
            for init in [0, 0xffffffff, 0x1d0f, 0x1234]:
                for final in [0, 0xffffffff]:
                    for fn, label in [(crc_reflected,"ref"),(crc_normal,"norm")]:
                        v=fn(blob,poly,init,final)
                        if v==crc:
                            found.append((label,hex(poly),hex(init),hex(final)))
        for fn,label in [(fnv1a,"fnv1a"),(djb2,"djb2"),(sdbm,"sdbm")]:
            if fn(blob)==crc: found.append((label,))
        print(name, "stored", hex(crc), "found", found)
