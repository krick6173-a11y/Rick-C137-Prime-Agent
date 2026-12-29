#!/data/data/com.termux/files/usr/bin/bash
echo "====================================================="
echo " 🔎 REVISIÓN TOTAL DEL SISTEMA RICK C-137 PRIME"
echo "====================================================="

echo -e "\n--- [1] PROCESOS CORRIENDO AHORA ---"
ps -ef | grep -E "python|bash|sh|rec|adb|termux|rick|cerebro|watchdog" | grep -v grep

echo -e "\n--- [2] CARPETAS Y ARCHIVOS EN HOME (~) ---"
ls -la ~

echo -e "\n--- [3] TODOS LOS SCRIPTS (.py / .sh) EN TODO EL SISTEMA ---"
find ~ -maxdepth 4 \( -name "*.py" -o -name "*.sh" -o -name "*.json" \) 2>/dev/null

echo -e "\n--- [4] SHORTCUTS / WIDGETS Y BOOT ---"
ls -la ~/.shortcuts ~/.termux/boot 2>/dev/null

echo -e "\n--- [5] ESTADO DE CONEXIÓN ADB ---"
adb devices -l 2>/dev/null || echo "ADB no responde o no está instalado"

echo -e "\n--- [6] API KEYS DETECTADAS EN ENTORNO (.bashrc / env) ---"
env | grep -iE "KEY|TOKEN|API|GROQ|OPENROUTER|NVIDIA|META|BINANCE|GUMROAD" | sed -E 's/=(.{4}).*/=\1**** (ACTIVA)/'
grep -iE "export .*=" ~/.bashrc ~/.profile 2>/dev/null | sed -E 's/=(.{4}).*/=\1****/'

echo -e "\n--- [7] LOGS Y ERRORES RECIENTES ---"
find ~ -maxdepth 4 -name "*.log" -exec echo ">>> ARCHIVO: {}" \; -exec tail -n 20 {} \; 2>/dev/null

echo -e "\n--- [8] MEMORIA RAM Y ESPACIO EN DISCO ---"
free -h 2>/dev/null
df -h ~ 2>/dev/null

echo -e "\n====================================================="
echo " ✅ FIN DE REVISIÓN TOTAL"
echo "====================================================="
