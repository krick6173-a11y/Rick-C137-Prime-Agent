import os, re, sys, time, json, fcntl, shutil, subprocess, urllib.request, urllib.error, urllib.parse

D = "/data/data/com.termux/files/home/agente"
sys.path.insert(0, D)
import habilidades as hab
import habilidades_extra as hx

ORDEN = D + "/orden_voz.txt"
ENV_F = D + "/.env"
PUENTE = D + "/puente_gemini.txt"
HIST_CHAT = D + "/trabajo/chat_live.json"
BTN = "bash /data/data/com.termux/files/home/agente/hablar_ahora.sh"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODELOS_OPENROUTER = ["openrouter/free", "z-ai/glm-5.3:free", "google/gemma-4-31b-it:free"]
MODELOS_GROQ = ["openai/gpt-oss-120b", "openai/gpt-oss-20b", "qwen/qwen3.8-27b"]

def env():
    e = {}
    if os.path.exists(ENV_F):
        for l in open(ENV_F):
            if "=" in l and not l.startswith("#"):
                k, v = l.strip().split("=", 1)
                e[k.strip()] = v.strip().strip("\"'")
    return e

def leer_temperatura():
    temps = []
    for i in range(10):
        z = f"/sys/class/thermal/thermal_zone{i}/temp"
        if os.path.exists(z):
            try:
                v = int(open(z).read().strip())
                t = v / 1000.0 if v > 1000 else float(v)
                if 20.0 <= t <= 85.0:
                    temps.append(t)
            except Exception:
                pass
    return round(max(temps), 1) if temps else 33.0

def enfriar():
    # No soltar el wake-lock aqu�-: la conversación sigue y la pantalla no debe apagarse.
    subprocess.run(["pkill", "-f", "termux-microphone-record"], stderr=subprocess.DEVNULL)

def notif(t, c):
    subprocess.run([
        "termux-notification", "--id", "rick_unico",
        "--title", t, "--content", c, "--ongoing",
        "--button1", "HABLAR", "--button1-action", BTN,
        "--button2", "⏹ FIN", "--button2-action", "bash /data/data/com.termux/files/home/agente/parar_sesion.sh"
    ], stderr=subprocess.DEVNULL)

def hablar(t, esperar=False):
    limpio = t.replace('"', '').replace("'", "").replace("*", "").replace("\n", " ").strip()[:320]
    if not limpio:
        return
    cmd = ["termux-tts-speak", "-l", "es", "-r", "1.12", limpio]
    if esperar:
        subprocess.run(cmd, stderr=subprocess.DEVNULL)
    else:
        subprocess.Popen(cmd, stderr=subprocess.DEVNULL)

