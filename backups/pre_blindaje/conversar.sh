#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
exec 9>"$D/trabajo/rick_turno.lock"
flock -n 9 || exit 0

limpiar() {
    pkill -9 -f "escuchar_3s.py" 2>/dev/null
    termux-wake-unlock 2>/dev/null
    bash "$D/actualizar_panel.sh" "❄️ En reposo"
}
trap limpiar EXIT INT TERM

while true; do
    rm -f "$D/orden_voz.txt"
    python3 "$D/escuchar_3s.py"

    if [ ! -s "$D/orden_voz.txt" ]; then
        termux-wake-unlock 2>/dev/null
        sleep 1.2
        continue
    fi

    ORDEN=$(cat "$D/orden_voz.txt")
    rm -f "$D/orden_voz.txt"
    echo "TÚ: $ORDEN"

    if echo "$ORDEN" | grep -iqE "^(duerme|descansa|apágate|apagate|adiós|adios)\.?$"; then
        python3 "$D/cerebro.py" --orden "El usuario te pidió descansar un momento. Despídete con tu estilo propio recordándole que cuando toque tu botón vuelves al instante."
        break
    fi

    termux-wake-lock 2>/dev/null
    python3 "$D/cerebro.py" --orden "$ORDEN"
    sleep 0.6
done
