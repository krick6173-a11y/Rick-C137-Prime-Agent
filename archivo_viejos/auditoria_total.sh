#!/data/data/com.termux/files/usr/bin/bash

echo "========================================="
echo "1. FRENO DE EMERGENCIA (ENFRIANDO CELULAR)"
echo "========================================="
pkill -9 -f python
pkill -9 -f rec
pkill -9 -f ollama
pkill -9 -f watchdog
pkill -9 -f hablar_ahora
termux-notification-remove rick_prime 2>/dev/null
echo "[OK] Procesos detenidos."

echo ""
echo "========================================="
echo "2. TEMPERATURA Y PROCESOS RESIDUALES"
echo "========================================="
for z in /sys/class/thermal/thermal_zone*/temp; do
    t=$(cat "$z" 2>/dev/null)
    if [ -n "$t" ] && [ "$t" -gt 1000 ]; then
        echo "$(basename $(dirname $z)): $((t/1000))°C"
    fi
done | head -n 6
ps aux | grep -v grep | grep -E "python|rec|ollama|bash|sh"

echo ""
echo "========================================="
echo "3. ARCHIVOS EN ~/agente Y CRONTAB"
echo "========================================="
ls -lh ~/agente/
crontab -l 2>/dev/null || echo "Sin crontab"

echo ""
echo "========================================="
echo "4. CONTENIDO DE hablar_ahora.sh"
echo "========================================="
cat ~/agente/hablar_ahora.sh 2>/dev/null || echo "No existe hablar_ahora.sh"

echo ""
echo "========================================="
echo "5. CONTENIDO DE transcribir.py"
echo "========================================="
cat ~/agente/transcribir.py 2>/dev/null || echo "No existe transcribir.py"

echo ""
echo "========================================="
echo "6. ÚLTIMAS 25 LÍNEAS DE rick.log"
echo "========================================="
tail -n 25 ~/agente/rick.log 2>/dev/null || echo "Sin log"

echo ""
echo "========================================="
echo "7. ESTRUCTURA DE cerebro.py (Bucle y CPU)"
echo "========================================="
head -n 60 ~/agente/cerebro.py 2>/dev/null
echo "--- FIN DE cerebro.py ---"
tail -n 60 ~/agente/cerebro.py 2>/dev/null
