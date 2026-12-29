import subprocess, os, re, time, requests, unicodedata, array, math, wave

CARPETA = os.path.expanduser("~/agente")

def leer_env():
    datos = {}
    with open(CARPETA + "/.env") as f:
        for linea in f:
            if "=" in linea:
                k, v = linea.strip().split("=", 1)
                datos[k] = v.strip()
    return datos

ENV = leer_env()
ADB = ENV.get("ADB", "")

def adb(*args):
    global ADB
    for intento in range(2):
        r = subprocess.run(["adb", "-s", ADB] + list(args), capture_output=True, text=True)
        caido = "offline" in r.stderr or "not found" in r.stderr or "no devices" in r.stderr
        if not caido:
            break
        print("ADB caido, reconectando...")
        subprocess.run(["bash", CARPETA + "/puerto.sh"], capture_output=True)
        ADB = leer_env().get("ADB", ADB)
    if r.stderr and ("Exception" in r.stderr or "offline" in r.stderr or "not found" in r.stderr):
        print("ADB error:", r.stderr)
    return r.stdout + r.stderr

def hablar(texto):
    if not texto or not texto.strip():
        return
    subprocess.run(["pkill", "-9", "parec"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-9", "mpv"], stderr=subprocess.DEVNULL)
    mp3 = CARPETA + "/resp.mp3"
    fish_key = ENV.get("FISH_API_KEY", "").strip()
    try:
        if fish_key:
            r = requests.post(
                "https://fish.audio",
                headers={"Authorization": f"Bearer {fish_key}", "Content-Type": "application/json", "model": "s3-pro-free"},
                json={"text": texto, "reference_id": "f75ae6efbe9945c19be01e233e045d0e", "format": "mp3"},
                timeout=15
            )
            if r.status_code == 200:
                with open(mp3, "wb") as f:
                    f.write(r.content)
                subprocess.run(["mpv", "--no-video", "--really-quiet", "--audio-buffer=0.2", mp3], check=True, timeout=25)
                time.sleep(0.3)
                return
        subprocess.run(["edge-tts", "--voice", "es-MX-JorgeNeural", "--rate=+20%", "--pitch=-16Hz", "--text", texto, "--write-media", mp3], check=True, timeout=12)
        subprocess.run(["mpv", "--no-video", "--really-quiet", "--audio-buffer=0.2", mp3], check=True, timeout=20)
        time.sleep(0.3)
    except Exception:
        subprocess.run(["termux-tts-speak", "-l", "es", texto])
    finally:
        if os.path.exists(mp3):
            os.remove(mp3)

# ---------- OIDO ----------
UMBRAL = 650
TROZOS_SILENCIO = 30
TROZOS_ESPERA = 100
TROZOS_MAXIMO = 300

def _preparar_audio():
    if subprocess.run(["pulseaudio", "--check"]).returncode != 0:
        subprocess.run(["pulseaudio", "--start", "--exit-idle-time=-1"])
        time.sleep(3)
    fuentes = subprocess.run(["pactl", "list", "short", "sources"], capture_output=True, text=True).stdout
    if "OpenSL_ES_source" not in fuentes:
        subprocess.run(["pactl", "load-module", "module-sles-source"], capture_output=True)
        time.sleep(1)

def _nivel(trozo):
    a = array.array("h")
    a.frombytes(trozo[: len(trozo) // 2 * 2])
    if not a:
        return 0
    return math.sqrt(sum(x * x for x in a) / len(a))

def oir(segundos=None):
    _preparar_audio()
    p = subprocess.Popen(["parec", "-d", "OpenSL_ES_source", "--format=s16le", "--rate=16000", "--channels=1"],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    previo = []
    audio = []
    hablando = False
    callado = 0
    esperando = 0
    try:
        while True:
            trozo = p.stdout.read(3200)
            if not trozo:
                break
            fuerte = _nivel(trozo) > UMBRAL
            if not hablando:
                previo.append(trozo)
                previo = previo[-5:]
                esperando += 1
                if fuerte:
                    hablando = True
                    audio = previo[:]
                elif esperando >= TROZOS_ESPERA:
                    break
            else:
                audio.append(trozo)
                if fuerte:
                    callado = 0
                else:
                    callado += 1
                    if callado in (10, 20, 30):
                        print(f"🤫 Silencio: {callado//10}s...", flush=True)
                if callado >= TROZOS_SILENCIO or len(audio) >= TROZOS_MAXIMO:
                    print("🔇 Micrófono apagado (3s de silencio).", flush=True)
                    break
    finally:
        p.kill()
        subprocess.run(["pkill", "-9", "parec"], stderr=subprocess.DEVNULL)
    if not audio:
        return ""
    ruta = CARPETA + "/voz.wav"
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"".join(audio))
    for modelo_whisper in ("whisper-large-v3-turbo", "whisper-large-v3"):
        try:
            with open(ruta, "rb") as f:
                r = requests.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": "Bearer " + ENV["GROQ_API_KEY"]},
                    files={"file": f},
                    data={"model": modelo_whisper, "language": "es", "response_format": "text"},
                    timeout=15
                )
            if r.status_code == 200 and r.text.strip():
                return r.text.strip()
        except Exception:
            pass
    res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True, timeout=15)
    return res.stdout.strip()

def escuchar(segundos=5):
    """Escucha con silencio: arranca al hablar y corta tras 3s de silencio."""
    return oir(segundos)

# ---------- OJOS ----------
def ver():
    global ADB
    for intento in range(2):
        r = subprocess.run(["adb", "-s", ADB, "shell", "uiautomator", "dump", "--compressed", "/sdcard/pantalla.xml"], capture_output=True, text=True)
        caido = "offline" in r.stderr or "not found" in r.stderr or "no devices" in r.stderr
        if not caido:
            break
        subprocess.run(["bash", CARPETA + "/puerto.sh"], capture_output=True)
        ADB = leer_env().get("ADB", ADB)
    xml = subprocess.run(["adb", "-s", ADB, "shell", "cat", "/sdcard/pantalla.xml"], capture_output=True, text=True).stdout
    cosas = []
    for m in re.finditer(r'(?:text|content-desc)="([^"]+)"[^>]*?bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml):
        t, x1, y1, x2, y2 = m.groups()
        cosas.append("%s@%d,%d" % (t, (int(x1) + int(x2)) // 2, (int(y1) + int(y2)) // 2))
    return cosas[:40]

# ---------- MANOS ----------
def inicio():
    adb("shell", "input", "keyevent", "KEYCODE_HOME")

def atras():
    adb("shell", "input", "keyevent", "KEYCODE_BACK")

def tocar(x, y):
    adb("shell", "input", "tap", str(x), str(y))

def deslizar_arriba():
    adb("shell", "input", "swipe", "360", "1200", "360", "400", "300")

def escribir(texto):
    limpio = unicodedata.normalize("NFD", texto)
    limpio = "".join(c for c in limpio if unicodedata.category(c) != "Mn")
    limpio = re.sub(r"[^A-Za-z0-9 .,@_-]", "", limpio)
    adb("shell", "input", "text", limpio.replace(" ", "%s"))

def abrir_ajustes():
    adb("shell", "am", "start", "-a", "android.settings.SETTINGS")

def ver_imagen(pregunta="Describe que botones, fichas o elementos ves en esta pantalla 720x1600 y da sus coordenadas aproximadas x,y para jugar o avanzar."):
    import base64
    ruta = CARPETA + "/cap.png"
    adb("shell", "screencap", "-p", "/sdcard/cap.png")
    adb("pull", "/sdcard/cap.png", ruta)
    if not os.path.exists(ruta): return ""
    b64 = base64.b64encode(open(ruta, "rb").read()).decode()
    os.remove(ruta)
    r = requests.post(
        "https://" + "api." + "groq." + "com/openai/v1/chat/completions",
        headers={"Authorization": "Bearer " + ENV["GROQ_API_KEY"].strip(), "Content-Type": "application/json"},
        json={"model": "meta-llama/llama-4-scout-17b-16e-instruct", "messages": [{"role": "user", "content": [{"type": "text", "text": pregunta}, {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}]}], "max_tokens": 250},
        timeout=15
    )
    return r.json()["choices"][0]["message"]["content"] if r.status_code == 200 else ""
