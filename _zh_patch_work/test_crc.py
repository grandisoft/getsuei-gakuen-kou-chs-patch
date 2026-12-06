import struct, zlib, binascii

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

for path in [
    r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\text\jpn\text_10_1-01.pac",
    r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-\data\story\script\scr_00.pac",
]:
    print("="*70, path)
    for name, blob, crc in parse(path):
        nb = name.encode("ascii")
        cands = {
            "zlib(data)": zlib.crc32(blob)&0xffffffff,
            "zlib(name+data)": zlib.crc32(nb+blob)&0xffffffff,
            "zlib(data+name)": zlib.crc32(blob+nb)&0xffffffff,
            "adler(data)": zlib.adler32(blob)&0xffffffff,
            "crc32_old(data)": binascii.crc32(blob)&0xffffffff,
            "sum": sum(blob)&0xffffffff,
            "xor": 0,
        }
        x=0
        for b in blob: x ^= b
        cands["xor"]=x
        print(name, "stored", hex(crc))
        for k,v in cands.items():
            if v==crc:
                print("  MATCH", k, hex(v))
        print("  zlib", hex(cands['zlib(data)']), "adler", hex(cands['adler(data)']))
