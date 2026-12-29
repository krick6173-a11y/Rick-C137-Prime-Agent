#!/data/data/com.termux/files/usr/bin/bash
DIR="$HOME/agente"
BACKUP="$DIR/respaldos_seguros"
mkdir -p "$BACKUP"

# 1. Respaldar archivos sanos
for f in cerebro.py transcribir.py hablar_ahora.sh; do
    if [ -f "$DIR/$f" ]; then
        if [[ "$f" == *.py ]]; then
            python3 -m py_compile "$DIR/$f" 2>/dev/null && cp "$DIR/$f" "$BACKUP/$f.bak"
        else
            bash -n "$DIR/$f" 2>/dev/null && cp "$DIR/$f" "$BACKUP/$f.bak"
        fi
    fi
done

while true; do
    # 2. Control térmico (Protección de hardware)
    TEMP=$(termux-battery-status | grep '"temperature"' | awk -F': ' '{print $2}' | tr -d ',' | cut -d'.' -f1)
    if [ -n "$TEMP" ] && [ "$TEMP" -ge 38 ]; then
        pkill -f "cerebro.py"
        termux-notification --id 137 --title "Rick (Enfriando: ${TEMP}°C)" --content "Pausado por seguridad térmica." --ongoing
        sleep 30
        continue
    fi

    # 3. Verificar integridad antes de ejecutar
    if ! python3 -m py_compile "$DIR/cerebro.py" 2>/dev/null; then
        echo "[$(date)] Error detectado en cerebro.py. Restaurando respaldo..." >> "$DIR/reparaciones.log"
        [ -f "$BACKUP/cerebro.py.bak" ] && cp "$BACKUP/cerebro.py.bak" "$DIR/cerebro.py"
    fi

    # 4. Mantener cerebro activo sin duplicados
    if ! pgrep -f "cerebro.py" > /dev/null; then
        nohup python3 "$DIR/cerebro.py" >> "$DIR/rick.log" 2>&1 &
    fi

    # 5. Limpiar logs si superan 2 MB para no llenar almacenamiento
    find "$DIR" -name "*.log" -size +2M -exec truncate -s 0 {} \;

    sleep 8
done
