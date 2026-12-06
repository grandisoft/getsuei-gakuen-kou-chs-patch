# -*- coding: utf-8 -*-
"""Find the code that mentions a string, then disassemble a window around it."""
import struct, sys
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_32

EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.PointerToRawData, s.SizeOfRawData, ib + s.VirtualAddress, s.Misc_VirtualSize, s.Name.rstrip(b"\x00")) for s in pe.sections]

def off2va(off):
    for p, sz, va, vs, nm in secs:
        if p <= off < p + sz:
            return va + (off - p)

def va2off(va):
    for p, sz, v, vs, nm in secs:
        if v <= va < v + max(vs, sz):
            return p + (va - v)

text = [s for s in secs if s[4] == b".text"][0]
tstart, tsize, tva = text[0], text[1], text[2]
md = Cs(CS_ARCH_X86, CS_MODE_32); md.detail = True

target = sys.argv[1].encode("ascii")
i = raw.find(target)
while i >= 0:
    va = off2va(i)
    pat4 = struct.pack("<I", va)
    xr = []
    j = tstart
    while True:
        j = raw.find(pat4, j, tstart + tsize)
        if j < 0: break
        xr.append(off2va(j)); j += 1
    print("string %r at va=0x%x  xrefs=%s" % (target, va, [hex(x) for x in xr]))
    for x in xr:
        print("  --- window around 0x%x" % x)
        start = va2off(x - 0x180)
        code = raw[start:start + 0x400]
        for ins in md.disasm(code, off2va(start)):
            mark = " <<<" if ins.address == x else ""
            print("  0x%08x  %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str, mark))
    i = raw.find(target, i + 1)
    if i >= 0 and len(sys.argv) < 3:
        break
