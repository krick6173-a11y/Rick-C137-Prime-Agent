#!/data/data/com.termux/files/usr/bin/bash

echo "=== 1. LIMPIANDO PROCESOS VIEJOS ==="
pkill -f cerebro.py
pkill -f rec
pkill -f termux-microphone-record
termux-notification-remove rick_prime 2>/dev/null

echo "=== 2. VERIFICANDO PERMISOS DE AUDIO ==="
# Prueba rápida de 1 segundo para despertar el hardware de audio en Android
rec -q /tmp/test_mic.wav trim 0 1 2>/dev/null
if [ -s /tmp/test_mic.wav ]; then
    echo "[OK] Micrófono accesible por SoX (rec)."
    rm -f /tmp/test_mic.wav
else
    echo "[ERROR] Android bloqueó el micrófono. Abre Termux en pantalla o revisa Permisos -> Micrófono -> Permitir siempre."
fi

echo "=== 3. REPARANDO AUTOARRANQUE (TERMUX:BOOT) ==="
mkdir -p ~/.termux/boot
cat << 'BOOTEOF' > ~/.termux/boot/iniciar_rick.sh
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
sleep 8
bash ~/agente/rick-start.sh
BOOTEOF
chmod +x ~/.termux/boot/iniciar_rick.sh

echo "=== 4. INICIANDO CEREBRO Y NOTIFICACIÓN ==="
termux-wake-lock
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 2

termux-notification \
  --id rick_prime \
  --title "Rick C-137 Prime" \
  --content "Listo. Toca HABLAR para dar una orden." \
  --ongoing \
  --priority max \
  --button1 "HABLAR" \
  --button1-action "bash ~/agente/hablar_ahora.sh" \
  --button2 "ENFRIANDO" \
  --button2-action "pkill -f cerebro.py; termux-notification-remove rick_prime"

echo "=== 5. ESTADO ACTUAL ==="
ps aux | grep -E "cerebro|rec" | grep -v grep
tail -n 10 ~/agente/rick.log
