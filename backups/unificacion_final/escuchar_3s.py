import os, time, audioop, subprocess, urllib.request, json, uuid

D = "/data/data/com.termux/files/home/agente"
wav_f = D + "/trabajo/voz.wav"
orden = D + "/orden_voz.txt"
env_f = D + "/.env"

def panel(msg):
    subprocess.run(["bash", D + "/actualizar_panel.sh", msg], stderr=subprocess.DEVNULL)

def get_key(k):
    if os.path.exists(env_f):
        for l in open(env_f, encoding="utf-8"):
            if l.strip().startswith(k + "="):
                return l.split("=", 1)[1].strip().strip("\"'")
    return ""

panel("🎙️ Habla ahora...")
subprocess.Popen(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)

subprocess.Popen([
    "termux-microphone-record", "-f", wav_f,
    "-e", "pcm", "-r", "16000", "-c", "1", "-l", "60"
], stderr=subprocess.DEVNULL)

# Esperar solo lo mínimo a que se cree la cabecera WAV
for _ in range(20):
    if os.path.exists(wav_f) and os.path.getsize(wav_f) > 44:
        break
    time.sleep(0.05)

pos_leida = 44
silencio = 0.0
hablo = False
ruido_base = 380
muestras_calibracion = []

for i in range(300):  # Paso de 0.2s (hasta 60s máx)
    time.sleep(0.2)
    if not os.path.exists(wav_f):
        break
    tam = os.path.getsize(wav_f)
    if tam <= pos_leida:
        continue
    with open(wav_f, "rb") as f:
        f.seek(pos_leida)
        chunk = f.read(tam - pos_leida)
    pos_leida = tam
    if len(chunk) < 4:
        continue
    if len(chunk) % 2 != 0:
        chunk = chunk[:-1]
    energia = audioop.rms(chunk, 2)

    # Primeros 0.4s miden el ruido ambiente real del cuarto
    if i < 1:
        muestras_calibracion.append(energia)
        ruido_base = min(850, max(350, int(sum(muestras_calibracion) / len(muestras_calibracion) * 1.25)))
        continue

    if energia > ruido_base:
        hablo = True
        silencio = 0.0
    else:
        silencio += 0.2

    # Te callaste -> cuenta 1, 2, 3 segundos exactos y corta el micrófono
    if hablo and silencio >= 3.0:
        break
    # Si nunca empezaste a hablar en 5 segundos, apaga solo
    if not hablo and silencio >= 5.0:
        break

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
subprocess.Popen(["termux-vibrate", "-d", "30"], stderr=subprocess.DEVNULL)

if not hablo or not os.path.exists(wav_f) or os.path.getsize(wav_f) < 4000:
    panel("❄️ Listo (Sin voz)")
    os._exit(0)

panel("⚡ Procesando voz...")
k = get_key("GROQ_API_KEY")
b = uuid.uuid4().hex
data = open(wav_f, "rb").read()
nl = "\r\n"
body = (
    f"--{b}{nl}Content-Disposition: form-data; name=\"file\"; filename=\"voz.wav\"{nl}"
    f"Content-Type: audio/wav{nl}{nl}"
).encode() + data + (
    f"{nl}--{b}{nl}Content-Disposition: form-data; name=\"model\"{nl}{nl}whisper-large-v3-turbo{nl}"
    f"--{b}{nl}Content-Disposition: form-data; name=\"language\"{nl}{nl}es{nl}"
    f"--{b}--{nl}"
).encode()

url = "".join(["ht", "tps://api.", "groq.", "com/openai/v1/audio/transcriptions"])
req = urllib.request.Request(url, data=body, headers={
    "Authorization": f"Bearer {k}",
    "User-Agent": "Mozilla/5.0",
    "Content-Type": f"multipart/form-data; boundary={b}"
})

try:
    txt = json.loads(urllib.request.urlopen(req, timeout=12).read().decode())["text"].strip()
    if txt:
        open(orden, "w", encoding="utf-8").write(txt)
    else:
        panel("❄️ Listo (No entendí)")
except Exception as e:
    panel(f"Error red: {str(e)[:22]}")
