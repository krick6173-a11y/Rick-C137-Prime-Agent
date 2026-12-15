#!/data/data/com.termux/files/usr/bin/bash
CARPETA="$HOME/agente"
LOG="$CARPETA/trabajo/watchdog.log"
mkdir -p "$CARPETA/trabajo"

termux-wake-lock 2>/dev/null

while true; do
    if ! pgrep -f "python3.*cerebro.py" > /dev/null; then
        echo "$(date '+%Y-%m-%d %H:%M:%S') - Reiniciando Rick..." >> "$LOG"
        bash "$CARPETA/puerto.sh" >> "$LOG" 2>&1
        bash "$CARPETA/notificacion_unica.sh" 2>/dev/null
        bash "$CARPETA/notificacion_unica.sh" 2>/dev/null
        nohup python3 -u "$CARPETA/cerebro.py" >> "$CARPETA/trabajo/rick.log" 2>&1 &
    fi
    sleep 10
done
