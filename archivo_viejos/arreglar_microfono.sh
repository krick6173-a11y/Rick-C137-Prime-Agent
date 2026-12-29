#!/data/data/com.termux/files/usr/bin/bash

echo "1. Actualizando hablar_ahora.sh..."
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
sleep 0.2
termux-vibrate -d 60
termux-microphone-record -f "$M" -l 12 -e aac -r 16000 -c 1 >/dev/null 2>&1

sleep 2.0
ANT=0
SIL=0
for i in $(seq 1 20); do
    sleep 0.5
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT
    if [ "$ACT" -gt 3000 ] && [ "$DIFF" -lt 900 ]; then
        SIL=$((SIL + 1))
    else
        SIL=0
    fi
    [ "$SIL" -ge 5 ] && break
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.3
termux-vibrate -d 40
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh

echo "2. Probando grabación directa en ~/agente/trabajo/prueba.m4a (di algo)..."
rm -f ~/agente/trabajo/prueba.m4a
termux-microphone-record -f "$HOME/agente/trabajo/prueba.m4a" -l 4 -e aac -r 16000 -c 1
sleep 4
termux-microphone-record -q
ls -lh ~/agente/trabajo/prueba.m4a
