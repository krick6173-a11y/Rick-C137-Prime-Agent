import os, time, struct, subprocess

D = os.path.expanduser("~/agente")
T = os.path.join(D, "trabajo")
os.makedirs(T, exist_ok=True)
wav_path = os.path.join(T, "voz.wav")
m4a_path = os.path.join(T, "voz.m4a")

for p in [wav_path, m4a_path, os.path.join(T, "orden_lista.txt")]:
    if os.path.exists(p):
        os.remove(p)

subprocess.run(["termux-microphone-record", "-q"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.15)
subprocess.run(["termux-vibrate", "-d", "60"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# Graba en WAV PCM 16kHz mono sin compresión para medir el volumen real de tu voz
subprocess.Popen(
    ["termux-microphone-record", "-f", wav_path, "-l", "60", "-e", "pcm", "-r", "16000", "-c", "1"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

# Espera 1.5s a que arranque el micrófono
time.sleep(1.5)

pos = 44  # Salta cabecera WAV
hablo = False
silencio_seg = 0.0
umbral_voz = 550  # Amplitud PCM real (hablar > 800, silencio < 350)

inicio = time.time()
while time.time() - inicio < 58:
    time.sleep(0.25)
    if not os.path.exists(wav_path):
        continue
    tam = os.path.getsize(wav_path)
    if tam <= pos + 1600:
        continue

    with open(wav_path, "rb") as f:
        f.seek(pos)
        bloque = f.read(tam - pos)
    pos = tam

    # Calcula energía promedio del audio en estos 0.25s
    n = len(bloque) // 2
    if n > 0:
        muestras = struct.unpack(f"<{n}h", bloque[:n*2])
        energia = sum(abs(x) for x in muestras) / n
        if energia > umbral_voz:
            hablo = True
            silencio_seg = 0.0
        elif hablo:
            silencio_seg += 0.25

    # Si ya hablaste y llevas 3.0 segundos callado, apaga al instante
    if hablo and silencio_seg >= 3.0:
        break

subprocess.run(["termux-microphone-record", "-q"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.15)
subprocess.run(["termux-vibrate", "-d", "40"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
