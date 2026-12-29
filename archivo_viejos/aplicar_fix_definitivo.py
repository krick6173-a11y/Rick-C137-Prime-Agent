import os, py_compile

CARPETA = os.path.expanduser("~/agente")
ap_path = os.path.join(CARPETA, "agentes_prime.py")

codigo_nuevo = '''import os
import re
import json
import time
import subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)

def leer_env():
    env = dict(os.environ)
    for fn in os.listdir(CARPETA):
        fp = os.path.join(CARPETA, fn)
        if os.path.isfile(fp) and fn.endswith((".env", ".py", ".sh")):
            try:
                with open(fp, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        for k in ("GROQ_API_KEY", "OPENROUTER_API_KEY", "NVIDIA_API_KEY", "GEMINI_API_KEY"):
                            if k in line and "=" in line and "os.environ" not in line and "get(" not in line:
                                v = line.split("=", 1)[1].strip().strip('"').strip("'").rstrip(",")
                                if len(v) > 15:
                                    env[k] = v
            except Exception:
                pass
    return env

ENV = leer_env()

def obtener_adb():
    out = subprocess.getoutput("adb devices")
    for line in out.splitlines()[1:]:
        if "\\tdevice" in line:
            return line.split("\\t")[0].strip()
    return ""

def adb(*args):
    dev = obtener_adb()
    cmd = ["adb"] + (["-s", dev] if dev else []) + list(args)
    return subprocess.getoutput(" ".join(cmd))

def hablar(texto):
    if not texto:
        return
    limpio = re.sub(r'[*#`_\\[\\]]', '', str(texto)).strip()
    if not limpio:
        return
    print(f"🗣️ RICK: {limpio}", flush=True)
    subprocess.run(["pkill", "-9", "-f", "termux-tts-speak"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-9", "-f", "mpv"], stderr=subprocess.DEVNULL)
    subprocess.run(["termux-tts-speak", "-l", "es", "-p", "0.82", "-r", "1.25", limpio], stderr=subprocess.DEVNULL)

def escuchar():
    wav_path = os.path.join(TRABAJO, "voz.wav")
    if os.path.exists(wav_path):
        os.remove(wav_path)

    # Aviso tactil y sonoro para empezar a hablar
    subprocess.run(["termux-vibrate", "-d", "75"], stderr=subprocess.DEVNULL)
    subprocess.run(["play", "-n", "synth", "0.10", "sin", "1050", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.1)

    # Grabacion limpia de 5.5s (evita voz.wav de 0 bytes)
    cmd = ["rec", "-q", "-c", "1", "-r", "16000", "-b", "16", wav_path, "trim", "0", "5.5"]
    try:
        subprocess.run(cmd, timeout=9, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

    subprocess.run(["play", "-n", "synth", "0.08", "sin", "650", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    texto = ""
    tam = os.path.getsize(wav_path) if os.path.exists(wav_path) else 0
    print(f"🎤 Audio capturado: {tam} bytes", flush=True)

    # 1. Transcripcion rapida en nube (Groq Whisper)
    api_key = ENV.get("GROQ_API_KEY", "")
    if tam > 4000 and len(api_key) > 15:
        url_whisper = "https://" + "api.groq.com/openai/v1/audio/transcriptions"
        res = subprocess.getoutput(
            f'curl -s --max-time 9 -X POST "{url_whisper}" '
            f'-H "Authorization: Bearer {api_key}" '
            f'-F "file=@{wav_path}" '
            f'-F "model=whisper-large-v3-turbo" '
            f'-F "language=es"'
        )
        try:
            texto = json.loads(res).get("text", "").strip()
        except Exception:
            pass

    if os.path.exists(wav_path):
        os.remove(wav_path)

    # 2. Respaldo 100% sin internet o si rec capturo 0 bytes (Android STT nativo)
    if not texto:
        try:
            out = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
            if out:
                texto = out
        except Exception:
            pass

    basura = ("gracias", "gracias.", "gracias por ver el video", "subtítulos", "amén", "suscríbete")
    if not texto or texto.lower().strip(" .!?,") in basura:
        hablar("No escuché una orden clara.")
        return ""

    subprocess.run(["termux-vibrate", "-d", "45"], stderr=subprocess.DEVNULL)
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
    nodos = re.findall(r'text="([^"]+)"[^>]*bounds="\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]"', raw)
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
'''

tmp = ap_path + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(codigo_nuevo)
py_compile.compile(tmp, doraise=True)
os.replace(tmp, ap_path)
print("OK: agentes_prime.py reparado y compilado sin errores.")
