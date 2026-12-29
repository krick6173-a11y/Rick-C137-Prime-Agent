#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
pkill -9 -f cerebro.py 2>/dev/null
pkill -9 -f escuchar_3s.py 2>/dev/null
termux-microphone-record -q 2>/dev/null
rm -f "$D/bloqueo.lock"
python3 "$D/mantenimiento.py" >/dev/null 2>&1
termux-wake-unlock
termux-toast "❄️ Celular y Rick en reposo frío (0% CPU)"
python3 "$D/cerebro.py"
