import os, re, json, time, subprocess, py_compile

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
ap_path = os.path.join(CARPETA, "agentes_prime.py")

codigo = '''import os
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

def grabar_audio(wav_path, segundos=5):
    if os.path.exists(wav_path):
        os.remove(wav_path)
    # 1. Intentar rec (SoX) sin sonidos previos que bloqueen el audio
    try:
        subprocess.run(
            ["rec", "-q", "-c", "1", "-r", "16000", "-b", "16", wav_path, "trim", "0", str(segundos)],
            timeout=segundos + 3, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
    except Exception:
        pass
    if os.path.exists(wav_path) and os.path.getsize(wav_path) > 4000:
        return os.path.getsize(wav_path)

    # 2. Respaldo nativo Termux:API si Android bloquea rec en segundo plano
    m4a_path = wav_path.replace(".wav", ".m4a")
    if os.path.exists(m4a_path):
        os.remove(m4a_path)
    try:
        subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
        subprocess.run(["termux-microphone-record", "-f", m4a_path, "-l", str(segundos)], stderr=subprocess.DEVNULL)
        time.sleep(segundos + 0.5)
        subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
    except Exception:
        pass
    if os.path.exists(m4a_path) and os.path.getsize(m4a_path) > 3000:
        os.replace(m4a_path, wav_path)
        return os.path.getsize(wav_path)
    return 0

def escuchar():
    wav_path = os.path.join(TRABAJO, "voz.wav")
    subprocess.run(["termux-vibrate", "-d", "60"], stderr=subprocess.DEVNULL)
    tam = grabar_audio(wav_path, segundos=5)
    print(f"🎤 Captura real: {tam} bytes", flush=True)

    texto = ""
    api_key = ENV.get("GROQ_API_KEY", "")
    if tam > 3000 and len(api_key) > 15:
        url_whisper = "https://" + "groq.com"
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

    # Respaldo offline nativo de Android si no hay internet o fallo audio
    if not texto:
        try:
            out = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
            if out:
                texto = out
        except Exception:
            pass

    basura = ("gracias", "gracias.", "gracias por ver el video", "subtítulos", "amén", "suscríbete")
    if not texto or texto.lower().strip(" .!?,") in basura:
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
    f.write(codigo)
py_compile.compile(tmp, doraise=True)
os.replace(tmp, ap_path)

# Prueba automatica de 1 segundo para confirmar que el microfono captura bytes reales
import sys
sys.path.insert(0, CARPETA)
import agentes_prime
bytes_test = agentes_prime.grabar_audio(os.path.join(TRABAJO, "test.wav"), segundos=1)
if os.path.exists(os.path.join(TRABAJO, "test.wav")):
    os.remove(os.path.join(TRABAJO, "test.wav"))
print(f"=== PRUEBA DE MICROFONO (1s): {bytes_test} bytes ===")
