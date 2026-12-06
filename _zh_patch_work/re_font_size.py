import sys, struct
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
    return None


def va2off(va):
    rva = va - ib
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + s.Misc_VirtualSize:
            return s.PointerToRawData + (rva - s.VirtualAddress)
    return None


text = None
for s in pe.sections:
    if s.Name.rstrip(b"\x00") == b".text":
        text = s
print(".text va=%x vsize=%x raw=%x size=%x" % (text.VirtualAddress, text.Misc_VirtualSize,
                                               text.PointerToRawData, text.SizeOfRawData))
code = raw[text.PointerToRawData:text.PointerToRawData + text.SizeOfRawData]
cbase = ib + text.VirtualAddress

TARGETS = {
    "Font00.hip": 14199928,
    "InitSystemFont": 13519964,
    "Localize Image size over": 14210852,
    "Localize abc file size over": 14210940,
    "_glyph.hip": 14210840,
}

md = Cs(CS_ARCH_X86, CS_MODE_32)
md.detail = True

for name, off in TARGETS.items():
    va = off2va(off)
    print("\n===== %s  file=0x%x va=0x%x" % (name, off, va))
    if va is None:
        print("  no va")
        continue
    needle = struct.pack("<I", va)
    hits = []
    st = 0
    while True:
        i = code.find(needle, st)
        if i < 0:
            break
        hits.append(i)
        st = i + 1
    print("  code xrefs:", ["0x%x" % (cbase + h) for h in hits][:10])
    for h in hits[:3]:
        start = max(0, h - 96)
        print("  --- around va 0x%x" % (cbase + h))
        for ins in md.disasm(code[start:h + 24], cbase + start):
            mark = " <== " if ins.address == cbase + h else ""
            print("    0x%08x  %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str, mark))
