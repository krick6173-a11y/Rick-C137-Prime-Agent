import os, subprocess, time, urllib.request, urllib.parse, re, json, xml.etree.ElementTree as ET

BASE_DIR = "/data/data/com.termux/files/home/agente"
ADB_ERR = "ADB no conectado. Activa la Depuración Inalámbrica en Ajustes de desarrollador."

def _serial_real():
    """Devuelve el serial del telefono real conectado (ignora emulador fantasma)."""
    subprocess.run(["adb", "disconnect", "emulator-5554"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = subprocess.getoutput("adb devices")
    for l in out.splitlines():
        p = l.split()
        if len(p) >= 2 and p[1] == "device" and not p[0].startswith("emulator-"):
            prueba = subprocess.getoutput(f"adb -s {p[0]} shell echo ok").strip()
            if "ok" in prueba:
                return p[0]
    return ""


def _adb(cmd):
    s = _serial_real()
    if not s:
        subprocess.run(["bash", BASE_DIR + "/auto_adb.sh"], stderr=subprocess.DEVNULL)
        s = _serial_real()
    if not s:
        return "ADB_NO_CONECTADO"
    return subprocess.getoutput(f"adb -s {s} shell {cmd}")


def _limpiar_html(t):
    import html as _html
    t = re.sub(r"<.*?>", " ", t)
    return re.sub(r"\s+", " ", _html.unescape(t)).strip()

def buscar_web(consulta):
    """Busca en internet (Bing RSS; respaldos: Bing HTML y DuckDuckGo)."""
    q = urllib.parse.quote(consulta)
    ua = "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Mobile Safari/537.36"
    try:
        req = urllib.request.Request("https://www.bing.com/search?format=rss&q=" + q,
                                     headers={"User-Agent": ua, "Accept-Language": "es-ES,es;q=0.9"})
        root = ET.fromstring(urllib.request.urlopen(req, timeout=12).read())
        res = []
        for it in root.findall(".//item")[:4]:
            titulo = (it.findtext("title") or "").strip()
            desc = _limpiar_html(it.findtext("description") or "")
            if titulo or desc:
                res.append((titulo + ": " if titulo else "") + desc[:220])
        if res:
            return " | ".join(res)
    except Exception:
        pass
    try:
        req = urllib.request.Request("https://www.bing.com/search?q=" + q,
                                     headers={"User-Agent": ua, "Accept-Language": "es-ES,es;q=0.9"})
        html = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", errors="ignore")
        bloques = re.findall(r'<li class="b_algo".*?</li>', html, re.S)
        res = []
        for b in bloques[:4]:
            m = re.search(r"<h2.*?</h2>", b, re.S)
            titulo = _limpiar_html(m.group(0)) if m else ""
            texto = _limpiar_html(re.sub(r"<h2.*?</h2>", " ", b, flags=re.S))[:220]
            if titulo or texto:
                res.append((titulo + ": " if titulo else "") + texto)
        if res:
            return " | ".join(res)
    except Exception:
        pass
    try:
        req = urllib.request.Request("https://html.duckduckgo.com/html/?q=" + q, headers={"User-Agent": ua})
        html = urllib.request.urlopen(req, timeout=10).read().decode("utf-8", errors="ignore")
        resultados = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.S)
        limpios = [_limpiar_html(r) for r in resultados[:4]]
        if limpios:
            return " | ".join(limpios)
    except Exception:
        pass
    return "No encontré resultados en internet."

def leer_pagina(url):
    """Extrae el texto limpio de cualquier enlace web."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
        texto = re.sub(r'<(script|style).*?>.*?</\1>', '', html, flags=re.S)
        texto = re.sub(r'<.*?>', ' ', texto)
        return re.sub(r'\s+', ' ', texto).strip()[:2500]
    except Exception as e:
        return f"Error leyendo URL: {e}"

def abrir_app(nombre_app):
    """Busca paquetes con actividad gráfica real en el launcher y abre la app."""
    q = nombre_app.lower().strip()
    sinonimos = {
        "calculadora": "calc", "ajustes": "settings", "configuracion": "settings",
        "camara": "camera", "galeria": "gallery", "archivos": "file", "reloj": "clock",
        "navegador": "browser", "telefono": "dialer", "mensajes": "mms", "musica": "music"
    }
    clave = sinonimos.get(q, q)
    pkgs_raw = _adb(f"pm list packages | grep -i {clave}")
    if pkgs_raw in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return ADB_ERR
    pkgs = pkgs_raw.splitlines()
    candidatos = [l.replace("package:", "").strip() for l in pkgs if l.startswith("package:")]
    if not candidatos and clave != q:
        pkgs = _adb(f"pm list packages | grep -i {q}").splitlines()
        candidatos = [l.replace("package:", "").strip() for l in pkgs if l.startswith("package:")]
    if "." in q and q not in candidatos:
        candidatos.insert(0, q)

    lanzables = []
    for pkg in candidatos:
        res_act = _adb(f"cmd package resolve-activity --brief -c android.intent.category.LAUNCHER {pkg}")
        if "/" in res_act and "No activity found" not in res_act:
            lanzables.append(pkg)

    if not lanzables:
        return f"No encontré app visible para '{nombre_app}'. Candidatos revisados: {candidatos[:5]}"

    elegido = sorted(lanzables, key=lambda x: ("google" not in x and "transsion" not in x, len(x)))[0]
    out = _adb(f"monkey -p {elegido} -c android.intent.category.LAUNCHER 1")
    return f"Abierta {elegido} -> {out.strip().splitlines()[-1] if out.strip() else 'OK'}"


def ver_pantalla():
    """Lee todos los textos y botones visibles actualmente en la pantalla."""
    _adb("uiautomator dump /sdcard/vista.xml >/dev/null 2>&1")
    time.sleep(0.4)
    xml_raw = _adb("cat /sdcard/vista.xml")
    if xml_raw in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return ADB_ERR
    if "<hierarchy" not in xml_raw:
        return "ADB no conectado o pantalla bloqueada."
    try:
        root = ET.fromstring(xml_raw[xml_raw.find("<"):])
        elementos = []
        for node in root.iter("node"):
            txt = node.attrib.get("text", "").strip()
            desc = node.attrib.get("content-desc", "").strip()
            bounds = node.attrib.get("bounds", "")
            etiqueta = txt or desc
            if etiqueta and bounds:
                nums = list(map(int, re.findall(r'\d+', bounds)))
                if len(nums) == 4:
                    cx, cy = (nums[0] + nums[2]) // 2, (nums[1] + nums[3]) // 2
                    elementos.append(f"[{etiqueta} -> ({cx},{cy})]")
        return " ".join(elementos[:45]) if elementos else "Pantalla sin texto legible."
    except Exception as e:
        return f"Error leyendo UI: {e}"

def _adb_txt(r):
    return ADB_ERR if r in ("ADB_ERR", "ADB_NO_CONECTADO") else (r or "Listo.")

def tocar(x, y):
    """Toca una coordenada (x, y) en la pantalla."""
    try:
        x, y = int(float(x)), int(float(y))
    except Exception:
        return "Coordenadas invalidas."
    r = _adb_txt(_adb(f"input tap {x} {y}"))
    time.sleep(0.25)
    return r


def tocar_texto(texto):
    """Busca un texto visible en pantalla y toca su centro. Mas preciso que usar coordenadas."""
    texto = (texto or "").strip().lower()
    if not texto:
        return "Falta el texto a tocar."
    _adb("uiautomator dump /sdcard/vista.xml >/dev/null 2>&1")
    time.sleep(0.4)
    xml_raw = _adb("cat /sdcard/vista.xml")
    if xml_raw in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return ADB_ERR
    if "<hierarchy" not in xml_raw:
        return "No pude leer la pantalla."
    try:
        root = ET.fromstring(xml_raw[xml_raw.find("<"):])
    except Exception as e:
        return f"Error leyendo UI: {e}"
    candidatos = []
    for node in root.iter("node"):
        txt = (node.attrib.get("text", "") or "").strip()
        desc = (node.attrib.get("content-desc", "") or "").strip()
        bounds = node.attrib.get("bounds", "")
        etiqueta = txt or desc
        if not etiqueta or not bounds:
            continue
        if texto in etiqueta.lower():
            nums = list(map(int, re.findall(r"\d+", bounds)))
            if len(nums) == 4:
                cx, cy = (nums[0] + nums[2]) // 2, (nums[1] + nums[3]) // 2
                candidatos.append((len(etiqueta), cx, cy, etiqueta))
    if not candidatos:
        return f"No encontre '{texto}' en la pantalla."
    candidatos.sort()
    _, cx, cy, etiqueta = candidatos[0]
    r = _adb_txt(_adb(f"input tap {cx} {cy}"))
    time.sleep(0.25)
    return f"Toque '{etiqueta}' en ({cx},{cy}): {r}"

def deslizar(x1, y1, x2, y2, ms=300):
    """Desliza el dedo en pantalla (scroll o gestos)."""
    return _adb_txt(_adb(f"input swipe {int(x1)} {int(y1)} {int(x2)} {int(y2)} {int(ms)}"))

def escribir(texto):
    """Escribe texto en el campo activo."""
    limpio = texto.replace(" ", "%s").replace("'", "")
    return _adb_txt(_adb(f"input text '{limpio}'"))

def tecla(codigo):
    """Presiona teclas del sistema: HOME (3), BACK (4), ENTER (66)."""
    return _adb_txt(_adb(f"input keyevent {codigo}"))

PANELES = {
    "ajustes": "android.settings.SETTINGS",
    "wifi": "android.settings.WIFI_SETTINGS",
    "bluetooth": "android.settings.BLUETOOTH_SETTINGS",
    "bateria": "android.settings.BATTERY_SAVER_SETTINGS",
    "datos": "android.settings.DATA_USAGE_SETTINGS",
    "sonido": "android.settings.SOUND_SETTINGS",
    "pantalla": "android.settings.DISPLAY_SETTINGS",
    "apps": "android.settings.APPLICATION_SETTINGS",
    "ubicacion": "android.settings.LOCATION_SOURCE_SETTINGS",
    "seguridad": "android.settings.SECURITY_SETTINGS",
}

def _am(cmd):
    """Intenta un intent con el am local de Termux y, si falla, con ADB."""
    out = subprocess.getoutput(cmd)
    if out and ("Error" not in out and "Exception" not in out and "Permission Denial" not in out):
        return "OK"
    r = _adb(cmd)
    if r in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return "ADB_NO_CONECTADO"
    if "Error" in r and "Exception" in r and "Permission Denial" in r:
        return r
    return "OK"

def abrir_panel(nombre):
    """Abre un panel de ajustes del telefono."""
    clave = nombre.strip().lower() or "ajustes"
    accion = PANELES.get(clave, "android.settings.SETTINGS")
    r = _am(f"am start -a {accion}")
    if r == "ADB_NO_CONECTADO":
        return "No pude abrir ajustes. Activa la Depuracion Inalambrica o usa el panel de notificacion."
    return f"Abriendo {clave}."

def wifi(estado):
    """Enciende o apaga el WiFi (necesita ADB)."""
    e = estado.strip().lower() in ("on", "1", "true", "prender", "encender", "si", "sí")
    out = _adb("svc wifi enable" if e else "svc wifi disable")
    if out in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return ADB_ERR
    if "Error" in out or "Permission" in out:
        return out[:200]
    return f"WiFi {'encendido' if e else 'apagado'}."

def alarma(hora, texto=""):
    """Pone una alarma usando el reloj del telefono."""
    m = re.match(r"(\d{1,2})[:.h]?(\d{2})?", hora.strip())
    if not m:
        return "Hora invalida. Usa HH:MM."
    h, mi = int(m.group(1)), int(m.group(2) or 0)
    if not (0 <= h <= 23 and 0 <= mi <= 59):
        return "Hora invalida. Usa HH:MM."
    msg = (texto or "Alarma de Rick").replace("'", "")
    cmd = (
        "am start -a android.intent.action.SET_ALARM "
        f"--ei android.intent.extra.alarm.HOUR {h} --ei android.intent.extra.alarm.MINUTES {mi} "
        f"--es android.intent.extra.alarm.MESSAGE '{msg}' --ez android.intent.extra.alarm.SKIP_UI true"
    )
    r = _am(cmd)
    if r == "ADB_NO_CONECTADO":
        return "No pude poner la alarma. Activa ADB o usa el reloj."
    return f"Alarma puesta a las {h:02d}:{mi:02d}."

def _txt_limpio(t):
    return re.sub(r"\s+", " ", (t or "")).strip()


def _valor_dumpsys(linea):
    v = linea.split("=", 1)[1].strip()
    v = re.sub(r"^(?:String|CharSequence|SpannableString)\s*\(", "", v)
    if v.endswith(")"):
        v = v[:-1]
    return _txt_limpio(v)


def notificaciones():
    """Lee las notificaciones visibles en la barra de estado."""
    # 1) Termux:API (rapido, no necesita ADB)
    try:
        out = subprocess.check_output(["termux-notification-list"], stderr=subprocess.DEVNULL, timeout=10).decode("utf-8", errors="ignore")
        lista = json.loads(out or "[]")
        res = []
        for n in lista[:15]:
            t = _txt_limpio(n.get("title", ""))
            c = _txt_limpio(n.get("content", ""))
            if t and c:
                res.append(f"{t}: {c}")
            elif t or c:
                res.append(t or c)
        if res:
            return " | ".join(res)[:1500]
        return "No hay notificaciones ahora."
    except Exception:
        pass
    # 2) ADB (respaldo)
    raw = _adb("dumpsys notification --noredact")
    if raw in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return "No pude leer las notificaciones. Activa el acceso a notificaciones de Termux:API en Ajustes, o conecta ADB."
    res, t = [], ""
    for l in raw.splitlines():
        l = l.strip()
        if "android.title=" in l:
            t = _valor_dumpsys(l)
        elif "android.text=" in l or "android.bigText=" in l:
            c = _valor_dumpsys(l)
            if t and c:
                res.append(f"{t}: {c}")
            elif t or c:
                res.append(t or c)
            t = ""
    if res:
        return " | ".join(res[:15])[:1500]
    return "No pude leer las notificaciones. Da permiso de acceso a notificaciones a Termux:API en Ajustes."


def panel_notificaciones(abrir="on"):
    """Abre o cierra la barra de notificaciones (necesita ADB)."""
    e = abrir.strip().lower() not in ("off", "cerrar", "0", "false", "no")
    return _adb_txt(_adb("cmd statusbar expand-notifications" if e else "cmd statusbar collapse"))


def pulsar_largo(x, y):
    """Mantiene pulsado un punto de la pantalla (menu contextual)."""
    return _adb_txt(_adb(f"input swipe {int(x)} {int(y)} {int(x)} {int(y)} 900"))


def listar_apps(solo_instaladas=True):
    """Lista paquetes instalados (por defecto solo los del usuario)."""
    out = _adb("pm list packages -3" if solo_instaladas else "pm list packages")
    if out in ("ADB_ERR", "ADB_NO_CONECTADO"):
        return ADB_ERR
    paq = [l.replace("package:", "").strip() for l in out.splitlines() if l.startswith("package:")]
    return ", ".join(paq[:40]) if paq else "No hay apps para mostrar."


def ejecutar_comando(cmd):
    """Ejecuta comandos en Termux o lanza scripts de ~/agente/habilidades/."""
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=15).decode("utf-8", errors="ignore")[:2000]
    except Exception as e:
        return f"Error comando: {e}"

def crear_habilidad(nombre, codigo_python):
    """Guarda una nueva habilidad en Python para expandir capacidades."""
    ruta = os.path.join(BASE_DIR, "habilidades", f"{nombre}.py")
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(codigo_python)
    return f"Habilidad {nombre} creada y lista."

def guardar_nota(texto):
    with open(os.path.join(BASE_DIR, "notas_rick.txt"), "a", encoding="utf-8") as f:
        f.write(f"- {texto}\n")
    return "Nota guardada."

def listar_habilidades_extra():
    carp = "/data/data/com.termux/files/home/agente/habilidades"
    if not os.path.isdir(carp):
        return []
    return [f[:-3] for f in sorted(os.listdir(carp)) if f.endswith(".py") and not f.startswith("__")]

def ejecutar_habilidad_extra(nombre, args=""):
    ruta = f"/data/data/com.termux/files/home/agente/habilidades/{nombre}.py"
    if not os.path.exists(ruta):
        return f"No existe {nombre}"
    return ejecutar_comando(f"python3 '{ruta}' {args}".strip())
