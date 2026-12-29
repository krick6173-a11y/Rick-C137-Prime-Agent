import os, sys, json, time, subprocess, urllib.request, uuid

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)
WAV = os.path.join(TRABAJO, "voz.wav")

ENV = {}
env_path = os.path.join(CARPETA, ".env")
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                ENV[k.strip()] = v.strip().strip("'\"")

def hablar(texto):
    subprocess.run(["termux-tts-speak", "-l", "es", "-r", "1.22", texto], stderr=subprocess.DEVNULL)

def whisper_online(wav_path, key):
    if len(key) < 15:
        return ""
    boundary = uuid.uuid4().hex
    with open(wav_path, "rb") as f:
        audio_bytes = f.read()
    partes = [
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nwhisper-large-v3-turbo\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"language\"\r\n\r\nes\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"response_format\"\r\n\r\ntext\r\n".encode(),
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"voz.wav\"\r\nContent-Type: audio/wav\r\n\r\n".encode() + audio_bytes + b"\r\n",
        f"--{boundary}--\r\n".encode()
    ]
    body = b"".join(partes)
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/audio/transcriptions",
        data=body,
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "User-Agent": "RickPrime/1.0"
        }
    )
    try:
        with urllib.request.urlopen(req, timeout=9) as r:
            return r.read().decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""

def stt_offline():
    try:
        out = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
        return out
    except Exception:
        return ""

if os.path.exists(WAV):
    os.remove(WAV)

subprocess.run(["termux-vibrate", "-d", "65"], stderr=subprocess.DEVNULL)
subprocess.run(["play", "-n", "synth", "0.08", "sin", "1050", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run(
    ["rec", "-q", "-r", "16000", "-c", "1", "-b", "16", WAV, "silence", "1", "0.1", "2%", "1", "1.0", "2%", "trim", "0", "12"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

subprocess.run(["play", "-n", "synth", "0.07", "sin", "650", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

texto = ""
if os.path.exists(WAV) and os.path.getsize(WAV) >= 3500:
    texto = whisper_online(WAV, ENV.get("GROQ_API_KEY", ""))

if os.path.exists(WAV):
    os.remove(WAV)

if not texto:
    texto = stt_offline()

basura = ("gracias", "gracias.", "gracias por ver el video", "subtítulos", "amén", "suscríbete")
if not texto or texto.lower().strip(" .!?,") in basura:
    hablar("No capté la orden.")
    sys.exit(0)

subprocess.run(["termux-vibrate", "-d", "45"], stderr=subprocess.DEVNULL)
tmp = os.path.join(TRABAJO, "orden.tmp")
with open(tmp, "w", encoding="utf-8") as f:
    f.write(texto)
os.replace(tmp, os.path.join(TRABAJO, "orden_pendiente.txt"))
