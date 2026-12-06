import struct, sys
import pefile
from capstone import *

EXE = r"G:/SteamLibrary/steamapps/common/Getsuei Gakuen -kou-/Getsuei.exe"
raw = open(EXE, "rb").read()
pe = pefile.PE(EXE, fast_load=True)
ib = pe.OPTIONAL_HEADER.ImageBase
t = [s for s in pe.sections if s.Name.rstrip(b"\x00") == b".text"][0]
code = raw[t.PointerToRawData:t.PointerToRawData + t.SizeOfRawData]
cbase = ib + t.VirtualAddress
md = Cs(CS_ARCH_X86, CS_MODE_32)


def off2va(o):
    for s in pe.sections:
        if s.PointerToRawData <= o < s.PointerToRawData + s.SizeOfRawData:
            return ib + s.VirtualAddress + (o - s.PointerToRawData)


def show_string_ref(file_off, back=0x300):
    va = off2va(file_off)
    needle = struct.pack("<I", va)
    hits = []
    st = 0
    while True:
        i = code.find(needle, st)
        if i < 0:
            break
        hits.append(i); st = i + 1
    print("== string 0x%x va=0x%x xrefs=%s" % (file_off, va, [hex(cbase + h) for h in hits][:6]))
    for h in hits[:2]:
        lo = max(0, h - back)
        s = code.rfind(b"\x55\x8b\xec", lo, h)
        if s < 0:
            s = lo
        print("   --- from 0x%x" % (cbase + s))
        for ins in md.disasm(code[s:h + 16], cbase + s):
            print("      0x%08x  %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str,
                                               "   <<<" if ins.address == cbase + h else ""))


show_string_ref(14210120)
show_string_ref(14210184)
