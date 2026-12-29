import os, subprocess

BASE_DIR = "/data/data/com.termux/files/home/agente"

def _termux(cmd):
    try:
        return subprocess.check_output(cmd, stderr=subprocess.STDOUT, timeout=12).decode("utf-8", errors="ignore").strip()
    except Exception as e:
        return f"Error: {e}"

def abrir_url(url):
    if "://" not in url:
        url = "https://" + url
    r = _termux(["termux-open-url", url])
    return r if r else f"Abriendo {url}"

def volumen(stream, nivel):
    stream = stream.strip().lower()
    if stream not in ("media", "ring", "alarm", "call", "system", "notification"):
        stream = "media"
    n = max(0, min(15, int(float(nivel))))
    r = _termux(["termux-volume", stream, str(n)])
    return r if r else f"Volumen de {stream} en {n} de 15."

def brillo(nivel):
    n = max(1, min(255, int(float(nivel))))
    r = _termux(["termux-brightness", str(n)])
    return r if r else f"Brillo en {n}."

def linterna(estado):
    e = "on" if estado.strip().lower() in ("on", "1", "true", "prender", "encender", "si", "sí") else "off"
    r = _termux(["termux-torch", e])
    return r if r else f"Linterna {e}."

def foto():
    ruta = os.path.join(BASE_DIR, "trabajo", "foto.jpg")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    r = _termux(["termux-camera-photo", "-c", "0", ruta])
    return r if r else f"Foto guardada en {ruta}"

def ubicacion():
    return _termux(["termux-location", "-p", "network", "-r", "once"])[:900] or "Sin ubicación."

def portapapeles(texto=""):
    if texto.strip():
        r = _termux(["termux-clipboard-set", texto])
        return r if r else "Texto copiado al portapapeles."
    return _termux(["termux-clipboard-get"])[:900] or "Portapapeles vacío."

def vibrar(ms=300):
    r = _termux(["termux-vibrate", "-d", str(int(float(ms)))])
    return r if r else "Vibrando."
