# -*- coding: utf-8 -*-
"""Linear disassembly of a .text VA range."""
import sys, pefile, capstone
EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
secs = [(s.PointerToRawData, s.SizeOfRawData, ib + s.VirtualAddress) for s in pe.sections]
def va2off(va):
    for p, sz, v in secs:
        if v <= va < v + sz:
            return p + (va - v)
a = int(sys.argv[1], 16); ln = int(sys.argv[2], 16)
off = va2off(a)
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
for ins in md.disasm(raw[off:off + ln], a):
    if ins.mnemonic == "int3":
        print("0x%08x  int3" % ins.address); continue
    print("0x%08x  %-8s %s" % (ins.address, ins.mnemonic, ins.op_str))
