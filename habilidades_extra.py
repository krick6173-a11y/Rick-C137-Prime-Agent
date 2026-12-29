import os, re, json, time, subprocess, urllib.request, urllib.parse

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
    try:
        n = max(50, min(5000, int(float(ms))))
    except Exception:
        n = 300
    r = _termux(["termux-vibrate", "-d", str(n)])
    return r if r else "Vibrando."

def vibracion(ms=300):
    return vibrar(ms)

def notificacion(titulo, texto):
    nid = f"rick_msg_{int(time.time())}"
    r = _termux(["termux-notification", "--id", nid, "--title", titulo or "Rick", "--content", texto or "Listo."])
    return r if r else "Notificacion enviada."

def reproducir(consulta):
    c = consulta.strip() or "musica"
    if c.startswith("http://") or c.startswith("https://"):
        return abrir_url(c)
    return abrir_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(c))

def clima(ciudad=""):
    try:
        if ciudad.strip():
            g = "https://geocoding-api.open-meteo.com/v1/search?name=" + urllib.parse.quote(ciudad.strip()) + "&count=1&language=es&format=json"
            res = json.loads(urllib.request.urlopen(g, timeout=10).read().decode()).get("results") or []
            if not res:
                return f"No encontre la ciudad {ciudad}."
            lat, lon, nom = res[0]["latitude"], res[0]["longitude"], res[0].get("name", ciudad)
        else:
            loc = json.loads(_termux(["termux-location", "-p", "network", "-r", "once"]))
            lat, lon, nom = loc.get("latitude"), loc.get("longitude"), "tu zona"
            if lat is None:
                return "No pude obtener tu ubicacion."
        w = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&timezone=auto"
        cw = json.loads(urllib.request.urlopen(w, timeout=10).read().decode()).get("current_weather", {})
        return f"Clima en {nom}: {cw.get('temperature')} grados, viento {cw.get('windspeed')} km/h."
    except Exception as e:
        return f"No pude ver el clima: {e}"

def _numero(destino):
    d = destino.strip()
    if re.fullmatch(r"[+\d\s\-()]+", d):
        return re.sub(r"[^\d+]", "", d)
    try:
        lista = json.loads(_termux(["termux-contact-list"]))
        q = d.lower()
        for c in lista:
            if q and q in c.get("name", "").lower():
                return re.sub(r"[^\d+]", "", c.get("number", ""))
    except Exception:
        pass
    return ""

def enviar_sms(destino, texto):
    n = _numero(destino)
    if not n:
        return f"No encontre numero para {destino}."
    r = _termux(["termux-sms-send", "-n", n, texto])
    return r if r else f"SMS enviado a {n}."

def llamar(destino):
    n = _numero(destino)
    if not n:
        return f"No encontre numero para {destino}."
    r = _termux(["termux-telephony-call", n])
    return r if r else f"Llamando a {n}."

def buscar_contacto(nombre):
    try:
        lista = json.loads(_termux(["termux-contact-list"])) or []
    except Exception as e:
        return f"No pude leer contactos: {e}"
    q = nombre.strip().lower()
    res = [f"{c.get('name')}: {c.get('number')}" for c in lista if q in c.get("name", "").lower()]
    return " | ".join(res[:5]) if res else f"No encontre a {nombre}."
