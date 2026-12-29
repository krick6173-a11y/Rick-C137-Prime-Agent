import os, subprocess, urllib.request, urllib.parse, re, json, xml.etree.ElementTree as ET

BASE_DIR = "/data/data/com.termux/files/home/agente"

def _adb(cmd):
    if "	device" not in subprocess.getoutput("adb devices"):
        subprocess.run(["bash", BASE_DIR + "/auto_adb.sh"], stderr=subprocess.DEVNULL)
    return subprocess.getoutput(f"adb shell {cmd}")


def buscar_web(consulta):
    """Busca información en internet en tiempo real."""
    try:
        q = urllib.parse.quote(consulta)
        url = "".join(["ht", "tps://html.duckduckgo.", "com/html/?q="]) + q
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", errors="ignore")
        resultados = re.findall(r'class="result__snippet"[^>]*>(.*?)</a>', html, re.S)
        limpios = [re.sub(r'<.*?>', '', r).strip() for r in resultados[:4]]
        return " | ".join(limpios) if limpios else "Sin resultados web."
    except Exception as e:
        return f"Error búsqueda: {e}"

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
    pkgs = _adb(f"pm list packages | grep -i {clave}").splitlines()
    candidatos = [l.replace("package:", "").strip() for l in pkgs if l.startswith("package:")]
    if not candidatos and clave != q:
        pkgs = _adb(f"pm list packages | grep -i {q}").splitlines()
        candidatos = [l.replace("package:", "").strip() for l in pkgs if l.startswith("package:")]
    if "." in q and q not in candidatos:
        candidatos.insert(0, q)

    # Filtrar solo paquetes que realmente tengan icono/pantalla en el Launcher
    lanzables = []
    for pkg in candidatos:
        res_act = _adb(f"cmd package resolve-activity --brief -c android.intent.category.LAUNCHER {pkg}")
        if "/" in res_act and "No activity found" not in res_act:
            lanzables.append(pkg)

    if not lanzables:
        return f"No encontré app visible para '{nombre_app}'. Candidatos revisados: {candidatos[:5]}"

    # Preferir la app de usuario o del fabricante (ej. transsion/google)
    elegido = sorted(lanzables, key=lambda x: ("google" not in x and "transsion" not in x, len(x)))[0]
    out = _adb(f"monkey -p {elegido} -c android.intent.category.LAUNCHER 1")
    return f"Abierta {elegido} -> {out.strip().splitlines()[-1] if out.strip() else 'OK'}"


def ver_pantalla():
    """Lee todos los textos y botones visibles actualmente en la pantalla."""
    _adb("uiautomator dump /sdcard/vista.xml")
    xml_raw = _adb("cat /sdcard/vista.xml")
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

def tocar(x, y):
    """Toca una coordenada (x, y) en la pantalla."""
    return _adb(f"input tap {int(x)} {int(y)}")

def deslizar(x1, y1, x2, y2, ms=300):
    """Desliza el dedo en pantalla (scroll o gestos)."""
    return _adb(f"input swipe {int(x1)} {int(y1)} {int(x2)} {int(y2)} {int(ms)}")

def escribir(texto):
    """Escribe texto en el campo activo."""
    limpio = texto.replace(" ", "%s").replace("'", "")
    return _adb(f"input text '{limpio}'")

def tecla(codigo):
    """Presiona teclas del sistema: HOME (3), BACK (4), ENTER (66)."""
    return _adb(f"input keyevent {codigo}")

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
