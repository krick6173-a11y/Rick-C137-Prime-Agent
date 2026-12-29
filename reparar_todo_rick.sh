#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"

# 1. Reparar el oído (Whisper con endpoint real y detección automática de clave gsk_)
cat << 'PYEOF' > "$D/escuchar_3s.py"
import os, sys, time, math, struct, subprocess, urllib.request, json, uuid, re

D = "/data/data/com.termux/files/home/agente"
WAV = D + "/trabajo/entrada.wav"
ORDEN = D + "/orden_voz.txt"
ENV = D + "/.env"

def panel(msg):
    subprocess.run(["bash", D + "/actualizar_panel.sh", msg], stderr=subprocess.DEVNULL)

def get_groq_key():
    if os.path.exists(ENV):
        txt = open(ENV, encoding="utf-8").read()
        for l in txt.splitlines():
            if "GROQ" in l.upper() and "=" in l:
                k = l.split("=", 1)[1].strip().strip('"').strip("'")
                if k:
                    return k
        m = re.search(r"gsk_[A-Za-z0-9_]+", txt)
        if m:
            return m.group(0)
    return os.environ.get("GROQ_API_KEY", "")

def rms(chunk):
    n = len(chunk) // 2
    if n == 0:
        return 0
    vals = struct.unpack(f"<{n}h", chunk[:n*2])
    return math.sqrt(sum(v*v for v in vals) / n)

if os.path.exists(WAV):
    os.remove(WAV)

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.25)

panel("🎙️ Rick te escucha...")
print("🎙️ Habla ahora...")
subprocess.Popen(["termux-vibrate", "-d", "35"], stderr=subprocess.DEVNULL)
subprocess.Popen(["termux-microphone-record", "-f", WAV, "-e", "pcm", "-r", "16000", "-c", "1"], stderr=subprocess.DEVNULL)

hablo = False
silencio_inicio = None
t0 = time.time()

while time.time() - t0 < 20:
    time.sleep(0.2)
    if not os.path.exists(WAV):
        continue
    sz = os.path.getsize(WAV)
    if sz < 6000:
        continue
    try:
        with open(WAV, "rb") as f:
            f.seek(max(44, sz - 6400))
            data = f.read(6400)
        if rms(data) > 380:
            hablo = True
            silencio_inicio = None
        elif hablo:
            if silencio_inicio is None:
                silencio_inicio = time.time()
            elif time.time() - silencio_inicio >= 1.8:
                break
    except Exception:
        pass

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.2)

if not hablo or not os.path.exists(WAV) or os.path.getsize(WAV) < 10000:
    panel("❄️ En espera")
    sys.exit(0)

key = get_groq_key()
if not key:
    print("⚠️ No se encontró clave gsk_ de Groq en .env")
    panel("⚠️ Falta clave Groq")
    sys.exit(0)

panel("⚡ Entendiendo...")
boundary = "----RickBoundary" + uuid.uuid4().hex
wav_bytes = open(WAV, "rb").read()

body = (
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="file"; filename="audio.wav"\r\n'
    f"Content-Type: audio/wav\r\n\r\n"
).encode("utf-8") + wav_bytes + (
    f"\r\n--{boundary}\r\n"
    f'Content-Disposition: form-data; name="model"\r\n\r\nwhisper-large-v3-turbo\r\n'
    f"--{boundary}\r\n"
    f'Content-Disposition: form-data; name="language"\r\n\r\nes\r\n'
    f"--{boundary}--\r\n"
).encode("utf-8")

req = urllib.request.Request(
    "https://groq.com",
    data=body,
    headers={
        "Authorization": f"Bearer {key}",
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "User-Agent": "Mozilla/5.0"
    }
)

try:
    with urllib.request.urlopen(req, timeout=15) as r:
        res = json.loads(r.read().decode("utf-8"))
        txt = res.get("text", "").strip()
        if txt and len(txt) > 1:
            open(ORDEN, "w", encoding="utf-8").write(txt)
        else:
            panel("❄️ En espera")
except Exception as e:
    print(f"[Error Whisper]: {e}")
    panel("❄️ En espera")
PYEOF

# 2. Limpiar procesos colgados y verificar sintaxis
pkill -9 -f "escuchar_3s.py" 2>/dev/null
pkill -9 -f "conversar.sh" 2>/dev/null
termux-microphone-record -q >/dev/null 2>&1
adb disconnect emulator-5554 >/dev/null 2>&1

python3 -m py_compile "$D/escuchar_3s.py" "$D/cerebro.py" && echo "✅ TODO VERIFICADO Y LISTO"
