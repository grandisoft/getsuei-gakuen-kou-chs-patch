# -*- coding: utf-8 -*-
"""Locate the font.abc parser: search the exe for the header float constants."""
import struct, sys
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase

def off2va(off):
    for s in pe.sections:
        if s.PointerToRawData <= off < s.PointerToRawData + s.SizeOfRawData:
            return ib + s.VirtualAddress + (off - s.PointerToRawData)

def va2off(va):
    rva = va - ib
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.Misc_VirtualSize:
            return s.PointerToRawData + (rva - s.VirtualAddress)

text = [s for s in pe.sections if s.Name.rstrip(b"\x00") == b".text"][0]
tstart = text.PointerToRawData
tend = tstart + text.SizeOfRawData
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True

vals = [13.208770751953125, 49.0, 42.0]
for v in vals:
    pat = struct.pack("<f", v)
    hits = []
    i = 0
    while True:
        i = raw.find(pat, i)
        if i < 0: break
        hits.append(i); i += 1
    print("float %r -> %d hits" % (v, len(hits)))
    for h in hits[:12]:
        va = off2va(h)
        # find code xrefs: absolute operand equal to va
        pat4 = struct.pack("<I", va)
        xr = []
        j = tstart
        while True:
            j = raw.find(pat4, j, tend)
            if j < 0: break
            xr.append(off2va(j)); j += 1
        print("   0x%x va=0x%x code_xrefs=%s" % (h, va, [hex(x) for x in xr[:8]]))
