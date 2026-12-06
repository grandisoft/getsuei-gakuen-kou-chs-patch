# -*- coding: utf-8 -*-
import sys
import pefile
EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.PointerToRawData, s.SizeOfRawData, ib + s.VirtualAddress) for s in pe.sections]
def va2off(va):
    for p, sz, v in secs:
        if v <= va < v + sz:
            return p + (va - v)
for a in sys.argv[1:]:
    va = int(a, 16); off = va2off(va)
    s = raw[off:off + 200].split(b"\x00")[0]
    print("0x%x -> %r" % (va, s))
