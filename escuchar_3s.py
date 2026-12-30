import os, sys, time, math, struct, subprocess, urllib.request, urllib.error, json, uuid

D = "/data/data/com.termux/files/home/agente"
audio = D + "/trabajo/voz.wav"
orden = D + "/orden_voz.txt"
env_f = D + "/.env"
flag = D + "/trabajo/parar.flag"
flag_sesion = D + "/trabajo/parar_sesion.flag"
BTN_PARAR = "bash /data/data/com.termux/files/home/agente/parar.sh"
BTN_FIN = "bash /data/data/com.termux/files/home/agente/parar_sesion.sh"

# Escucha adaptable: no hay tiempo fijo.
# - Espera hasta 20 s a que empieces a hablar.
# - Mientras hablas sigue grabando, hables mucho o poco (tope de seguridad: 5 min).
# - Si te callas, cuenta 1, 2, 3 en la notificacion y corta al llegar a 3.
ESPERA_INICIO = 20.0
SILENCIO_FIN = 3.0
MAX_SEG = 300.0
MIN_BYTES = 2000


def notif(t, c, boton=None, accion=None, boton2=None, accion2=None):
    cmd = ["termux-notification", "--id", "rick_unico",
           "--title", t, "--content", c, "--ongoing"]
    if boton and accion:
        cmd += ["--button1", boton, "--button1-action", accion]
    if boton2 and accion2:
        cmd += ["--button2", boton2, "--button2-action", accion2]
    subprocess.run(cmd, stderr=subprocess.DEVNULL)


def log(linea):
    try:
        open(D + "/rick.log", "a").write(linea + "\n")
    except Exception:
        pass


def get_key(nombre):
    if os.path.exists(env_f):
        for l in open(env_f):
            if l.strip().startswith(nombre + "="):
                return l.split("=", 1)[1].strip().strip("\"'")
    return ""


def es_basura(t):
    s = (t or "").strip().lower()
    if len(s.strip(" .!¡¿?,")) < 2:
        return True
    if s.strip(" .!¡¿?,") in {"gracias", "eh", "mmm", "ah", "aja"}:
        return True
    for marca in ["amara.org", "subtitul", "suscríb", "suscrib", "gracias por ver"]:
        if marca in s:
            return True
    return False


def rms(chunk):
    n = len(chunk) // 2
    if n <= 0:
        return 0
    vals = struct.unpack("<%dh" % n, chunk[:n * 2])
    return math.sqrt(sum(v * v for v in vals) / n)


for f in (audio, flag, orden):
    try:
        os.remove(f)
    except OSError:
        pass

notif("🎙️ Rick te escucha...", "Espera 1 segundo y luego HABLA. Si te callas cuento 1, 2, 3 y corto.",
      "✅ TERMINÉ", BTN_PARAR, "⏹ FIN", BTN_FIN)
subprocess.run(["termux-vibrate", "-d", "70"], stderr=subprocess.DEVNULL)

# Grabar WAV PCM para medir el volumen en vivo y cortar por silencio.
subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.15)
subprocess.Popen([
    "termux-microphone-record", "-f", audio,
    "-e", "pcm", "-r", "16000", "-c", "1", "-l", "310"
], stderr=subprocess.DEVNULL)

for _ in range(40):
    if os.path.exists(audio) and os.path.getsize(audio) > 44:
        break
    time.sleep(0.05)

pos = 44
t0 = time.time()
hablo = False
ultimo_sonido = t0
muestras = []
base = 450.0
ultimo_aviso = 0

