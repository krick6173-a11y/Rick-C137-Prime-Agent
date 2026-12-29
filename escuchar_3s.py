import os, sys, time, subprocess, urllib.request, urllib.error, json, uuid

D = "/data/data/com.termux/files/home/agente"
audio = D + "/trabajo/voz.m4a"
orden = D + "/orden_voz.txt"
env_f = D + "/.env"
flag = D + "/trabajo/parar.flag"
flag_sesion = D + "/trabajo/parar_sesion.flag"
BTN_PARAR = "bash /data/data/com.termux/files/home/agente/parar.sh"
BTN_FIN = "bash /data/data/com.termux/files/home/agente/parar_sesion.sh"
MAX_SEG = 10.0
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

for f in (audio, flag, orden):
    try:
        os.remove(f)
    except OSError:
        pass

notif("🎙️ Rick te escucha...", "Habla ahora. Toca TERMINÉ al acabar, o FIN para cerrar.", "✅ TERMINÉ", BTN_PARAR, "⏹ FIN", BTN_FIN)
subprocess.run(["termux-vibrate", "-d", "70"], stderr=subprocess.DEVNULL)
subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
subprocess.run(["termux-microphone-record", "-f", audio, "-l", "12"], stderr=subprocess.DEVNULL)

t0 = time.time()
while time.time() - t0 < MAX_SEG:
    time.sleep(0.25)
    if os.path.exists(flag) or os.path.exists(flag_sesion):
        break

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.7)
try:
    os.remove(flag)
except OSError:
    pass
if os.path.exists(flag_sesion):
    log("[VOZ] sesion cerrada por el usuario")
    sys.exit(0)
subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)

if not os.path.exists(audio) or os.path.getsize(audio) < MIN_BYTES:
    log("[VOZ] no se grabó audio")
    sys.exit(0)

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
    f"--{b}{nl}Content-Disposition: form-data; name=\"file\"; filename=\"voz.m4a\"{nl}"
    f"Content-Type: audio/mp4{nl}{nl}"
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
