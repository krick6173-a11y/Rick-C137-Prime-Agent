#!/data/data/com.termux/files/usr/bin/bash

echo "1. Limpiando procesos y notificaciones..."
pkill -9 -f python
pkill -9 -f termux-microphone-record
termux-notification-remove rick_prime 2>/dev/null
termux-notification-remove rick_prime_unico 2>/dev/null
rm -f ~/agente/trabajo/*.lock ~/agente/trabajo/voz.* ~/agente/trabajo/orden_lista.txt

echo "2. Reparando hablar_ahora.sh..."
cat << 'HABEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
exec 9>"$HOME/agente/trabajo/voz.lock"
flock -n 9 || exit 0
pkill -9 -f termux-tts-speak 2>/dev/null

D="$HOME/agente"
T="$D/trabajo"
M="$T/voz.m4a"
rm -f "$M" "$T/voz.wav" "$T/orden_lista.txt"

termux-microphone-record -q >/dev/null 2>&1
sleep 0.2
termux-vibrate -d 60
termux-microphone-record -f "$M" -l 12 -e aac -r 16000 -c 1 >/dev/null 2>&1

sleep 2.0
ANT=0
SIL=0
for i in $(seq 1 20); do
    sleep 0.5
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT
    if [ "$ACT" -gt 3000 ] && [ "$DIFF" -lt 900 ]; then
        SIL=$((SIL + 1))
    else
        SIL=0
    fi
    [ "$SIL" -ge 5 ] && break
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.3
termux-vibrate -d 40
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh

echo "3. Reparando transcribir.py..."
cat << 'TRANSEOF' > ~/agente/transcribir.py
import os, json, subprocess, sys

D = os.path.expanduser("~/agente")
T = os.path.join(D, "trabajo")
audio_file = os.path.join(T, "voz.m4a")
sys.path.insert(0, D)

from agentes_prime import ENV, hablar

k = ENV.get("GROQ_API_KEY", "").strip()
u = "https://groq.com"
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
TRANSEOF

echo "4. Eliminando dumpsys y bajando CPU en cerebro.py..."
python3 -c '
p = "/data/data/com.termux/files/home/agente/cerebro.py"
c = open(p).read()

viejo_temp = """def temp_bateria():
    try:
        out = subprocess.check_output("dumpsys battery | grep temperature", shell=True, text=True)
        val = int(out.split(":")[1].strip())
        return val / 10.0
    except Exception:
        return 32.0"""

nuevo_temp = """def temp_bateria():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as f:
            return round(int(f.read().strip()) / 1000.0, 1)
    except Exception:
        return 33.0"""

c = c.replace(viejo_temp, nuevo_temp)
c = c.replace("https://openrouter.ai", "https://openrouter.ai")
if "time.sleep(0.6)" not in c and "flag =" in c:
    c = c.replace("flag =", "time.sleep(0.6)\n            flag =")
open(p, "w").write(c)
'

echo "5. Configurando autoarranque en Termux:Boot..."
mkdir -p ~/.termux/boot
cat << 'BOOTEOF' > ~/.termux/boot/iniciar_rick.sh
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
sleep 10
pkill -9 -f cerebro.py 2>/dev/null
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
BOOTEOF
chmod +x ~/.termux/boot/iniciar_rick.sh

echo "6. Iniciando Rick C-137..."
termux-wake-lock
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 2
ps aux | grep cerebro.py | grep -v grep
cat ~/agente/rick.log
