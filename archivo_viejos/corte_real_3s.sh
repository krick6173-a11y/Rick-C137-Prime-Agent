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

# Graba hasta 60s en AAC 16kHz
termux-microphone-record -f "$M" -l 60 -e aac -r 16000 -c 1 >/dev/null 2>&1

# Espera 2 segundos a que empieces a hablar
sleep 2.0

ANT=$(stat -c%s "$M" 2>/dev/null || echo 0)
HABLO=0
SIL=0

# Mide cada 1.0 segundo exacto (1, 2, 3 -> APAGA)
for i in $(seq 1 55); do
    sleep 1.0
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT

    # En 1 segundo hablando, AAC genera >2600 bytes; en silencio genera <2100 bytes
    if [ "$DIFF" -gt 2600 ]; then
        HABLO=1
        SIL=0
    elif [ "$HABLO" -eq 1 ]; then
        SIL=$((SIL + 1))
    fi

    # Cuando paras de hablar: cuenta 1s, 2s, 3s y apaga la escucha de inmediato
    if [ "$HABLO" -eq 1 ] && [ "$SIL" -ge 3 ]; then
        break
    fi
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.15
termux-vibrate -d 35
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh
echo "✅ Listo: ahora mide segundo a segundo (1, 2, 3) al callarte y apaga el micrófono."
