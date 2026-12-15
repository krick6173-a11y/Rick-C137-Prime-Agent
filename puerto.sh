#!/data/data/com.termux/files/usr/bin/bash
cd ~/agente
source .env
IP=$(termux-wifi-connectioninfo 2>/dev/null | grep '"ip"' | cut -d'"' -f4)
[ -z "$IP" ] && IP=${ADB%%:*}
echo "IP: $IP"
adb disconnect $IP:5555
timeout 10 adb connect $IP:5555 > /dev/null 2>&1
if adb devices | grep -q "^$IP:5555[[:space:]]*device"; then
  sed -i "s/^ADB=.*/ADB=$IP:5555/" .env
  echo "✅ ADB conectado en 5555"
  exit 0
fi
echo "Buscando el puerto (tarda unos 30 segundos)..."
PUERTO=$(nmap --unprivileged -sT -Pn -p 30000-50000 --open $IP 2>/dev/null | grep '/tcp' | head -1 | cut -d/ -f1)
if [ -z "$PUERTO" ]; then
  echo "❌ No encontré el puerto. Prende Depuración inalámbrica y repite."
  exit 1
fi
echo "Puerto: $PUERTO"
timeout 15 adb connect $IP:$PUERTO
timeout 15 adb -s $IP:$PUERTO tcpip 5555
sleep 3
timeout 15 adb connect $IP:5555
sed -i "s/^ADB=.*/ADB=$IP:5555/" .env
timeout 10 adb devices
