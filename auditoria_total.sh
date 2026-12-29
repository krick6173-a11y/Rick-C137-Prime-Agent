#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"

echo "=== 1. ARCHIVOS Y TAMAÑOS EN ~/agente ==="
ls -lh "$D" | grep -v "^total"

echo -e "\n=== 2. WIDGET EN ~/.shortcuts ==="
ls -la ~/.shortcuts/ 2>/dev/null || echo "FALTA carpeta ~/.shortcuts"

echo -e "\n=== 3. TEMPERATURA, VOLUMEN Y BATERÍA ==="
termux-battery-status | grep -E "temperature|percentage|status"
termux-volume | grep -A 3 '"stream": "music"'

echo -e "\n=== 4. ESTADO DE ADB ==="
adb devices

echo -e "\n=== 5. MOTORES IA CALIBRADOS ==="
if [ -f "$D/motores_activos.json" ]; then
  cat "$D/motores_activos.json" | grep -E '"model"|"url"'
else
  echo "FALTA motores_activos.json"
fi

echo -e "\n=== 6. SINTAXIS DE TODOS LOS SCRIPTS .py ==="
for f in "$D"/*.py; do
  [ -f "$f" ] && python3 -m py_compile "$f" && echo "OK: $(basename $f)" || echo "ERROR: $(basename $f)"
done

echo -e "\n=== 7. PROCESOS ACTIVOS (Evitar duplicados o bloqueos) ==="
ps aux | grep -E "python|termux-microphone|termux-tts|hablar_ahora" | grep -v grep || echo "Ningún proceso trabado."

echo -e "\n=== 8. ÚLTIMAS 15 LÍNEAS DEL LOG (rick.log) ==="
tail -n 15 "$D/rick.log" 2>/dev/null || echo "Sin errores registrados en rick.log"
