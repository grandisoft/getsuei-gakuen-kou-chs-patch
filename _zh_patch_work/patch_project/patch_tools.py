"""Tools for patching Getsuei Gakuen -kou- text resources in place.

The game's dialogue archives are FPAC containers. Each text_*.pac contains a
string.atf blob with dialogue stored as UTF-16LE, separated by UTF-16 NULs.
We replace strings byte-for-byte so archive sizes, offsets and checksums stay
identical.
"""
import os
import struct
import re

FPAC_MAGIC = b"FPAC"

_JP_CHAR = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff]")
_ALLOWED = re.compile(
    r"[\t\n\r\x20-\x7e\u2000-\u206f\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff\uff01-\uff60\u266a\u2665]+"
)


_FORCE_CACHE = {}


def _FORCE_OK():
    """显式放行的键（含箭头/全角符号或日文字符过少，但确属正文）。"""
    if not _FORCE_CACHE:
        import json as _j, os as _o
        p = _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), '..', 'script', 'force_keys.json')
        try:
            _FORCE_CACHE['s'] = set(_j.load(open(p, encoding='utf-8')))
        except Exception:
            _FORCE_CACHE['s'] = set()
    return _FORCE_CACHE['s']


def is_clean_japanese(text):
    """Reject binary/control-code fragments that merely look Japanese."""
    if not text or len(_JP_CHAR.findall(text)) < 2:
        return False
    if not _ALLOWED.fullmatch(text):
        return False
    return True


def parse_fpac(data):
    """FPAC layout

       0x00  "FPAC"
       0x04  u32 header_size
       0x08  u32 total_size
       0x0c  u32 entry_count
       0x10  u32 flags (0x80000001) + u32 align (0x20) + 8 reserved
       0x20  entry[count], 0x30 bytes each:
               name[0x20], u32 index, u32 rel_offset (from header_size),
               u32 size, u32 name_hash

    Every entry body is 16-byte aligned inside the file and the file itself is
    padded to a 16-byte boundary. The offset field is authoritative: rebuilding
    the archive must write it, not recompute a packed layout.
    """
    if data[:4] != FPAC_MAGIC:
        raise ValueError("not an FPAC archive")
    header_size, total_size, count = struct.unpack_from("<III", data, 4)
    entries = []
    for i in range(count):
        off = 0x20 + i * 0x30
        name = data[off:off + 0x20].split(b"\x00", 1)[0].decode("ascii", "replace")
        index, rel, size, crc = struct.unpack_from("<IIII", data, off + 0x20)
        entries.append({"name": name, "index": index, "rel": rel, "size": size,
                        "crc": crc, "offset": header_size + rel})
    return {"header_size": header_size, "total_size": total_size, "entries": entries}


def patch_atf_bytes(blob, translations, stats=None):
    """Replace UTF-16LE strings inside an ATF blob, preserving byte length."""
    original = blob
    even_len = len(original) // 2 * 2
    trailer = original[even_len:]
    text = original[:even_len].decode("utf-16le", errors="replace")
    parts = text.split("\x00")
    out_parts = []
    changed = 0
    skipped = 0
    for part in parts:
        replacement = translations.get(part)
        if replacement is not None and part in _FORCE_OK():
            pass
        elif replacement is None or not is_clean_japanese(part):
            out_parts.append(part)
            continue
        src_bytes = part.encode("utf-16le", errors="replace")
        dst_bytes = replacement.encode("utf-16le", errors="replace")
        if len(dst_bytes) > len(src_bytes):
            # Keep the archive layout intact: truncate the tail.
            dst_bytes = dst_bytes[:len(src_bytes)]
            skipped += 1
        elif len(dst_bytes) < len(src_bytes):
            # Pad with spaces inside the same string; never add NUL separators.
            dst_bytes += b"\x20\x00" * ((len(src_bytes) - len(dst_bytes)) // 2)
        out_parts.append(dst_bytes.decode("utf-16le", errors="replace"))
        changed += 1
    new_text = "\x00".join(out_parts)
    new_blob = new_text.encode("utf-16le", errors="replace") + trailer
    if len(new_blob) != len(original):
        raise RuntimeError("ATF byte length changed; refusing to write")
    if stats is not None:
        stats["changed"] += changed
        stats["truncated"] += skipped
    return new_blob


def patch_atf_pool(blob, translations, stats=None):
    """Replace strings in the pool area only.

    Some archives have a binary prologue of odd length before the string pool
    (u32@48 + u32@52); decoding the whole blob as UTF-16 then lands one byte
    off and every dialogue line turns into garbage.  This variant splits at the
    pool boundary and rewrites only that region, keeping the prologue intact.
    """
    if len(blob) < 56:
        return None
    try:
        base = struct.unpack_from("<I", blob, 48)[0] + struct.unpack_from("<I", blob, 52)[0]
    except struct.error:
        return None
    if base <= 0 or base >= len(blob):
        return None
    head, body = blob[:base], blob[base:]
    even = len(body) // 2 * 2
    tail = body[even:]
    parts = body[:even].decode("utf-16le", errors="replace").split("\x00")
    out_parts = []
    changed = 0
    skipped = 0
    force = _FORCE_OK()
    for part in parts:
        replacement = translations.get(part)
        if replacement is not None and part in force:
            pass
        elif replacement is None or not is_clean_japanese(part):
            out_parts.append(part)
            continue
        src_bytes = part.encode("utf-16le", errors="replace")
        dst_bytes = replacement.encode("utf-16le", errors="replace")
        if len(dst_bytes) > len(src_bytes):
            dst_bytes = dst_bytes[:len(src_bytes)]
            skipped += 1
        elif len(dst_bytes) < len(src_bytes):
            dst_bytes += b"\x20\x00" * ((len(src_bytes) - len(dst_bytes)) // 2)
        out_parts.append(dst_bytes.decode("utf-16le", errors="replace"))
        changed += 1
    new_body = "\x00".join(out_parts).encode("utf-16le", errors="replace")
    if len(new_body) != even:
        raise RuntimeError("ATF pool byte length changed; refusing to write")
    if stats is not None:
        stats["changed"] += changed
        stats["truncated"] += skipped
    return head + new_body + tail


def patch_pac_bytes(data, translations, stats=None):
    info = parse_fpac(data)
    out = bytearray(data)
    for entry in info["entries"]:
        if entry["name"].lower() != "string.atf":
            continue
        start = entry["offset"]
        end = start + entry["size"]
        new_blob = patch_atf_bytes(bytes(out[start:end]), translations, stats)
        out[start:end] = new_blob
    return bytes(out)


def patch_text_pac_file(src_path, dst_path, translations, stats=None):
    data = open(src_path, "rb").read()
    patched = patch_pac_bytes(data, translations, stats)
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    with open(dst_path, "wb") as f:
        f.write(patched)
    return len(patched)


def patch_utf16_text_file(src_path, dst_path, translations, keep_bom=True):
    """Patch a standalone UTF-16LE line-based text file (e.g. jpn_idlist.txt)."""
    raw = open(src_path, "rb").read()
    bom = b""
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        bom, raw = raw[:2], raw[2:]
    text = raw.decode("utf-16le", errors="replace")
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(newline)
    changed = 0
    for i, line in enumerate(lines):
        if line in translations:
            lines[i] = translations[line]
            changed += 1
    out_text = newline.join(lines)
    out = (bom if keep_bom else b"") + out_text.encode("utf-16le", errors="replace")
    os.makedirs(os.path.dirname(dst_path), exist_ok=True)
    with open(dst_path, "wb") as f:
        f.write(out)
    return changed
