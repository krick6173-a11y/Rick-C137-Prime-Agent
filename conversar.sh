#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"
exec 9>"$D/trabajo/rick_turno.lock"
flock -n 9 || exit 0

limpiar() {
    pkill -9 -f "escuchar_3s.py" 2>/dev/null
    pkill -9 -f "mpv" 2>/dev/null
    pkill -9 -f "termux-microphone-record" 2>/dev/null
    rm -f "$D/trabajo/parar.flag"
    termux-wake-unlock 2>/dev/null
    bash "$D/actualizar_panel.sh" "❄️ En reposo"
}
trap limpiar EXIT INT TERM

# Limpiar restos de una sesión anterior
pkill -9 -f "escuchar_3s.py" 2>/dev/null
pkill -9 -f "termux-microphone-record" 2>/dev/null

# Limpiar dispositivos ADB fantasmas
adb disconnect emulator-5554 >/dev/null 2>&1

TURNOS=0
while [ "$TURNOS" -lt 10 ]; do
    TURNOS=$((TURNOS + 1))
    rm -f "$D/orden_voz.txt"
    termux-wake-lock 2>/dev/null
    python3 "$D/escuchar_3s.py"

    ORDEN=$(cat "$D/orden_voz.txt" 2>/dev/null)
    rm -f "$D/orden_voz.txt"

    # Si no hablaste, se acaba la conversación (sin bucle).
    if [ -z "$ORDEN" ]; then
        break
    fi

    echo "TÚ: $ORDEN"

    if echo "$ORDEN" | grep -iqE "^(duerme|descansa|apágate|apagate|adiós|adios|silencio|cállate|callate)\.?$"; then
        python3 "$D/cerebro.py" --orden "El usuario pidió pausa. Despídete en una frase corta."
        break
    fi

    python3 "$D/cerebro.py" --orden "$ORDEN"
    sleep 1.2
done
