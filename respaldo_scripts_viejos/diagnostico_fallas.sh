#!/data/data/com.termux/files/usr/bin/bash
clear
echo "=================================================="
echo "   DIAGNOSTICO DE FALLAS REALES - RICK"
echo "=================================================="

echo -e "\n[1] ¿POR QUE SE CALIENTA? (Uso de CPU y procesos pesados)"
ps -eo pid,pcpu,pmem,comm,args --sort=-pcpu | head -n 8
TEMP=$(termux-battery-status 2>/dev/null | grep temperature | awk '{print $2}' | tr -d ',')
echo "  -> Temperatura actual batería: ${TEMP:-Desconocida} °C"

echo -e "\n[2] ¿POR QUE NO ESCUCHA? (Prueba de micrófono y grabador)"
which termux-microphone-record rec arecord ffmpeg >/dev/null 2>&1 && echo "  -> Herramientas de audio instaladas: OK" || echo "  -> FALLA: Falta termux-api o sox/ffmpeg para grabar."
if [ -f "$HOME/agente/hablar_ahora.sh" ]; then
    echo "  -> Revisando hablar_ahora.sh:"
    bash -n "$HOME/agente/hablar_ahora.sh" 2>&1 || echo "  -> ERROR DE SINTAXIS en hablar_ahora.sh"
    grep -E "rec|termux-microphone|whisper|transcribir" "$HOME/agente/hablar_ahora.sh" | head -n 5 | sed 's/^/      /'
else
    echo "  -> FALLA: No existe ~/agente/hablar_ahora.sh"
fi

echo -e "\n[3] ¿POR QUE NO OBEDECE O SE TRABA? (Sintaxis y errores de cerebro.py)"
if [ -f "$HOME/agente/cerebro.py" ]; then
    python3 -m py_compile "$HOME/agente/cerebro.py" 2>&1 && echo "  -> Sintaxis cerebro.py: OK" || echo "  -> FALLA CRITICA DE SINTAXIS EN cerebro.py"
    echo "  -> Ultimos errores registrados en logs:"
    grep -iE "error|exception|traceback|failed|timeout|401|429|no escuch" "$HOME/agente/"*.log "$HOME/agente/"*.txt 2>/dev/null | tail -n 8 | sed 's/^/      /'
else
    echo "  -> FALLA: No existe ~/agente/cerebro.py"
fi

echo -e "\n[4] ¿HAY INTERNET Y CONEXION A LAS APIs?"
ping -c 1 -W 2 8.8.8.8 >/dev/null 2>&1 && echo "  -> Internet: CONECTADO" || echo "  -> FALLA: Sin salida a internet (Wi-Fi/Datos caídos)"

echo -e "\n[5] ¿ESTA BLOQUEADO ADB O CONTROL DE PANTALLA?"
if command -v adb >/dev/null 2>&1; then
    adb devices | grep -v "List" | sed 's/^/  -> ADB: /'
else
    echo "  -> ADB no instalado."
fi

echo -e "\n=================================================="
