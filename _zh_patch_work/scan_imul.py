# -*- coding: utf-8 -*-
"""Scan .text for `imul r32, r32, imm8` with imm = 0x18/0x20/0x38 (24/32/56)."""
import struct, sys
import pefile
import capstone

EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
sec = [s for s in pe.sections if s.Name.rstrip(b"\x00") == b".text"][0]
start, size, va = sec.PointerToRawData, sec.SizeOfRawData, ib + sec.VirtualAddress
code = raw[start:start + size]

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_32)
hits = []
for ins in md.disasm(code, va):
    if ins.mnemonic == "imul" and len(ins.operands) == 3:
        op = ins.operands[2]
        if op.type == capstone.x86.X86_OP_IMM and op.imm in (0x18, 0x20, 0x38, 56, 24, 32):
            hits.append((ins.address, op.imm, ins.op_str))
for a, v, s in hits:
    print("0x%08x imm=%3d  imul %s" % (a, v, s))
print("total", len(hits))
