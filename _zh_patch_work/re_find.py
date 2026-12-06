# -*- coding: utf-8 -*-
"""List ASCII strings in the exe matching a pattern, with VA."""
import re, sys
import pefile
EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.PointerToRawData, s.SizeOfRawData, ib + s.VirtualAddress) for s in pe.sections]
def off2va(off):
    for p, sz, v in secs:
        if p <= off < p + sz:
            return v + (off - p)
pat = re.compile(sys.argv[1].encode())
for m in pat.finditer(raw):
    s = raw[m.start():m.start() + 64].split(b"\x00")[0]
    print("0x%08x  %r" % (off2va(m.start()), s))
