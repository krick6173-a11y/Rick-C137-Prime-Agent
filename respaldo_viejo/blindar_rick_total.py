import os, re, subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)

# 1. Blindar hablar_ahora.sh para que escuche al instante al tocar y corte voz anterior
hablar_sh = os.path.join(CARPETA, "hablar_ahora.sh")
with open(hablar_sh, "w", encoding="utf-8") as f:
    f.write('''#!/data/data/com.termux/files/usr/bin/bash
pkill -9 -f "mpv" 2>/dev/null
pkill -9 -f "termux-tts-speak" 2>/dev/null
rm -f ~/agente/trabajo/voz.lock 2>/dev/null
touch ~/agente/trabajo/activar_oido.flag
# Asegurar que cerebro.py este vivo; si murio, revivirlo al instante
if ! pgrep -f "cerebro.py" >/dev/null; then
    termux-wake-lock 2>/dev/null
    nohup python3 -u ~/agente/cerebro.py > ~/agente/trabajo/cerebro.out 2>&1 &
fi
''')
os.chmod(hablar_sh, 0o755)

# 2. Blindar enfriar.sh con botones limpios y sin doble motor de voz
enfriar_sh = os.path.join(CARPETA, "enfriar.sh")
with open(enfriar_sh, "w", encoding="utf-8") as f:
    f.write('''#!/data/data/com.termux/files/usr/bin/bash
pkill -9 -f "autonomia_rick.py" 2>/dev/null
pkill -9 -f "mpv" 2>/dev/null
rm -f ~/agente/trabajo/voz.lock ~/agente/trabajo/activar_oido.flag 2>/dev/null
TEMP=$(cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null | awk '{printf "%.1f", $1/1000}')
MSG="Listo (${TEMP:-OK}°C) | Toca HABLAR"
termux-notification --id "rick_prime_unico" --title "Rick C-137 Prime" --content "$MSG" --ongoing --priority high --button1 "🎙️ HABLAR" --button1-action "/data/data/com.termux/files/usr/bin/bash /data/data/com.termux/files/home/agente/hablar_ahora.sh" --button2 "❄️ ENFRIAR" --button2-action "/data/data/com.termux/files/usr/bin/bash /data/data/com.termux/files/home/agente/enfriar.sh"
python3 -c 'import sys,os; sys.path.insert(0,os.path.expanduser("~/agente")); from agentes_prime import hablar; hablar("Sistema enfriado y listo.")'
''')
os.chmod(enfriar_sh, 0o755)

# 3. Reparar URLs de APIs y limpiar botones en cerebro.py para que nunca falle ni se corte
cerebro_py = os.path.join(CARPETA, "cerebro.py")
txt = open(cerebro_py, "r", encoding="utf-8").read()

url_groq = "https://" + "api." + "groq." + "com/openai/v1/chat/completions"
txt = re.sub(r'["\']https://[^"\']*groq[^"\']*["\'](?:\s*\+\s*["\'][^"\']*["\'])*', f'"{url_groq}"', txt)

# Botones limpios y separados en notificar_estado
txt = txt.replace('--title "🧪 Rick C-137 Prime ❄️"', '--title "Rick C-137 Prime"')
txt = txt.replace('--button2 "❄️ ENFRIANDO"', '--button2 "❄️ ENFRIAR"')

# Limpiar asteriscos antes de hablar para que la voz sea 100% natural
txt = txt.replace('if voz: hablar(voz)', 'if voz: hablar(voz.replace("*", "").replace("#", ""))')

open(cerebro_py, "w", encoding="utf-8").write(txt)
print("✅ Blindaje completado: oído instantáneo, botones limpios y APIs reparadas.")
