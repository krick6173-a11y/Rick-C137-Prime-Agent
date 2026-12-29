import sys, urllib.request, urllib.parse, re, html

q = " ".join(sys.argv[1:]) or "clima Riberalta Bolivia"
url = "https://duckduckgo.com" + urllib.parse.quote(q)
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
raw = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
snippets = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', raw, re.S)
for s in snippets[:4]:
    limpio = html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    print("-", limpio)
