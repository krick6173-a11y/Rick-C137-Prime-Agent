#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"
exec 9>"$D/trabajo/rick_turno.lock"
flock -n 9 || exit 0

limpiar() {
    pkill -9 -f "escuchar_3s.py" 2>/dev/null
    pkill -9 -f "mpv" 2>/dev/null
    pkill -9 -f "termux-microphone-record" 2>/dev/null
    termux-wake-unlock 2>/dev/null
    bash "$D/actualizar_panel.sh" "❄️ En reposo"
}
trap limpiar EXIT INT TERM

# Limpiar restos de una sesión anterior antes de empezar
pkill -9 -f "escuchar_3s.py" 2>/dev/null
pkill -9 -f "termux-microphone-record" 2>/dev/null

# Limpiar dispositivos ADB fantasmas antes de iniciar
adb disconnect emulator-5554 >/dev/null 2>&1

while true; do
    rm -f "$D/orden_voz.txt"
    python3 "$D/escuchar_3s.py"

    if [ ! -s "$D/orden_voz.txt" ]; then
        termux-wake-unlock 2>/dev/null
        sleep 1.5
        continue
    fi

    ORDEN=$(cat "$D/orden_voz.txt")
    rm -f "$D/orden_voz.txt"
    echo "TÚ: $ORDEN"

    if echo "$ORDEN" | grep -iqE "^(duerme|descansa|apágate|apagate|adiós|adios|silencio|cállate|callate)\.?$"; then
        python3 "$D/cerebro.py" --orden "El usuario pidió pausa. Despídete en una frase corta."
        break
    fi

    termux-wake-lock 2>/dev/null
    python3 "$D/cerebro.py" --orden "$ORDEN"
    # Pausa obligatoria post-respuesta para evitar que el micrófono capte el final del audio
    sleep 1.5
done
