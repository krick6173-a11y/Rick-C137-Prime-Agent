import os, time, subprocess, urllib.request, json, uuid

D = "/data/data/com.termux/files/home/agente"
audio = D + "/trabajo/voz.m4a"
orden = D + "/orden_voz.txt"
env_f = D + "/.env"
BTN = "am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/hablar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"

def notif(t, c):
    subprocess.run([
        "termux-notification", "--id", "rick_unico",
        "--title", t, "--content", c, "--ongoing",
        "--button1", "HABLAR", "--button1-action", BTN
    ], stderr=subprocess.DEVNULL)

def get_key(nombre):
    if os.path.exists(env_f):
        for l in open(env_f):
            if l.strip().startswith(nombre + "="):
                return l.split("=", 1)[1].strip().strip("\"'")
    return ""

if os.path.exists(audio):
    os.remove(audio)

notif("🎙️ Rick escuchando...", "Habla todo lo que quieras (corta tras 3s en silencio)")
subprocess.run(["termux-vibrate", "-d", "70"], stderr=subprocess.DEVNULL)

# Una sola llamada limpia al servicio de Android (evita MediaRecorder.stop failed)
subprocess.run(["termux-microphone-record", "-f", audio, "-l", "60"], stderr=subprocess.DEVNULL)

# Esperar 2.5s mínimos antes de permitir detener (garantiza que MediaRecorder inicialice bien)
time.sleep(2.5)

ultimo_tam = os.path.getsize(audio) if os.path.exists(audio) else 0
silencio = 0.0
hablo = False

for _ in range(110):  # hasta 55 segundos continuos
    time.sleep(0.5)
    if not os.path.exists(audio):
        break
    tam = os.path.getsize(audio)
    diff = tam - ultimo_tam
    ultimo_tam = tam

    if diff > 1350:
        hablo = True
        silencio = 0.0
    else:
        silencio += 0.5

    if hablo and silencio >= 3.0:
        break
    if not hablo and silencio >= 7.0:
        break

# Un único cierre limpio
subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.4)
subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)

if not hablo or not os.path.exists(audio) or os.path.getsize(audio) < 3000:
    notif("❄️ Rick Prime | Frío", "No escuché voz. Toca HABLAR cuando quieras.")
    exit(0)

notif("🧠 Procesando...", "Transcribiendo...")
k = get_key("GROQ_API_KEY")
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
    txt = json.loads(urllib.request.urlopen(req, timeout=25).read().decode())["text"].strip()
    if txt:
        notif("👂 Rick escuchó:", txt)
        open(orden, "w").write(txt)
    else:
        notif("❄️ Rick Prime | Frío", "Sin palabras claras. Toca HABLAR.")
except Exception as e:
    notif("❌ Error Voz", str(e)[:55])
