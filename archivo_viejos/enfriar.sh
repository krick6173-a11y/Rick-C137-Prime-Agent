#!/data/data/com.termux/files/usr/bin/bash
pkill -9 -f "autonomia_rick.py" 2>/dev/null
pkill -9 -f "mpv" 2>/dev/null
rm -f ~/agente/trabajo/voz.lock ~/agente/trabajo/activar_oido.flag 2>/dev/null
TEMP=$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{printf "%.1f", $1/1000}')
MSG="Listo (${TEMP:-OK}°C) | Toca HABLAR"
termux-notification --id "rick_prime_unico" --title "Rick C-137 Prime" --content "$MSG" --ongoing --priority high --button1 "🎙️ HABLAR" --button1-action "/data/data/com.termux/files/usr/bin/bash /data/data/com.termux/files/home/agente/hablar_ahora.sh" --button2 "❄️ ENFRIAR" --button2-action "/data/data/com.termux/files/usr/bin/bash /data/data/com.termux/files/home/agente/enfriar.sh"
python3 -c 'import sys,os; sys.path.insert(0,os.path.expanduser("~/agente")); from agentes_prime import hablar; hablar("Sistema enfriado y listo.")'
