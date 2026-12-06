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


def func_start(hit_off, back=0x400):
    """Find nearest 'push ebp; mov ebp,esp' before hit."""
    lo = max(0, hit_off - back)
    i = code.rfind(b"\x55\x8b\xec", lo, hit_off)
    return i if i >= 0 else lo


def show(hit_va, n=90, back=0x400):
    h = hit_va - cbase
    s = func_start(h, back)
    print("--- function 0x%x .. hit 0x%x" % (cbase + s, hit_va))
    for ins in md.disasm(code[s:h + 24], cbase + s):
        mark = "   <<<" if ins.address == hit_va else ""
        print("   0x%08x  %-8s %s%s" % (ins.address, ins.mnemonic, ins.op_str, mark))


show(0x50651d, back=0x600)
