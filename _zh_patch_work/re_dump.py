# -*- coding: utf-8 -*-
"""Dump a sane disassembly window around a VA, starting at the enclosing function."""
import sys
import pefile
import capstone

EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.PointerToRawData, s.SizeOfRawData, ib + s.VirtualAddress) for s in pe.sections]

def va2off(va):
    for p, sz, v in secs:
        if v <= va < v + sz:
            return p + (va - v)
    return None

def off2va(off):
    for p, sz, v in secs:
        if p <= off < p + sz:
            return v + (off - p)
    return None

target = int(sys.argv[1], 16)
back = int(sys.argv[2], 16) if len(sys.argv) > 2 else 0x200
span = int(sys.argv[3], 16) if len(sys.argv) > 3 else 0x300
off = va2off(target)
start = max(off - back, 0)
# find a function prologue / padding boundary
while start > off - 0x600:
    b = raw[start]
    if raw[start:start + 3] == b"\x55\x8b\xec" or (b == 0xCC and raw[start - 1] == 0xCC):
        break
    start += 1
code = raw[start:off + span]
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
for ins in md.disasm(code, off2va(start)):
    mark = "   <<<<" if ins.address == target else ""
    print("0x%08x  %-7s %s%s" % (ins.address, ins.mnemonic, ins.op_str, mark))
