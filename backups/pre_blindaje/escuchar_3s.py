import os, subprocess

D = "/data/data/com.termux/files/home/agente"
orden = D + "/orden_voz.txt"

def panel(msg):
    subprocess.run(["bash", D + "/actualizar_panel.sh", msg], stderr=subprocess.DEVNULL)

panel("🎙️ Escuchando...")
subprocess.Popen(["termux-vibrate", "-d", "35"], stderr=subprocess.DEVNULL)

try:
    res = subprocess.run(
        ["termux-speech-to-text"],
        capture_output=True,
        text=True,
        timeout=25
    )
    txt = (res.stdout or "").strip()
    if txt and len(txt) > 1:
        open(orden, "w", encoding="utf-8").write(txt)
    else:
        panel("❄️ Listo y en reposo")
except Exception:
    panel("❄️ Listo y en reposo")
