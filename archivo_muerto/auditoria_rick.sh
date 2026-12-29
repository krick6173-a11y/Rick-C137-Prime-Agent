#!/data/data/com.termux/files/usr/bin/bash
echo "=== 1. PROCESOS ACTIVOS DE RICK ==="
ps aux | grep -E "python|cerebro|vigilante|adb" | grep -v grep

echo -e "\n=== 2. CONEXIÓN ADB ==="
adb devices

echo -e "\n=== 3. TEMPERATURA Y BATERÍA ==="
termux-battery-status | grep -E "temperature|percentage|status"

echo -e "\n=== 4. ARCHIVOS Y TAMAÑOS EN ~/agente ==="
ls -lh ~/agente ~/agente/habilidades 2>/dev/null

echo -e "\n=== 5. ÚLTIMOS ERRORES EN LOGS ==="
tail -n 20 ~/agente/*.log 2>/dev/null || echo "Sin archivos .log"

echo -e "\n=== 6. MEMORIA GUARDADA (Primeras 15 líneas) ==="
head -n 15 ~/agente/memoria_rick.txt 2>/dev/null || echo "Sin memoria_rick.txt"
