#!/usr/bin/env python3
import sys, os, re, urllib.parse, requests, subprocess

def buscar_web(consulta, max_res=5):
    q = urllib.parse.quote_plus(consulta)
    url = "https://html.duckduckgo." + f"com/html/?q={q}"
    headers = {"User-Agent": "Mozilla/5.0 (Linux; Android 14; TECNO KJ5) AppleWebKit/537.36"}
    try:
        r = requests.get(url, headers=headers, timeout=12)
        resultados = []
        for m in re.finditer(r'class="result__a"[^>]*>(.*?)</a>.*?class="result__snippet"[^>]*>(.*?)</a>', r.text, re.S):
            titulo = re.sub(r"<[^>]+>", "", m.group(1)).strip()
            desc = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            if titulo and desc:
                resultados.append(f"- {titulo}: {desc}")
            if len(resultados) >= max_res:
                break
        return "\n".join(resultados) if resultados else "Sin resultados web directos."
    except Exception as e:
        return f"Error red buscando '{consulta}': {e}"

def estado_total():
    bat = subprocess.getoutput("termux-battery-status 2>/dev/null || dumpsys battery | head -n 15")
    ram = subprocess.getoutput("free -h 2>/dev/null")
    adb_dev = subprocess.getoutput("adb devices")
    return f"=== BATERIA ===\n{bat}\n=== RAM ===\n{ram}\n=== ADB ===\n{adb_dev}"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(buscar_web(" ".join(sys.argv[1:])))
    else:
        print(estado_total())
