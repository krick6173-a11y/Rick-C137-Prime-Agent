#!/data/data/com.termux/files/usr/bin/bash

echo "=== 1. MATANDO PROCESOS FANTASMA DE AUTONOMIA ==="
pkill -9 -f "autonomia_rick.py" 2>/dev/null
pkill -9 -f "cerebro.py" 2>/dev/null
pkill -9 -f "watchdog.sh" 2>/dev/null
pkill -9 -f "mpv" 2>/dev/null
rm -f ~/agente/trabajo/voz.lock 2>/dev/null

echo "=== 2. ESTADO REAL DEL SISTEMA (LO QUE FALTABA VER) ==="
echo "--- ADB ---"
adb devices
echo "--- HABILIDADES ---"
ls -la ~/agente/habilidades/
echo "--- APIS ---"
grep -rnE "API_KEY|GROQ|OPENROUTER|NVIDIA" ~/agente/*.py 2>/dev/null | sed 's/=.*/=***OCULTO***/'

echo -e "\n=== 3. PREGUNTANDO A RICK SUS LÍMITES REALES ==="
python3 - << 'PY'
import sys
sys.path.insert(0, "/data/data/com.termux/files/home/agente")
import subprocess, os

# Revisar si ADB responde
adb_out = subprocess.getoutput("adb devices")
adb_ok = "device" in adb_out.replace("List of devices attached", "")

# Revisar habilidades
habs = os.listdir("/data/data/com.termux/files/home/agente/habilidades") if os.path.exists("/data/data/com.termux/files/home/agente/habilidades") else []

print(f"ADB conectado: {adb_ok}")
print(f"Habilidades detectadas: {habs}")
PY
