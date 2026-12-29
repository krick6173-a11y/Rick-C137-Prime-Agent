#!/data/data/com.termux/files/usr/bin/bash

cat << 'HABEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
exec 9>"$HOME/agente/trabajo/voz.lock"
flock -n 9 || exit 0
pkill -9 -f termux-tts-speak 2>/dev/null

D="$HOME/agente"
T="$D/trabajo"
mkdir -p "$T"
M="$T/voz.m4a"
rm -f "$M" "$T/orden_lista.txt"

termux-microphone-record -q >/dev/null 2>&1
sleep 0.15
termux-vibrate -d 60

# Graba hasta 60 segundos para que hables todo lo que necesites sin límite
termux-microphone-record -f "$M" -l 60 -e aac -r 16000 -c 1 >/dev/null 2>&1

# Espera 2 segundos iniciales para que empieces a hablar
sleep 2.0

ANT=$(stat -c%s "$M" 2>/dev/null || echo 0)
HABLO=0
SIL=0

# Revisa cada 0.5s:
# 1. Detecta cuando empiezas a hablar (crecimiento > 1350 bytes en 0.5s)
# 2. Una vez hablaste, cada 0.5s sin voz suma +1; al llegar a 6 (3.0 segundos exactos), apaga el micrófono.
for i in $(seq 1 115); do
    sleep 0.5
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT

    if [ "$DIFF" -gt 1350 ]; then
        HABLO=1
        SIL=0
    elif [ "$HABLO" -eq 1 ]; then
        SIL=$((SIL + 1))
    fi

    # 6 ciclos x 0.5s = 3.0 segundos exactos de silencio después de callarte
    if [ "$HABLO" -eq 1 ] && [ "$SIL" -ge 6 ]; then
        break
    fi
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.15
termux-vibrate -d 35
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh
echo "✅ Calibrado: escucha todo lo que hablas y corta a los 3 segundos exactos de callarte."
