# -*- coding: utf-8 -*-
"""Batch rough translation via the web translation endpoint.

The gateway address is supplied at runtime through the MT_GATEWAY environment
variable, so no connection details are stored in this project.
"""
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.parse

HOST = "translate.google.com"
PATH = "/_/TranslateWebserverUi/data/batchexecute?rpcids=MkEWBc"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


def gateway():
    gw = os.environ.get("MT_GATEWAY")
    if not gw:
        raise SystemExit("set MT_GATEWAY before running")
    h, p = gw.rsplit(":", 1)
    return h, int(p)


def request(texts):
    calls = []
    for t in texts:
        inner = json.dumps([t, "ja", "zh-CN", True, None, [None, None, 1]],
                           ensure_ascii=False, separators=(",", ":"))
        calls.append(["MkEWBc", inner, None, "generic"])
    body = "f.req=" + urllib.parse.quote(json.dumps([calls], ensure_ascii=False,
                                                    separators=(",", ":")))
    gh, gp = gateway()
    s = socket.create_connection((gh, gp), timeout=30)
    s.sendall(("CONNECT %s:443 HTTP/1.1\r\nHost: %s:443\r\n\r\n" % (HOST, HOST)).encode())
    head = b""
    while b"\r\n\r\n" not in head:
        head += s.recv(4096)
    if b" 200 " not in head.split(b"\r\n", 1)[0]:
        raise RuntimeError(head[:200].decode("utf-8", "replace"))
    t = ssl.create_default_context().wrap_socket(s, server_hostname=HOST)
    req = ("POST %s HTTP/1.1\r\nHost: %s\r\nUser-Agent: %s\r\n"
           "Content-Type: application/x-www-form-urlencoded;charset=UTF-8\r\n"
           "Content-Length: %d\r\nConnection: close\r\n\r\n"
           % (PATH, HOST, UA, len(body))).encode() + body.encode()
    t.sendall(req)
    raw = b""
    while True:
        try:
            c = t.recv(65536)
            if not c:
                break
            raw += c
        except ssl.SSLWantReadError:
            continue
        except Exception:
            break
    t.close()
    text = raw.decode("utf-8", "replace")
    part = text.split("\r\n\r\n", 1)[1] if "\r\n\r\n" in text else text
    i = part.find(")]}'")
    if i < 0:
        raise RuntimeError("no batchexecute payload")
    part = part[i + 4:].strip()
    lines = [ln for ln in part.splitlines()
             if ln.strip() and not re.fullmatch(r"[0-9a-fA-F]+", ln.strip())]
    rows = json.loads("\n".join(lines))
    parsed = []
    for row in rows:
        if len(row) < 3 or row[0] != "wrb.fr" or row[1] != "MkEWBc" or not row[2]:
            continue
        data = json.loads(row[2]) if isinstance(row[2], str) else row[2]
        segs = data[1][0][0][5] if len(data) > 1 and data[1] else []
        parsed.append("".join(str(x[0]) for x in segs if x and x[0]))
    return parsed


def main():
    src = sys.argv[1]
    dst = sys.argv[2]
    texts = json.load(open(src, encoding="utf-8"))
    batch = int(os.environ.get("BATCH", "30"))
    out = {}
    for i in range(0, len(texts), batch):
        chunk = texts[i:i + batch]
        for attempt in range(3):
            try:
                got = request(chunk)
                break
            except Exception as e:
                print("retry", i, type(e).__name__, str(e)[:80], flush=True)
                time.sleep(2 + attempt * 3)
        else:
            print("FAILED chunk", i, flush=True)
            continue
        for s, v in zip(chunk, got):
            out[s] = v
        print("%d/%d" % (min(i + batch, len(texts)), len(texts)), flush=True)
        time.sleep(0.4)
    json.dump(out, open(dst, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", dst, len(out))


if __name__ == "__main__":
    main()
