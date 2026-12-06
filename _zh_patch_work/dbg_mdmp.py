# -*- coding: utf-8 -*-
"""Minimal minidump reader: exception record + faulting thread context."""
import struct
import sys

NAMES = {
    3: "ThreadList", 4: "ModuleList", 5: "MemoryList", 6: "Exception",
    7: "SystemInfo", 9: "Memory64List", 15: "MemoryInfoList",
}


class Dump:
    def __init__(self, path):
        self.raw = open(path, "rb").read()
        sig, ver, nstreams, dirrva = struct.unpack_from("<IIII", self.raw, 0)
        assert sig == 0x504D444D, hex(sig)
        self.streams = {}
        for i in range(nstreams):
            t, size, rva = struct.unpack_from("<III", self.raw, dirrva + i * 12)
            self.streams.setdefault(t, []).append((size, rva))
        self.mem = self._memory()

    def _memory(self):
        segs = []
        if 9 in self.streams:
            size, rva = self.streams[9][0]
            n, base = struct.unpack_from("<QQ", self.raw, rva)
            p = rva + 16
            for _ in range(n):
                start, nbytes = struct.unpack_from("<QQ", self.raw, p)
                p += 16
                segs.append((start, nbytes, base))
                base += nbytes
        if 5 in self.streams:
            size, rva = self.streams[5][0]
            n = struct.unpack_from("<I", self.raw, rva)[0]
            for i in range(n):
                start, nbytes, off = struct.unpack_from("<QII", self.raw, rva + 4 + i * 16)
                segs.append((start, nbytes, off))
        return segs

    def read(self, addr, n):
        for start, nbytes, off in self.mem:
            if start <= addr and addr + n < start + nbytes:
                return self.raw[off + (addr - start):off + (addr - start) + n]
        return None

    def modules(self):
        out = []
        if 4 not in self.streams:
            return out
        size, rva = self.streams[4][0]
        n = struct.unpack_from("<I", self.raw, rva)[0]
        for i in range(n):
            o = rva + 4 + i * 108
            base = struct.unpack_from("<Q", self.raw, o)[0]
            msize, = struct.unpack_from("<I", self.raw, o + 8)
            name_rva, = struct.unpack_from("<I", self.raw, o + 0x14)
            slen, = struct.unpack_from("<I", self.raw, name_rva)
            name = self.raw[name_rva + 4:name_rva + 4 + slen].decode("utf-16le", "replace")
            out.append((base, msize, name))
        return out

    def exception(self):
        size, rva = self.streams[6][0]
        tid, _ = struct.unpack_from("<II", self.raw, rva)
        code, flags, recptr, addr = struct.unpack_from("<IIQQ", self.raw, rva + 8)
        nparam, _ = struct.unpack_from("<II", self.raw, rva + 32)
        params = list(struct.unpack_from("<15Q", self.raw, rva + 40))
        csize, crva = struct.unpack_from("<II", self.raw, rva + 40 + 15 * 8)
        ctx = self.raw[crva:crva + csize]
        return dict(tid=tid, code=code, flags=flags, addr=addr,
                    nparam=nparam, params=params, ctx=ctx)

    def thread_context(self, tid):
        size, rva = self.streams[3][0]
        n = struct.unpack_from("<I", self.raw, rva)[0]
        for i in range(n):
            o = rva + 4 + i * 48
            t, _, _, _, _, _, _, _, _, _, csize, crva = struct.unpack_from("<IIIIIIIIIIII", self.raw, o)
            if t == tid:
                return self.raw[crva:crva + csize]
        return None


X64 = ["Rax", "Rcx", "Rdx", "Rbx", "Rsp", "Rbp", "Rsi", "Rdi",
       "R8", "R9", "R10", "R11", "R12", "R13", "R14", "R15"]


def regs(ctx):
    vals = struct.unpack_from("<16Q", ctx, 0x78)
    d = dict(zip(X64, vals))
    rip, = struct.unpack_from("<Q", ctx, 0xF8)
    d["Rip"] = rip
    return d


if __name__ == "__main__":
    d = Dump(sys.argv[1])
    print("streams:", {NAMES.get(k, k): len(v) for k, v in d.streams.items()})
    print("modules:")
    for base, size, name in d.modules():
        print("   %016x %08x %s" % (base, size, name))
    ex = d.exception()
    print("exception code=%08x addr=%016x tid=%d nparam=%d" % (ex["code"], ex["addr"], ex["tid"], ex["nparam"]))
    print("params:", [hex(p) for p in ex["params"][:4]])
    r = regs(ex["ctx"])
    for k, v in r.items():
        print("   %-4s %016x" % (k, v))