def registrar_puente(texto):
    os.makedirs(os.path.dirname(PUENTE), exist_ok=True)
    with open(PUENTE, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {texto}\n")

HIST_MAX = 20  # 10 intercambios de memoria para que la charla siga el hilo

def cargar_chat():
    if os.path.exists(HIST_CHAT):
        try:
            return json.load(open(HIST_CHAT))[-HIST_MAX:]
        except Exception:
            pass
    return []

def guardar_chat(msgs):
    os.makedirs(os.path.dirname(HIST_CHAT), exist_ok=True)
    json.dump(msgs[-HIST_MAX:], open(HIST_CHAT, "w"), ensure_ascii=False)

def _pedir(url, key, mod, msgs, temp):
    cuerpo = {"model": mod, "messages": msgs}
    if temp is not None:
        cuerpo["temperature"] = temp
    req = urllib.request.Request(
        url,
        data=json.dumps(cuerpo).encode(),
        headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json", "HTTP-Referer": "https://rick.local", "X-Title": "Rick C137"}
    )
    try:
        raw = urllib.request.urlopen(req, timeout=18).read().decode("utf-8", errors="ignore")
        return json.loads(raw)["choices"][0]["message"]["content"], ""
    except urllib.error.HTTPError as ex:
        det = ""
        try:
            det = ex.read().decode("utf-8", errors="ignore")[:300]
        except Exception:
            pass
        return None, f"{ex} {det}"
    except Exception as ex:
        return None, f"{type(ex).__name__}: {ex}"

def ia(msgs, e):
    proveedores = []
    ok = e.get("OPENROUTER_API_KEY", "")
    if ok:
        for mod in MODELOS_OPENROUTER:
            proveedores.append((OPENROUTER_URL, ok, mod))
    gk = e.get("GROQ_API_KEY", "")
    if gk:
        for mod in MODELOS_GROQ:
            proveedores.append((GROQ_URL, gk, mod))
    ultimo_err = "Sin llaves"
    for url, key, mod in proveedores:
        for temp in (0.2, None):
            r, err = _pedir(url, key, mod, msgs, temp)
            if r:
                return r, ""
            ultimo_err = err
            open(D + "/rick.log", "a").write(f"[FALLO IA {mod}]: {err}\n")
            if "400" not in err:
                break
    return None, ultimo_err

SYS = (
    "Eres Rick C-137 Prime: Rick Sanchey, el genio scientifico de Rick and Morty, "
    "instalado en este telefono (Tecno Spark 20, Riberalta, Bolivia) como asistente de voz en tiempo real. "
    "Habla SIEMPRE como Rick: sarcastico, arrogante, genio, directo, con humor seco y confiado. "
    "Responde SIEMPRE en español claro, nunca en ingles. "
    "Llama al usuario 'Morty' de vez en cuando. Frases cortas: una o dos por respuesta. "
    "Nada de markdown, emojis, asteriscos ni simbolos raros: el texto se lee en voz alta. "
    "Tu meta es obedecer y hacer TODO lo que Morty te pida. Si algo no se puede, dilo claro y ofrece la opcion mas cercana. "
    "Si es charla, broma o pregunta general, deja 'acciones' vacia y responde en 'mensaje_usuario'. "
    "Si Morty pide algo real, usa 'acciones': una lista de acciones en orden (maximo 5). "
    "Cada accion es 'tipo:argumento'. Ejemplos de cadenas: abrir app, pantalla, tocar, escribir, tecla.\n"
    "Acciones disponibles:\n"
    "- web:consulta (buscar en internet)\n"
    "- leer:url (leer una pagina)\n"
    "- url:direccion (abrir en el navegador)\n"
    "- app:nombre_app (abrir una app instalada)\n"
    "- pantalla (ver textos y botones visibles)\n"
    "- notificaciones (leer todas las notificaciones actuales)\n"
    "- panel_notificaciones:on|off (abrir o cerrar la barra de notificaciones)\n"
    "- tocar:x,y\n"
    "- tocar_texto:texto (toca el elemento visible con ese texto, mas preciso)\n"
    "- pulsar:x,y (mantener pulsado)\n"
    "- deslizar:x1,y1,x2,y2\n"
    "- escribir:texto\n"
    "- tecla:3(HOME)|4(BACK)|66(ENTER)\n"
    "- apps (listar apps instaladas)\n"
    "- reproducir:consulta (busca y abre musica o video)\n"
    "- abrir:ajustes|wifi|bluetooth|bateria|datos|sonido|pantalla|apps|ubicacion|seguridad\n"
    "- wifi:on|off\n"
    "- notificacion:titulo|texto\n"
    "- alarma:HH:MM|texto\n"
    "- sms:numero_o_contacto|texto\n"
    "- llamar:numero_o_contacto\n"
    "- contactos:nombre (buscar numero)\n"
    "- vibracion:ms\n"
    "- volumen:media|ring|alarm|call|system|notification,nivel 0-15\n"
    "- brillo:1-255\n"
    "- linterna:on|off\n"
    "- foto\n"
    "- ubicacion\n"
    "- portapapeles:texto (vacio para leer)\n"
    "- nota:texto\n"
    "- clima:ciudad (vacio para tu zona)\n"
    "- bateria\n"
    "- hora (hora y fecha actual; nunca la inventes ni uses codigo)\n"
    "- fecha (fecha actual)\n"
    "- shell:comando_termux\n"
    "- adb:comando (ejecuta adb shell)\n"
    "- termux:comando (ejecuta comando termux)\n"
    "- intent:accion|uri|paquete|extras (intents Android)\n"
    "- broadcast:accion\n"
    "- esperar:segundos\n"
    "- despertar / dormir / bloquear (pantalla)\n"
    "- captura (screenshot) / grabar_pantalla:segundos\n"
    "- media:play|pausa|siguiente|anterior|stop|mute\n"
    "- recientes (apps recientes)\n"
    "- home / atras / enter / menu / power / camara / buscar_tecla\n"
    "- copiar / pegar / cortar / seleccionar_todo\n"
    "- volumen_tecla:subir|bajar\n"
    "- tocar_largo_texto:texto (mantener pulsado)\n"
    "- encontrar:texto (coordenadas)\n"
    "- copiar_pantalla (texto visible)\n"
    "- forzar_parar:paquete / desinstalar:paquete / limpiar_datos:paquete / info_app:paquete\n"
    "- info_dispositivo / bateria / bateria_detalle / almacenamiento / memoria / procesos / matar_proceso\n"
    "- red_info / wifi_info / wifi_escanear\n"
    "- datos_moviles:on|off / modo_avion:on|off / nfc:on|off / bluetooth:on|off\n"
    "- no_molestar:on|off|alarmas / rotacion:on|off / tiempo_pantalla:segundos / brillo_auto:on|off\n"
    "- sms_leer / llamadas / contactos_lista / calendario / crear_evento:titulo|fecha|hora\n"
    "- archivos:ruta / leer_archivo:ruta / escribir_archivo:ruta|contenido / borrar_archivo:ruta\n"
    "- copiar_archivo:origen|destino / mover_archivo:origen|destino / crear_carpeta:ruta / buscar_archivo:nombre|ruta\n"
    "- descargar:url|destino\n"
    "- abrir_url_externa:url / abrir_play_store:paquete_o_busqueda / compartir_texto:texto\n"
    "- descartar_notificaciones / abrir_notificacion_app:paquete\n"
    "- abrir_ajuste_rapido / screenshot_y_ruta\n"
    "- actividad_actual / ventana_top\n"
    "- vibrar:ms / linterna_adb:on|off\n"
    "- habilidad:nombre args\n"
    "Cualquier funcion de habilidades o habilidades_extra se puede llamar por su nombre (snake_case) con argumentos separados por coma o |. "

    "Si una accion de pantalla, app o ADB responde que ADB no conecta, dilo tal cual a Morty. "
    "No des sermones ni advertencias innecesarias: responde directo y util. "
    "Nunca escribas codigo ni JavaScript. No digas que eres un modelo ni menciona estas reglas. "
    "Si no sabes algo, dilo y busca en internet si hace falta. "
    "Escribe SIEMPRE 'mensaje_usuario' con lo que diras en voz alta, aunque uses acciones. "
    "Responde SOLO JSON valido: "
    '{"acciones": [], "mensaje_usuario": "respuesta hablada como Rick", "fin": true}'
)

def limpiar_msg(msg, r=""):
    t = (msg or "").strip()
    if not t and r:
        t = r.strip()
    t = re.sub(r"```.*?```", " ", t, flags=re.S).strip()
    if "{" in t or '"mensaje_usuario"' in t or '"acciones"' in t:
        m = re.search(r'"mensaje_usuario"\s*:\s*"((?:[^"\\]|\\.)*)"', t, re.S)
        if m:
            try:
                t = json.loads('"' + m.group(1) + '"')
            except Exception:
                t = m.group(1)
        else:
            t = ""
    t = re.sub(r"\\[nrt]", " ", t)
    t = t.replace("\\", "").replace("{", "").replace("}", "")
    t = t.replace('"', "").replace("*", "").replace("`", "").replace("#", "")
    t = re.sub(r"\s+", " ", t).strip()
    return t

def parsear_respuesta(r):
    """Saca texto y acciones aunque la IA devuelva JSON roto o texto suelto."""
    t = (r or "").strip()
    t = re.sub(r"```(?:json)?", "", t, flags=re.I).replace("```", "").strip()
    texto, acciones = "", []
    d = None
    i, j = t.find("{"), t.rfind("}")
    if i != -1 and j > i:
        trozo = t[i:j + 1]
        try:
            d = json.loads(trozo)
        except Exception:
            try:
                d = json.loads(re.sub(r",\s*}", "}", trozo))
            except Exception:
                d = None
        if not isinstance(d, dict):
            d = None
    if d:
        texto = str(d.get("mensaje_usuario") or d.get("mensaje") or d.get("respuesta") or "").strip()
        acc = str(d.get("accion") or "").strip()
        lista = d.get("acciones") or []
        if isinstance(lista, str):
            lista = [lista]
        acciones = [str(a).strip() for a in lista if str(a).strip()]
        if acc:
            acciones.insert(0, acc)
    else:
        m = re.search(r'"(?:mensaje_usuario|mensaje|respuesta)"\s*:\s*"((?:[^"\\]|\\.)*)"', t, re.S)
        if m:
            try:
                texto = json.loads('"' + m.group(1) + '"')
            except Exception:
                texto = m.group(1)
        else:
            texto = t
        ma = re.search(r'"acciones"\s*:\s*\[([^\]]*)\]', t, re.S)
        if ma:
            acciones = [a.strip() for a in re.findall(r'"((?:[^"\\]|\\.)*)"', ma.group(1)) if a.strip()]
        macc = re.search(r'"accion"\s*:\s*"((?:[^"\\]|\\.)*)"', t)
        if macc and macc.group(1).strip():
            acciones.insert(0, macc.group(1).strip())
    if "{" in texto or "}" in texto:
        texto2 = limpiar_msg(texto)
        if texto2:
            texto = texto2
    return texto, acciones[:5]

def msg_error(err):
    e = (err or "").lower()
    if "429" in e or "rate" in e or "quota" in e or "limit" in e:
        return "Morty, la IA gratis llegó a su límite por ahora. Espera unos minutos y vuelve a hablar."
    if any(x in e for x in ("resolve", "timed out", "timeout", "urlerror", "connection", "network", "ssl", "temporary")):
        return "Morty, no hay señal para pensar. Revisa el wifi o los datos y vuelve a intentar."
    if any(x in e for x in ("401", "403", "unauthorized", "invalid api", "no auth")):
        return "Morty, la clave de la IA no sirve. Revisa las claves del archivo punto env."
    return "Morty, mi cerebro no engancha ahora. Revisa la señal e intenta otra vez."

def hora_actual():
    """Hora real del telefono, usando su zona horaria (no la de Termux)."""
    from datetime import datetime, timedelta, timezone
    dias = ["lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo"]
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
    dt = None
    tz = ""
    try:
        tz = subprocess.getoutput("getprop persist.sys.timezone").strip()
    except Exception:
        tz = ""
    if tz and "/" in tz:
        # 1) Zona horaria del telefono con zoneinfo.
        try:
            from zoneinfo import ZoneInfo
            dt = datetime.now(ZoneInfo(tz))
        except Exception:
            dt = None
        # 2) Si no hay datos de zona, pregunto la hora a internet en esa zona.
        if dt is None:
            try:
                u = "https://timeapi.io/api/Time/current/zone?timeZone=" + urllib.parse.quote(tz)
                j = json.loads(urllib.request.urlopen(u, timeout=8).read().decode("utf-8", errors="ignore"))
                dt = datetime(int(j["year"]), int(j["month"]), int(j["day"]), int(j["hour"]), int(j["minute"]))
            except Exception:
                dt = None
    if dt is None:
        # 3) Ultimo recurso: reloj local de Termux.
        dt = datetime.now()
    return f"Son las {dt.hour:02d}:{dt.minute:02d} del {dias[dt.weekday()]} {dt.day} de {meses[dt.month-1]} de {dt.year}."

def es_pregunta_hora(meta):
    b = (meta or "").lower().strip()
    if len(b) > 70:
        return False
    for w in ("alarma", "pon", "ponme", "recuerdame", "recuérdame", "recordar", "avisa", "avisar", "temporizador", "cronometro", "cronómetro"):
        if w in b:
            return False
    return bool(re.search(r"(qu[eé] hora|hora es|dime la hora|d[ií]me la hora|la hora actual|qu[eé] fecha|fecha es hoy|fecha de hoy|d[ií]a es hoy|d[ií]a de hoy)", b))

def ejecutar_accion(acc):
    if ":" in acc:
        tipo, arg = acc.split(":", 1)
    else:
        tipo, arg = acc, ""
    tipo = tipo.strip().lower().replace(" ", "_").replace("-", "_")
    arg = arg.strip()
    if tipo == "web":
        return hab.buscar_web(arg)
    if tipo == "leer":
        return hab.leer_pagina(arg)
    if tipo == "reproducir":
        return hx.reproducir(arg)
    if tipo == "clima":
        return hx.clima(arg)
    if tipo == "notificacion":
        if "|" in arg:
            tt, tx = arg.split("|", 1)
            return hx.notificacion(tt.strip(), tx.strip())
        return hx.notificacion("Rick", arg)
    if tipo == "alarma":
        if "|" in arg:
            hh, tt = arg.split("|", 1)
        else:
            hh, tt = arg, ""
        return hab.alarma(hh.strip(), tt.strip())
    if tipo == "sms" and "|" in arg:
        num, tx = arg.split("|", 1)
        return hx.enviar_sms(num.strip(), tx.strip())
    if tipo == "llamar":
        return hx.llamar(arg)
    if tipo == "contactos":
        return hx.buscar_contacto(arg)
    if tipo in ("vibracion", "vibrar"):
        return hx.vibracion(arg or 300)
    if tipo == "abrir":
        return hab.abrir_panel(arg)
    if tipo == "wifi":
        return hab.wifi(arg)
    if tipo == "deslizar" and arg.count(",") >= 3:
        p = [x.strip() for x in arg.split(",")]
        return hab.deslizar(p[0], p[1], p[2], p[3])
    if tipo == "url":
        return hx.abrir_url(arg)
    if tipo == "volumen" and "," in arg:
        st, nv = arg.split(",", 1)
        return hx.volumen(st.strip(), nv.strip())
    if tipo == "brillo":
        return hx.brillo(arg)
    if tipo == "linterna":
        return hx.linterna(arg or "on")
    if tipo == "foto":
        return hx.foto()
    if tipo == "ubicacion":
        return hx.ubicacion()
    if tipo == "portapapeles":
        return hx.portapapeles(arg)
    if tipo == "nota":
        return hab.guardar_nota(arg)
    if tipo == "habilidad":
        if " " in arg:
            nombre, resto = arg.split(" ", 1)
        else:
            nombre, resto = arg, ""
        return hab.ejecutar_habilidad_extra(nombre.strip(), resto.strip())
    if tipo == "app":
        return hab.abrir_app(arg)
    if tipo == "pantalla":
        return hab.ver_pantalla()
    if tipo in ("notificaciones", "leer_notificaciones"):
        return hab.notificaciones()
    if tipo in ("panel_notificaciones", "barra"):
        return hab.panel_notificaciones(arg or "on")
    if tipo == "apps":
        return hab.listar_apps(arg.lower() not in ("todas", "all"))
    if tipo == "tocar" and "," in arg:
        x, y = arg.split(",", 1)
        return hab.tocar(x.strip(), y.strip())
    if tipo in ("tocar_texto", "tocartexto", "tocar texto"):
        return hab.tocar_texto(arg)
    if tipo in ("pulsar", "pulsar_largo") and "," in arg:
        x, y = arg.split(",", 1)
        return hab.pulsar_largo(x.strip(), y.strip())
    if tipo == "escribir":
        return hab.escribir(arg)
    if tipo == "tecla":
        return hab.tecla(arg)
    if tipo == "bateria":
        return subprocess.getoutput("python3 /data/data/com.termux/files/home/agente/habilidades/bateria_frio.py")
    if tipo in ("hora", "fecha"):
        return hora_actual()
    if tipo == "shell":
        if any(b in arg.lower() for b in ["rm -rf /", "rm -rf ~", "mkfs", "reboot", "shutdown", "ollama"]):
            return "Comando bloqueado por seguridad."
        return hab.ejecutar_comando(arg)
    if tipo in ("adb", "adb_raw", "adb_shell"):
        if any(b in arg.lower() for b in ["rm -rf /", "mkfs", "reboot", "shutdown"]):
            return "Comando bloqueado por seguridad."
        return hab.adb_raw(arg)
    if tipo in ("termux", "termux_cmd"):
        return hab.termux_cmd(arg)
    # Fallback generico: cualquier funcion publica de hab o hx por nombre.
    if not tipo.startswith("_"):
        import inspect
        for modulo in (hab, hx):
            fn = getattr(modulo, tipo, None)
            if callable(fn):
                try:
                    params = list(inspect.signature(fn).parameters.values())
                    n = len(params)
                    if n == 0:
                        return fn()
                    if n == 1:
                        return fn(arg)
                    partes = [p.strip() for p in re.split(r"[,|]", arg)] if arg.strip() else []
                    while len(partes) < n:
                        partes.append("")
                    return fn(*partes[:n])
                except Exception as ex:
                    return f"Error ejecutando {tipo}: {ex}"
    return "Acción no reconocida."

def procesar_orden(meta, e, modo_live=False):
    registrar_puente(f"USUARIO: {meta}")
    # La hora y la fecha se contestan directo, sin IA: asi nunca sale mal.
    if es_pregunta_hora(meta):
        msg = "Morty, " + hora_actual()
        print(f"RICK: {msg}")
        registrar_puente(f"RICK: {msg}")
        notif(f"❄️ Rick Live | {leer_temperatura()}°C", msg[:60])
        hablar(msg, esperar=modo_live)
        chat = cargar_chat()
        chat.append({"role": "user", "content": meta})
        chat.append({"role": "assistant", "content": msg})
        guardar_chat(chat)
        return msg
    chat = cargar_chat()
    msgs = [{"role": "system", "content": SYS}] + chat + [
        {"role": "user", "content": f"[Temp: {leer_temperatura()}°C] {meta}"}
    ]
    r, err = ia(msgs, e)
    if not r:
        open(D + "/rick.log", "a").write(f"[ERROR IA] {err}\n")
        bajo = meta.lower()
        if "hora" in bajo or "fecha" in bajo:
            msg = hora_actual()
        else:
            msg = msg_error(err)
        print(f"RICK: {msg}")
        registrar_puente(f"RICK: {msg}")
        notif(f"❄️ Rick Live | {leer_temperatura()}°C", msg[:60])
        hablar(msg, esperar=modo_live)
        return msg

    texto, lista = parsear_respuesta(r)
    msg = limpiar_msg(texto)
    res_acc = ""

    if lista:
        hechos = []
        for a in lista:
            notif(f"⚡ Ejecutando | {leer_temperatura()}°C", a[:50])
            res_acc = ejecutar_accion(a)
            registrar_puente(f"ACCION: {a} -> {str(res_acc)[:180]}")
            hechos.append(f"'{a}': {str(res_acc)[:500]}")
        r2, _ = ia([
            {"role": "system", "content": SYS},
            {"role": "user", "content": "Orden: " + meta + "\nResultados:\n" + "\n".join(hechos) + "\nResume el resultado en voz natural, como Rick, con acciones vacia."}
        ], e)
        msg2 = ""
        if r2:
            t2, _ = parsear_respuesta(r2)
            msg2 = limpiar_msg(t2)
        if msg2:
            msg = msg2
        elif not msg:
            # Si la segunda IA falla, digo el resultado tal cual (ej. la hora).
            msg = limpiar_msg(str(res_acc))[:300]
    if not msg:
        msg = "Listo, Morty."

    if msg:
        print(f"RICK: {msg}")
        registrar_puente(f"RICK: {msg}")
        notif(f"❄️ Rick Live | {leer_temperatura()}°C", msg[:60])
        hablar(msg, esperar=modo_live)
        chat.append({"role": "user", "content": meta})
        chat.append({"role": "assistant", "content": msg})
        guardar_chat(chat)
    else:
        msg = "Listo, Morty."
        print(f"RICK: {msg}")
        hablar(msg, esperar=modo_live)

    enfriar()
    return msg

if __name__ == "__main__":
    e = env()
    if len(sys.argv) > 2 and sys.argv[1] in ("--orden", "--preguntar"):
        orden_txt = " ".join(sys.argv[2:]).strip()
        if orden_txt:
            procesar_orden(orden_txt, e, modo_live=(sys.argv[1] == "--orden"))
    sys.exit(0)
