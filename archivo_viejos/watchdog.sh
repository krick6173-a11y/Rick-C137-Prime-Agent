#!/data/data/com.termux/files/usr/bin/bash
CARPETA="$HOME/agente"
mkdir -p "$CARPETA/logs" "$CARPETA/trabajo"

while true; do
    python3 "$CARPETA/habilidades/auto_doctor.py" >/dev/null 2>&1
    if ! pgrep -f "python3 -u $CARPETA/cerebro.py" >/dev/null; then
        nohup python3 -u "$CARPETA/cerebro.py" >> "$CARPETA/rick.log" 2>&1 &
    fi
    if ! pgrep -f "$CARPETA/ojo_continuo.sh" >/dev/null; then
        nohup bash "$CARPETA/ojo_continuo.sh" >/dev/null 2>&1 &
    fi
    sleep 5
done
