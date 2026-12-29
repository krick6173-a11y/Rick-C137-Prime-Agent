#!/data/data/com.termux/files/usr/bin/bash

echo "1. Creando detector real de silencio (3.0s exactos tras callarte)..."
cat << 'PYMIC' > ~/agente/escuchar_3s.py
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
PYMIC

cat << 'HABEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
exec 9>"$HOME/agente/trabajo/voz.lock"
flock -n 9 || exit 0
pkill -9 -f termux-tts-speak 2>/dev/null

python3 "$HOME/agente/escuchar_3s.py"
python3 "$HOME/agente/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh

echo "2. Actualizando transcribir.py para leer voz.wav..."
python3 -c '
p = "/data/data/com.termux/files/home/agente/transcribir.py"
c = open(p).read().replace("voz.m4a", "voz.wav")
open(p, "w").write(c)
'

echo "3. Asegurando que Rick SIEMPRE responda por voz sin quedarse mudo..."
python3 -c '
p = "/data/data/com.termux/files/home/agente/cerebro.py"
c = open(p).read()
# Fuerza que si la IA devuelve texto plano sin JSON válido, igual lo diga en voz alta
c = c.replace("hablar(raw[:180])", "print(\"RESPUESTA:\", raw, flush=True); hablar(raw[:220])")
open(p, "w").write(c)
'

pkill -9 -f cerebro.py
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 1
echo "✅ Listo. Revisa también el log de la prueba anterior:"
tail -n 15 ~/agente/rick.log
