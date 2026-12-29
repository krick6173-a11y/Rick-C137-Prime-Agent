#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"

# Cortar cualquier escucha previa al instante para evitar colas o repeticiones
pkill -9 -f escuchar_3s.py 2>/dev/null
termux-microphone-record -q 2>/dev/null
rm -f "$D/orden_voz.txt" "$D/trabajo/voz.wav" "$D/bloqueo.lock"

termux-wake-lock
python3 "$D/escuchar_3s.py" >> "$D/rick.log" 2>&1

if [ -s "$D/orden_voz.txt" ]; then
    ORDEN=$(cat "$D/orden_voz.txt")
    rm -f "$D/orden_voz.txt"
    python3 "$D/cerebro.py" --orden "$ORDEN" >> "$D/rick.log" 2>&1
fi

termux-wake-unlock
