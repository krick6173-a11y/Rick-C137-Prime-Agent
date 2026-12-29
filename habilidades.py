import os, subprocess, urllib.request, urllib.parse, re, json, xml.etree.ElementTree as ET

BASE_DIR = "/data/data/com.termux/files/home/agente"
ADB_ERR = "ADB no conectado. Activa la Depuración Inalámbrica en Ajustes de desarrollador."

def _adb(cmd):
    if "\tdevice" not in subprocess.getoutput("adb devices"):
        subprocess.run(["bash", BASE_DIR + "/auto_adb.sh"], stderr=subprocess.DEVNULL)
    if "\tdevice" not in subprocess.getoutput("adb devices"):
        return "ADB_NO_CONECTADO"
    return subprocess.getoutput(f"adb shell {cmd}")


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
    _adb("uiautomator dump /sdcard/vista.xml")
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
    return _adb_txt(_adb(f"input tap {int(x)} {int(y)}"))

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
