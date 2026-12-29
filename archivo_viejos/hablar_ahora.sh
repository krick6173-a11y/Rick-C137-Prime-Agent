#!/data/data/com.termux/files/usr/bin/bash
exec 9>"$HOME/agente/trabajo/voz.lock"
flock -n 9 || exit 0
pkill -9 -f termux-tts-speak 2>/dev/null

python3 "$HOME/agente/escuchar_3s.py"
python3 "$HOME/agente/transcribir.py"
