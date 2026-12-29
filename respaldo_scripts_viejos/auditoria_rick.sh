#!/data/data/com.termux/files/usr/bin/bash
echo "=========================================="
echo " 🔍 AUDITORÍA RICK C-137 PRIME"
echo "=========================================="

echo -e "\n[1] PROCESOS ACTIVOS (Posibles bucles o duplicados):"
ps -ef | grep -E "python|cerebro|rick|watchdog|rec|termux" | grep -v grep

echo -e "\n[2] CONEXIÓN ADB:"
adb devices

echo -e "\n[3] ESTRUCTURA DE ARCHIVOS EN ~/agente y HOME:"
ls -la ~ ~/agente ~/agente/habilidades 2>/dev/null

echo -e "\n[4] ÚLTIMOS ERRORES EN LOGS (Últimas 25 líneas):"
find ~ -maxdepth 3 -name "*.log" -exec head -n 1 {} + -exec tail -n 25 {} + 2>/dev/null

echo -e "\n[5] BUSCANDO SIMULACIONES O BUCLES EN SCRIPTS PYTHON:"
grep -rnE "dry_run|simul|TODO|while True|except:" ~/agente/*.py ~/cerebro.py 2>/dev/null

echo -e "\n=========================================="
echo " ✅ AUDITORÍA FINALIZADA"
echo "=========================================="
