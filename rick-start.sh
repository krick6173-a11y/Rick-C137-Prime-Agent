#!/data/data/com.termux/files/usr/bin/bash
pkill -f "watchdog.sh" 2>/dev/null
pkill -f "cerebro.py" 2>/dev/null
sleep 1
nohup bash "$HOME/agente/watchdog.sh" > /dev/null 2>&1 &
echo "✅ RICK C-137 + PRIME INICIADO EN SEGUNDO PLANO CON VIGILANCIA 24/7"
