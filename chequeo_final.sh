#!/data/data/com.termux/files/usr/bin/bash
echo "=== 1. ARCHIVOS EN ~/agente ==="
ls -lh ~/agente/ | grep -E "cerebro|habilidades|sistema_salud|escuchar|hablar|enfriar|\.env"

echo -e "\n=== 2. TEMPERATURA Y BATERÍA ==="
termux-battery-status | grep -E "temperature|percentage|status"

echo -e "\n=== 3. ESTADO DE ADB ==="
adb devices

echo -e "\n=== 4. CLAVES API EN .env ==="
if [ -f ~/agente/.env ]; then
  grep -E "API_KEY|KEY" ~/agente/.env | sed 's/=.*/=***CONFIGURADA***/'
else
  echo "FALTA archivo .env"
fi

echo -e "\n=== 5. PROCESOS ACTIVOS (Evitar duplicados o bucles) ==="
ps aux | grep -E "python|termux-microphone|termux-tts" | grep -v grep

echo -e "\n=== 6. VERIFICACIÓN DE SINTAXIS PYTHON ==="
for f in ~/agente/*.py; do
  [ -f "$f" ] && python3 -m py_compile "$f" && echo "OK: $(basename $f)" || echo "ERROR EN: $(basename $f)"
done