while True:
    time.sleep(0.12)
    if os.path.exists(flag) or os.path.exists(flag_sesion):
        break
    ahora = time.time()
    try:
        tam = os.path.getsize(audio)
    except OSError:
        tam = 0
    if tam > pos:
        try:
            with open(audio, "rb") as f:
                f.seek(pos)
                nuevo = f.read(min(tam - pos, 64000))
        except OSError:
            nuevo = b""
        pos += len(nuevo)
        if len(nuevo) % 2:
            nuevo = nuevo[:-1]
        if len(nuevo) >= 320:
            nivel = rms(nuevo[-9600:])
            # Primeros 1.0 s: mido el ruido del cuarto y fijo el umbral.
            if len(muestras) < 6 and ahora - t0 < 1.0:
                muestras.append(nivel)
                base = max(500.0, min(900.0, min(muestras) * 1.5 + 150.0))
                log(f"[VOZ] calibrando base={base:.0f} nivel={nivel:.0f}")
            elif nivel > base * 1.2:
                if not hablo:
                    notif("🎙️ Rick te escucha...", "Habla normal. Si te callas cuento 1, 2, 3 y corto. FIN para cerrar.",
                          "✅ TERMINÉ", BTN_PARAR, "⏹ FIN", BTN_FIN)
                    log("[VOZ] voz detectada")
                hablo = True
                ultimo_sonido = ahora
                ultimo_aviso = 0
    if hablo:
        callado = ahora - ultimo_sonido
        if callado >= SILENCIO_FIN:
            log(f"[VOZ] corte por silencio ({callado:.1f}s)")
            break
        if callado >= 0.3:
            cuenta = min(3, int(callado) + 1)
            if cuenta != ultimo_aviso:
                ultimo_aviso = cuenta
                notif("🎙️ Rick te escucha...", f"Te callaste. Cuento {cuenta} de 3. Habla si quieres seguir.",
                      "✅ TERMINÉ", BTN_PARAR, "⏹ FIN", BTN_FIN)
    elif ahora - t0 >= ESPERA_INICIO:
        break
    if ahora - t0 >= MAX_SEG:
        break

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.35)
try:
    os.remove(flag)
except OSError:
    pass
if os.path.exists(flag_sesion):
    log("[VOZ] sesion cerrada por el usuario")
    sys.exit(0)
subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)

if not hablo or not os.path.exists(audio) or os.path.getsize(audio) < MIN_BYTES:
    log("[VOZ] no se detecto voz")
    sys.exit(0)

log(f"[VOZ] grabados {time.time() - t0:.1f} s (adaptable)")

k = get_key("GROQ_API_KEY")
if not k:
    log("[VOZ] falta GROQ_API_KEY en .env")
    notif("⚠️ Rick | Falta clave", "No encontré GROQ_API_KEY en .env")
    sys.exit(0)

notif("🧠 Procesando...", "Transcribiendo...")
b = uuid.uuid4().hex
data = open(audio, "rb").read()
nl = "\r\n"
body = (
    f"--{b}{nl}Content-Disposition: form-data; name=\"file\"; filename=\"voz.wav\"{nl}"
    f"Content-Type: audio/wav{nl}{nl}"
).encode() + data + (
    f"{nl}--{b}{nl}Content-Disposition: form-data; name=\"model\"{nl}{nl}whisper-large-v3-turbo{nl}"
    f"--{b}{nl}Content-Disposition: form-data; name=\"language\"{nl}{nl}es{nl}"
    f"--{b}--{nl}"
).encode()

url = "https://" + "api." + "groq." + "com/openai/v1/audio/transcriptions"
req = urllib.request.Request(url, data=body, headers={
    "Authorization": f"Bearer {k}",
    "User-Agent": "Mozilla/5.0",
    "Content-Type": f"multipart/form-data; boundary={b}"
})

try:
    txt = json.loads(urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="ignore")).get("text", "").strip()
except urllib.error.HTTPError as ex:
    det = ""
    try:
        det = ex.read().decode("utf-8", errors="ignore")[:300]
    except Exception:
        pass
    log(f"[VOZ] HTTPError {ex}: {det}")
    notif("❌ Rick | Error de voz", "No pude entender el audio. Intenta otra vez.")
    sys.exit(0)
except Exception as ex:
    log(f"[VOZ] {type(ex).__name__}: {ex}")
    notif("❌ Rick | Error de voz", "No pude entender el audio. Intenta otra vez.")
    sys.exit(0)

if es_basura(txt):
    log(f"[VOZ] sin palabras claras: {txt!r}")
    sys.exit(0)

notif("👂 Rick escuchó:", txt[:120])
open(orden, "w").write(txt)
