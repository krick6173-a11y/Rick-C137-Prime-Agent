#!/data/data/com.termux/files/usr/bin/bash

echo "=========================================="
echo "   AUDITORÍA DE META: AGENTE RICK C-137   "
echo "=========================================="

# 1. Verificar procesos activos y evitar duplicados
echo -e "\n[1] PROCESOS ACTIVOS:"
ps aux | grep -E "cerebro.py|watchdog.sh" | grep -v grep || echo "-> Ningún proceso de Rick corriendo ahora."

# 2. Verificar núcleo y controles (voz / widget / habilidades)
echo -e "\n[2] ARCHIVOS DEL SISTEMA:"
for file in ~/agente/cerebro.py ~/agente/hablar_ahora.sh ~/.shortcuts/Hablar_con_Rick; do
    if [ -s "$file" ]; then
        echo "-> [OK] $file"
    else
        echo "-> [FALTA O VACÍO] $file"
    fi
done
echo "-> Habilidades instaladas: $(ls -1 ~/agente/habilidades 2>/dev/null | wc -l)"

# 3. Detectar si sigue en modo simulación (dry_run) o en bucle
echo -e "\n[3] DETECCIÓN DE BUCLES Y SIMULACIÓN:"
if grep -rn "dry_run" ~/agente/ 2>/dev/null; then
    echo "-> [ALERTA] Se detectó 'dry_run'. Sigue en modo simulación."
else
    echo "-> [OK] Sin modo simulación evidente en ~/agente/."
fi

# 4. Revisar producción real (guiones, webs, videos)
echo -e "\n[4] PRODUCCIÓN REAL EN PROYECTOS:"
find ~/ -maxdepth 3 \( -name "*.html" -o -name "*.mp4" -o -name "*.md" \) -size +500c 2>/dev/null | head -n 10

# 5. Verificar conexión ADB (control del celular)
echo -e "\n[5] CONEXIÓN ADB:"
adb devices 2>/dev/null | grep -w "device" && echo "-> [OK] ADB conectado." || echo "-> [AVISO] ADB desconectado."

echo -e "\n=========================================="
