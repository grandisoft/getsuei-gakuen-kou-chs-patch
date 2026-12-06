import urllib.parse, urllib.request, json

q = "平凡に、生きようと思っていた。"

tests = [
    ("mymemory", "https://api.mymemory.translated.net/get?" + urllib.parse.urlencode({"q": q, "langpair": "ja|zh-CN"}), None),
    ("libretranslate", "https://libretranslate.de/translate", json.dumps({"q": q, "source": "ja", "target": "zh", "format": "text"}).encode()),
    ("libretranslate2", "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode({"client":"gtx","sl":"ja","tl":"zh-CN","dt":"t","q":q}), None),
]
for name, url, body in tests:
    print("="*60, name)
    try:
        req = urllib.request.Request(url, data=body, headers={"Content-Type":"application/json"} if body else {})
        with urllib.request.urlopen(req, timeout=20) as r:
            txt = r.read().decode("utf-8", errors="replace")
        print(txt[:600])
    except Exception as e:
        print("ERROR", type(e).__name__, str(e))
