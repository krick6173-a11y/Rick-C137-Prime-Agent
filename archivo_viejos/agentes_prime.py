import os
import re
import json
import time
import subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)

def leer_env():
    env = dict(os.environ)
    fp = os.path.join(CARPETA, ".env")
    if os.path.isfile(fp):
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    v = v.strip().strip('"').strip("'")
                    if len(v) > 10:
                        env[k.strip()] = v
    return env

ENV = leer_env()

def obtener_adb():
    out = subprocess.getoutput("adb devices")
    devs = [l.split("\t")[0].strip() for l in out.splitlines()[1:] if "\tdevice" in l]
    for d in devs:
        if "192.168." in d or ":" in d:
            return d
    return devs[0] if devs else ""

def adb(*args):
    dev = obtener_adb()
    cmd = ["adb"] + (["-s", dev] if dev else []) + list(args)
    return subprocess.getoutput(" ".join(cmd))

def hablar(texto):
    if not texto:
        return
    limpio = re.sub(r'[*#`_\[\]]', '', str(texto)).strip()
    if not limpio:
        return
    print(f"🗣️ RICK: {limpio}", flush=True)
    subprocess.run(["pkill", "-9", "-f", "termux-tts-speak"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-9", "-f", "mpv"], stderr=subprocess.DEVNULL)
    subprocess.run(["termux-tts-speak", "-l", "es", "-p", "0.82", "-r", "1.25", limpio], stderr=subprocess.DEVNULL)

def grabar_audio(w, seg=5):
    if os.path.exists(w):
        os.remove(w)
    try:
        subprocess.run(["rec", "-q", "-c", "1", "-r", "16000", "-b", "16", w, "trim", "0", str(seg)], timeout=seg+3, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    if os.path.exists(w) and os.path.getsize(w) > 4000:
        return os.path.getsize(w)
    m4a = w.replace(".wav", ".m4a")
    if os.path.exists(m4a):
        os.remove(m4a)
    try:
        subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
        subprocess.run(["termux-microphone-record", "-f", m4a, "-l", str(seg)], stderr=subprocess.DEVNULL)
        time.sleep(seg + 0.5)
        subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
    except Exception:
        pass
    if os.path.exists(m4a) and os.path.getsize(m4a) > 3000:
        os.replace(m4a, w)
        return os.path.getsize(w)
    return 0

def escuchar():
    w = os.path.join(TRABAJO, "voz.wav")
    subprocess.run(["termux-vibrate", "-d", "60"], stderr=subprocess.DEVNULL)
    tam = grabar_audio(w, seg=5)
    texto = ""
    k = ENV.get("GROQ_API_KEY", "")
    u = "https://api." + "groq.com" + "/openai/v1/audio/" + "transcriptions"
    if tam > 3000 and len(k) > 15:
        c = f'curl -s --max-time 9 -X POST "{u}" -H "Authorization: Bearer {k}" -F "file=@{w}" -F "model=whisper-large-v3-turbo" -F "language=es"'
        try:
            texto = json.loads(subprocess.getoutput(c)).get("text", "").strip()
        except Exception:
            pass
    if os.path.exists(w):
        os.remove(w)
    if not texto:
        try:
            texto = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
        except Exception:
            pass
    if not texto or texto.lower().strip(" .!?,") in ("gracias", "subtítulos", "amén", "suscríbete"):
        return ""
    subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)
    return texto

def ver_pantalla():
    ruta_viva = os.path.join(TRABAJO, "vista_viva.txt")
    if os.path.exists(ruta_viva) and (time.time() - os.path.getmtime(ruta_viva) < 5):
        txt = open(ruta_viva, "r", encoding="utf-8", errors="ignore").read().strip()
        if txt:
            return txt
    xml_remote = "/sdcard/window_dump.xml"
    xml_local = os.path.join(TRABAJO, "pantalla.xml")
    adb("shell", "uiautomator", "dump", xml_remote)
    adb("pull", xml_remote, xml_local)
    if not os.path.exists(xml_local):
        return "Pantalla no accesible"
    raw = open(xml_local, "r", encoding="utf-8", errors="ignore").read()
    nodos = re.findall(r'text="([^"]+)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', raw)
    elementos = []
    for txt, x1, y1, x2, y2 in nodos[:45]:
        cx = (int(x1) + int(x2)) // 2
        cy = (int(y1) + int(y2)) // 2
        elementos.append(f"{txt} ({cx},{cy})")
    return " | ".join(elementos) if elementos else "Sin textos visibles"

def tocar(x, y):
    adb("shell", "input", "tap", str(int(x)), str(int(y)))

def escribir(texto):
    seguro = str(texto).replace(" ", "%s")
    adb("shell", "input", "text", seguro)
