#!/data/data/com.termux/files/usr/bin/bash

echo "=========================================="
echo "   AUDITORÍA TOTAL DE RICK C-137 PRIME"
echo "=========================================="

echo -e "\n[1] PROCESOS ACTIVOS (Python / Audio / Watchdog)"
ps -ef | grep -E "cerebro|watchdog|rick|rec|sox|termux" | grep -v grep

echo -e "\n[2] ARCHIVOS EN ~/agente Y PERMISOS"
ls -la ~/agente/
echo "--- Habilidades ---"
ls -la ~/agente/habilidades/ 2>/dev/null || echo "Sin carpeta habilidades"
echo "--- Shortcuts / Widget (~/.shortcuts) ---"
ls -la ~/.shortcuts/ 2>/dev/null || echo "Sin carpeta ~/.shortcuts"

echo -e "\n[3] SINTAXIS DE SCRIPTS PYTHON"
for f in ~/agente/*.py ~/agente/habilidades/*.py; do
    [ -f "$f" ] && python3 -m py_compile "$f" && echo "OK: $f" || [ -f "$f" ] && echo "ERROR DE SINTAXIS: $f"
done

echo -e "\n[4] ESTADO DE CONEXIÓN ADB"
adb devices 2>/dev/null || echo "ADB no instalado o sin daemon"

echo -e "\n[5] PAQUETES CLAVE DE TERMUX Y API"
for cmd in python3 termux-notification termux-tts-speak termux-microphone-record rec jq curl adb; do
    command -v $cmd >/dev/null && echo "OK: $cmd" || echo "FALTA: $cmd"
done

echo -e "\n[6] ÚLTIMOS LOGS Y ERRORES"
for log in ~/agente/*.log ~/agente/logs/*.log; do
    if [ -f "$log" ]; then
        echo "--- $log (últimas 15 líneas) ---"
        tail -n 15 "$log"
    fi
done

echo -e "\n[7] ESTADO ACTUAL Y COLA DE ÓRDENES"
ls -la ~/agente/*.txt ~/agente/*.json 2>/dev/null
echo "=========================================="
