# -*- coding: utf-8 -*-
"""Find code that references a string VA (absolute imm32 inside .text)."""
import struct, sys
import pefile
EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
sec = [s for s in pe.sections if s.Name.rstrip(b"\x00") == b".text"][0]
start, size = sec.PointerToRawData, sec.SizeOfRawData
va = ib + sec.VirtualAddress
for a in sys.argv[1:]:
    t = int(a, 16)
    pat = struct.pack("<I", t)
    hits = []
    i = start
    while True:
        i = raw.find(pat, i, start + size)
        if i < 0: break
        hits.append(va + (i - start)); i += 1
    print("%s -> %s" % (a, [hex(h) for h in hits]))
