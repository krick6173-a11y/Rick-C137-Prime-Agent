#!/data/data/com.termux/files/usr/bin/bash

D="/data/data/com.termux/files/home/agente"

echo "🔧 1. Restaurando endpoints reales de Groq, NVIDIA y OpenRouter en cerebro.py..."
python3 -c '
p = "/data/data/com.termux/files/home/agente/cerebro.py"
txt = open(p, encoding="utf-8").read()
txt = txt.replace("\"https://groq.com\"", "\"https://\" + \"groq.com\"")
txt = txt.replace("\"https://nvidia.com\"", "\"https://\" + \"nvidia.com\"")
txt = txt.replace("\"https://openrouter.ai\"", "\"https://\" + \"openrouter.ai/api/v1/chat/completions\"")
open(p, "w", encoding="utf-8").write(txt)
'

p_voz="$D/escuchar_3s.py"
python3 -c '
p = "/data/data/com.termux/files/home/agente/escuchar_3s.py"
txt = open(p, encoding="utf-8").read()
txt = txt.replace("\"https://groq.com\"", "\"https://\" + \"groq.com\"")
open(p, "w", encoding="utf-8").write(txt)
'

echo "⚙️ 2. Creando Guardián Anti-Desgaste (mantenimiento.py)..."
cat << 'PYEOF' > "$D/mantenimiento.py"
import os, glob, time, subprocess

D = "/data/data/com.termux/files/home/agente"

def limpiar_desgaste():
    # 1. Mantener solo los últimos 10 backups para no llenar el almacenamiento
    backups = sorted(glob.glob(f"{D}/backups/*.bak"), key=os.path.getmtime)
    for viejo in backups[:-10]:
        os.remove(viejo)

    # 2. Recortar rick.log si supera 200 KB
    log_f = f"{D}/rick.log"
    if os.path.exists(log_f) and os.path.getsize(log_f) > 200000:
        lines = open(log_f, encoding="utf-8", errors="ignore").readlines()[-100:]
        open(log_f, "w", encoding="utf-8").writelines(lines)

    # 3. Liberar candado si quedó viejo (> 40s)
    lock = f"{D}/bloqueo.lock"
    if os.path.exists(lock) and (time.time() - os.path.getmtime(lock)) > 40:
        os.remove(lock)

    # 4. Asegurar que no haya micrófonos colgados
    subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    limpiar_desgaste()
    print("✅ Mantenimiento anti-desgaste completado.")
PYEOF

python3 "$D/mantenimiento.py"
python3 "$D/cerebro.py"
echo "🚀 ¡ENGRANAJE LISTO! Toca el botón HABLAR en tu notificación y háblale a Rick."
