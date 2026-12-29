#!/usr/bin/env python3
import sys, re, requests

def leer_url(url, max_chars=2500):
    if not url.startswith("http"):
        url = "https://" + url
    headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 14; TECNO KJ5) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=headers, timeout=12)
        texto = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", r.text, flags=re.S | re.I)
        texto = re.sub(r"<[^>]+>", " ", texto)
        texto = re.sub(r"\s+", " ", texto).strip()
        return texto[:max_chars] if texto else "Página sin texto legible."
    except Exception as e:
        return f"ERROR_WEB: {e}"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(leer_url(sys.argv[1]))
    else:
        print("Uso: python3 conector_web.py <url>")
