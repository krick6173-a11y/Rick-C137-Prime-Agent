#!/data/data/com.termux/files/usr/bin/bash
CARPETA="$HOME/agente"

# Si Rick esta apagado, lo enciende en segundo plano
if ! pgrep -f "python3.*cerebro.py" > /dev/null; then
    bash "$CARPETA/rick-start.sh" > /dev/null 2>&1
    sleep 2
fi

# Envia señal de escucha inmediata y refresca la notificacion unica
touch "$CARPETA/trabajo/activar_oido.flag"
termux-toast -s "🎙️ Rick escuchando..." 2>/dev/null
bash "$CARPETA/notificacion_unica.sh"
