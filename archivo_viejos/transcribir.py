import os, json, subprocess, sys

D = os.path.expanduser("~/agente")
T = os.path.join(D, "trabajo")
audio_file = os.path.join(T, "voz.wav")
sys.path.insert(0, D)

from agentes_prime import ENV, hablar

k = ENV.get("GROQ_API_KEY", "").strip()
u = "https://api.groq.com" + "/openai/v1/audio/transcriptions"
txt = ""

if os.path.exists(audio_file) and os.path.getsize(audio_file) > 1500 and len(k) > 15:
    cmd = [
        "curl", "-s", "--max-time", "12", "-X", "POST", u,
        "-H", f"Authorization: Bearer {k}",
        "-F", f"file=@{audio_file}",
        "-F", "model=whisper-large-v3-turbo",
        "-F", "language=es"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True).stdout
    try:
        txt = json.loads(res).get("text", "")
    except Exception:
        pass

if os.path.exists(audio_file):
    os.remove(audio_file)

if txt.strip():
    with open(os.path.join(T, "orden_lista.txt"), "w", encoding="utf-8") as f:
        f.write(txt.strip())
else:
    hablar("No escuché voz.")
