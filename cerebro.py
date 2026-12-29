import os, sys, time, json, fcntl, shutil, subprocess, urllib.request, urllib.error

D = "/data/data/com.termux/files/home/agente"
sys.path.insert(0, D)
import habilidades as hab
import habilidades_extra as hx

ORDEN = D + "/orden_voz.txt"
ENV_F = D + "/.env"
PUENTE = D + "/puente_gemini.txt"
HIST_CHAT = D + "/trabajo/chat_live.json"
BTN = "bash /data/data/com.termux/files/home/agente/hablar_ahora.sh"
MODELOS_GROQ = ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]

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
    subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-f", "termux-microphone-record"], stderr=subprocess.DEVNULL)

def notif(t, c):
    subprocess.run([
        "termux-notification", "--id", "rick_unico",
        "--title", t, "--content", c, "--ongoing",
        "--button1", "HABLAR", "--button1-action", BTN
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

def cargar_chat():
    if os.path.exists(HIST_CHAT):
        try:
            return json.load(open(HIST_CHAT))[-6:]
        except Exception:
            pass
    return []

def guardar_chat(msgs):
    os.makedirs(os.path.dirname(HIST_CHAT), exist_ok=True)
    json.dump(msgs[-6:], open(HIST_CHAT, "w"), ensure_ascii=False)

def _pedir(url, key, mod, msgs, temp):
    cuerpo = {"model": mod, "messages": msgs}
    if temp is not None:
        cuerpo["temperature"] = temp
    req = urllib.request.Request(
        url,
        data=json.dumps(cuerpo).encode(),
        headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json", "HTTP-Referer": "https://localhost"}
    )
    try:
        raw = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", errors="ignore")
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
    gk = e.get("GROQ_API_KEY", "")
    if gk:
        for mod in MODELOS_GROQ:
            proveedores.append(("https://groq.com", gk, mod))
    ok = e.get("OPENROUTER_API_KEY", "")
    if ok:
        proveedores.append(("https://openrouter.ai", ok, "openrouter/free"))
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
    "Eres Rick C-137 Prime, asistente de voz en tiempo real en Termux (Tecno Spark 20, Riberalta, Bolivia). "
    "Habla natural, directo y breve (ideal para escucharse por voz, sin símbolos raros ni markdown). "
    "Si es charla o pregunta general, deja 'accion' vacía y responde en 'mensaje_usuario'. "
    "Si el usuario pide ejecutar algo real, usa UNA de estas acciones exactas:\n"
    "- web:consulta\n"
    "- app:nombre_app\n"
    "- pantalla\n"
    "- tocar:x,y\n"
    "- escribir:texto\n"
    "- tecla:3|4|66\n"
    "- bateria\n"
    "- shell:comando_termux\n"
    "- leer:url\n"
    "- deslizar:x1,y1,x2,y2\n"
    "- url:direccion\n"
    "- volumen:media,0-15\n"
    "- brillo:1-255\n"
    "- linterna:on|off\n"
    "- foto\n"
    "- ubicacion\n"
    "- portapapeles:texto (vacío para leer)\n"
    "- nota:texto\n"
    "- habilidad:nombre args\n"
    "Si una accion de pantalla o app responde ADB no conectado, dilo tal cual al usuario. "
    "Responde SOLO JSON válido: "
    '{"accion": "", "mensaje_usuario": "respuesta hablada clara", "fin": true}'
)

def ejecutar_accion(acc):
    if ":" in acc:
        tipo, arg = acc.split(":", 1)
    else:
        tipo, arg = acc, ""
    tipo = tipo.strip().lower()
    arg = arg.strip()
    if tipo == "web":
        return hab.buscar_web(arg)
    if tipo == "leer":
        return hab.leer_pagina(arg)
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
    if tipo == "tocar" and "," in arg:
        x, y = arg.split(",", 1)
        return hab.tocar(x.strip(), y.strip())
    if tipo == "escribir":
        return hab.escribir(arg)
    if tipo == "tecla":
        return hab.tecla(arg)
    if tipo == "bateria":
        return subprocess.getoutput("python3 /data/data/com.termux/files/home/agente/habilidades/bateria_frio.py")
    if tipo == "shell":
        if any(b in arg.lower() for b in ["rm -rf /", "rm -rf ~", "mkfs", "reboot", "shutdown", "ollama"]):
            return "Comando bloqueado por seguridad."
        return hab.ejecutar_comando(arg)
    return "Acción no reconocida."

def procesar_orden(meta, e, modo_live=False):
    registrar_puente(f"USUARIO: {meta}")
    chat = cargar_chat()
    msgs = [{"role": "system", "content": SYS}] + chat + [
        {"role": "user", "content": f"[Temp: {leer_temperatura()}°C] {meta}"}
    ]
    r, err = ia(msgs, e)
    if not r:
        open(D + "/rick.log", "a").write(f"[ERROR IA] {err}\n")
        msg = "No pude conectar con mi cerebro. Intenta otra vez."
        hablar(msg, esperar=modo_live)
        return msg

    try:
        d = json.loads(r[r.find("{"):r.rfind("}") + 1])
    except Exception:
        d = {"accion": "", "mensaje_usuario": r.strip(), "fin": True}

    acc = d.get("accion", "").strip()
    msg = d.get("mensaje_usuario", "").strip()

    if acc:
        notif(f"⚡ Ejecutando | {leer_temperatura()}°C", acc[:50])
        res_acc = ejecutar_accion(acc)
        registrar_puente(f"ACCION: {acc} -> {str(res_acc)[:180]}")
        r2, _ = ia([
            {"role": "system", "content": SYS},
            {"role": "user", "content": f"Orden: {meta}\nResultado de '{acc}': {str(res_acc)[:900]}\nResume el resultado en voz natural para el usuario con accion vacía."}
        ], e)
        if r2:
            try:
                d2 = json.loads(r2[r2.find("{"):r2.rfind("}") + 1])
                msg = d2.get("mensaje_usuario", msg).strip() or msg
            except Exception:
                msg = r2.strip()

    if msg:
        print(f"RICK: {msg}")
        registrar_puente(f"RICK: {msg}")
        notif(f"❄️ Rick Live | {leer_temperatura()}°C", msg[:60])
        hablar(msg, esperar=modo_live)
        chat.append({"role": "user", "content": meta})
        chat.append({"role": "assistant", "content": msg})
        guardar_chat(chat)

    enfriar()
    return msg

if __name__ == "__main__":
    e = env()
    if len(sys.argv) > 2 and sys.argv[1] in ("--orden", "--preguntar"):
        orden_txt = " ".join(sys.argv[2:]).strip()
        if orden_txt:
            procesar_orden(orden_txt, e, modo_live=(sys.argv[1] == "--orden"))
        sys.exit(0)

    fp = open("/data/data/com.termux/files/usr/tmp/rick_prime.lock", "w")
    try:
        fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except IOError:
        sys.exit(0)

    enfriar()
    t_ini = leer_temperatura()
    notif(f"❄️ Rick Prime | {t_ini}°C", "Operativo. Usa widget Hablar_con_Rick para modo Live.")
    while True:
        if leer_temperatura() >= 36.5:
            enfriar()
            time.sleep(30)
            continue
        if os.path.exists(ORDEN):
            meta = open(ORDEN).read().strip()
            os.remove(ORDEN)
            if meta:
                procesar_orden(meta, e, modo_live=False)
        time.sleep(2.5)
