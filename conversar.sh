#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"
exec 9>"$D/trabajo/rick_turno.lock"
flock -n 9 || exit 0

limpiar() {
    pkill -9 -f "escuchar_3s.py" 2>/dev/null
    pkill -9 -f "mpv" 2>/dev/null
    pkill -9 -f "termux-microphone-record" 2>/dev/null
    rm -f "$D/trabajo/parar.flag" "$D/trabajo/parar_sesion.flag" "$D/trabajo/orden_voz.txt"
    termux-wake-unlock 2>/dev/null
    bash "$D/actualizar_panel.sh" "❄️ En reposo"
}
trap limpiar EXIT INT TERM

# Limpiar restos de una sesión anterior
pkill -9 -f "escuchar_3s.py" 2>/dev/null
pkill -9 -f "termux-microphone-record" 2>/dev/null

# Limpiar dispositivos ADB fantasmas
adb disconnect emulator-5554 >/dev/null 2>&1

# Conversacion tipo Gemini: escucha, responde y vuelve a escuchar.
# Hasta 10 turnos. Cada turno graba lo que hables y corta al callarte.
# Se cierra con "adiós", "para", "silencio", con el boton FIN,
# o cuando no se oye nada.
rm -f "$D/trabajo/parar.flag" "$D/trabajo/parar_sesion.flag" "$D/orden_voz.txt"
termux-wake-lock 2>/dev/null

TURNOS=0
while [ "$TURNOS" -lt 10 ]; do
    TURNOS=$((TURNOS + 1))
    rm -f "$D/orden_voz.txt"
    python3 "$D/escuchar_3s.py"

    if [ -f "$D/trabajo/parar_sesion.flag" ]; then
        break
    fi

    ORDEN=$(cat "$D/orden_voz.txt" 2>/dev/null)
    rm -f "$D/orden_voz.txt"

    if [ -z "$ORDEN" ]; then
        break
    fi

    echo "TÚ: $ORDEN"

    if echo "$ORDEN" | grep -iqE "^(rick[, ]*)?(duerme|descansa|apágate|apagate|adiós|adios|silencio|cállate|callate|para|stop|basta|chau|hasta luego)\.?$"; then
        python3 "$D/cerebro.py" --orden "El usuario pidió pausa. Despídete en una frase corta."
        break
    fi

    python3 "$D/cerebro.py" --orden "$ORDEN"

    if [ -f "$D/trabajo/parar_sesion.flag" ]; then
        break
    fi

    # Pequeña pausa para que no se grabe el eco de la voz de Rick.
    sleep 1.0
done
