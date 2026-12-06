import urllib.parse
import urllib.request
import json

q = "平凡に、生きようと思っていた。"
url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode({
    "client": "gtx", "sl": "ja", "tl": "zh-CN", "dt": "t", "q": q,
})
print("url:", url)
try:
    with urllib.request.urlopen(url, timeout=15) as r:
        data = r.read().decode("utf-8", errors="replace")
    print("status ok")
    print(data[:1000])
except Exception as e:
    print("ERROR:", type(e).__name__, str(e))
