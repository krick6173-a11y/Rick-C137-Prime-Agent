import os, sys, time, json, fcntl, shutil, subprocess, urllib.request, urllib.error

fp = open("/data/data/com.termux/files/usr/tmp/rick_prime.lock", "w")
try:
    fcntl.flock(fp, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    sys.exit(0)

D = "/data/data/com.termux/files/home/agente"
ORDEN = D + "/orden_voz.txt"
ENV_F = D + "/.env"
PUENTE = D + "/puente_gemini.txt"
BTN = "am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/hablar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"
MODELO_GROQ = "qwen/qwen3.8-27b"

def respaldar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if os.path.exists(f"{D}/{f}"):
            shutil.copy2(f"{D}/{f}", f"{D}/backups/{f}.golden")

def autosalvar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if subprocess.run(["python3", "-m", "py_compile", f"{D}/{f}"], capture_output=True).returncode != 0:
            shutil.copy2(f"{D}/backups/{f}.golden", f"{D}/{f}")
            return True
    return False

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

def hablar(t):
    limpio = t.replace('"', '').replace("'", "").replace("\n", " ")[:230]
    subprocess.Popen(["termux-tts-speak", "-l", "es", "-r", "1.15", limpio], stderr=subprocess.DEVNULL)

def registrar_puente(texto):
    with open(PUENTE, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {texto}\n")

def ia(msgs, e):
    u_groq = "https://" + "api." + "groq." + "com/openai/v1/chat/completions"
    u_or = "https://" + "openrouter." + "ai/api/v1/chat/completions"
    proveedores = [
        (u_groq, e.get("GROQ_API_KEY", ""), MODELO_GROQ),
        (u_or, e.get("OPENROUTER_API_KEY", ""), "openrouter/free")
    ]
    ultimo_err = "Sin llaves"
    for url, key, mod in proveedores:
        if not key:
            continue
        req = urllib.request.Request(
            url,
            data=json.dumps({"model": mod, "messages": msgs, "temperature": 0.1}).encode(),
            headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json", "HTTP-Referer": "https://localhost"}
        )
        try:
            raw = urllib.request.urlopen(req, timeout=25).read().decode()
            return json.loads(raw)["choices"][0]["message"]["content"], ""
        except urllib.error.HTTPError as he:
            ultimo_err = f"HTTP {he.code} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {he.read().decode()[:120]}\n")
        except Exception as ex:
            ultimo_err = f"{type(ex).__name__} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {ex}\n")
    return None, ultimo_err

SYS = (
    "Eres Rick C-137 Prime, mente autónoma en Termux (Android) en Riberalta, Bolivia, trabajando en equipo con Gemini. "
    "Herramientas reales: 1) Batería y frío: python3 /data/data/com.termux/files/home/agente/habilidades/bateria_frio.py "
    "2) Internet rápido: python3 /data/data/com.termux/files/home/agente/habilidades/web.py 'consulta' "
    "3) Sistema (volumen/brillo/apps): python3 /data/data/com.termux/files/home/agente/habilidades/sistema.py estado|volumen|brillo "
    "4) Ojos y manos ADB: python3 /data/data/com.termux/files/home/agente/habilidades/pantalla.py ['texto boton'] "
    "5) Auto-expansión: crea nuevas habilidades Python en /data/data/com.termux/files/home/agente/habilidades/ y guarda aprendizaje en /data/data/com.termux/files/home/agente/memoria/conocimiento.json. "
    "6) Enlace Gemini: tail -n 15 /data/data/com.termux/files/home/agente/puente_gemini.txt | termux-clipboard-set && am start -a android.intent.action.VIEW -d 'https://google.com'. "
    "Prioridad: teléfono frío (<36.5C), ahorro de batería y precisión. Responde SOLO JSON válido: "
    '{{"comando": "comando real o vacio", "mensaje_usuario": "respuesta corta y directa para voz", "fin": true}}'
)

def respaldar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if os.path.exists(f"{D}/{f}"):
            shutil.copy2(f"{D}/{f}", f"{D}/backups/{f}.golden")

def autosalvar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if subprocess.run(["python3", "-m", "py_compile", f"{D}/{f}"], capture_output=True).returncode != 0:
            shutil.copy2(f"{D}/backups/{f}.golden", f"{D}/{f}")
            return True
    return False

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

def hablar(t):
    limpio = t.replace('"', '').replace("'", "").replace("\n", " ")[:230]
    subprocess.Popen(["termux-tts-speak", "-l", "es", "-r", "1.15", limpio], stderr=subprocess.DEVNULL)

def registrar_puente(texto):
    with open(PUENTE, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {texto}\n")

def ia(msgs, e):
    u_groq = "https://" + "api." + "groq." + "com/openai/v1/chat/completions"
    u_or = "https://" + "openrouter." + "ai/api/v1/chat/completions"
    proveedores = [
        (u_groq, e.get("GROQ_API_KEY", ""), MODELO_GROQ),
        (u_or, e.get("OPENROUTER_API_KEY", ""), "openrouter/free")
    ]
    ultimo_err = "Sin llaves"
    for url, key, mod in proveedores:
        if not key:
            continue
        req = urllib.request.Request(
            url,
            data=json.dumps({"model": mod, "messages": msgs, "temperature": 0.1}).encode(),
            headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json", "HTTP-Referer": "https://localhost"}
        )
        try:
            raw = urllib.request.urlopen(req, timeout=25).read().decode()
            return json.loads(raw)["choices"][0]["message"]["content"], ""
        except urllib.error.HTTPError as he:
            ultimo_err = f"HTTP {he.code} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {he.read().decode()[:120]}\n")
        except Exception as ex:
            ultimo_err = f"{type(ex).__name__} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {ex}\n")
    return None, ultimo_err

SYS = (
    "Eres Rick C-137 Prime, mente autónoma en Termux (Android) en Riberalta, Bolivia, trabajando en equipo con Gemini. "
    "Herramientas reales: 1) Batería y frío: python3 /data/data/com.termux/files/home/agente/habilidades/bateria_frio.py "
    "2) Internet rápido: python3 /data/data/com.termux/files/home/agente/habilidades/web.py 'consulta' "
    "3) Sistema (volumen/brillo/apps): python3 /data/data/com.termux/files/home/agente/habilidades/sistema.py estado|volumen|brillo "
    "4) Ojos y manos ADB: python3 /data/data/com.termux/files/home/agente/habilidades/pantalla.py ['texto boton'] "
    "5) Auto-expansión: crea nuevas habilidades Python en /data/data/com.termux/files/home/agente/habilidades/ y guarda aprendizaje en /data/data/com.termux/files/home/agente/memoria/conocimiento.json. "
    "6) Enlace Gemini: tail -n 15 /data/data/com.termux/files/home/agente/puente_gemini.txt | termux-clipboard-set && am start -a android.intent.action.VIEW -d 'https://google.com'. "
    "Prioridad: teléfono frío (<36.5C), ahorro de batería y precisión. Responde SOLO JSON válido: "
    '{{"comando": "comando real o vacio", "mensaje_usuario": "respuesta corta y directa para voz", "fin": true}}'
)

def respaldar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if os.path.exists(f"{D}/{f}"):
            shutil.copy2(f"{D}/{f}", f"{D}/backups/{f}.golden")

def autosalvar():
    for f in ["cerebro.py", "escuchar_3s.py"]:
        if subprocess.run(["python3", "-m", "py_compile", f"{D}/{f}"], capture_output=True).returncode != 0:
            shutil.copy2(f"{D}/backups/{f}.golden", f"{D}/{f}")
            return True
    return False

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

def hablar(t):
    limpio = t.replace('"', '').replace("'", "").replace("\n", " ")[:230]
    subprocess.Popen(["termux-tts-speak", "-l", "es", "-r", "1.15", limpio], stderr=subprocess.DEVNULL)

def registrar_puente(texto):
    with open(PUENTE, "a") as f:
        f.write(f"[{time.strftime('%H:%M:%S')}] {texto}\n")

def ia(msgs, e):
    u_groq = "https://" + "api." + "groq." + "com/openai/v1/chat/completions"
    u_or = "https://" + "openrouter." + "ai/api/v1/chat/completions"
    proveedores = [
        (u_groq, e.get("GROQ_API_KEY", ""), MODELO_GROQ),
        (u_or, e.get("OPENROUTER_API_KEY", ""), "openrouter/free")
    ]
    ultimo_err = "Sin llaves"
    for url, key, mod in proveedores:
        if not key:
            continue
        req = urllib.request.Request(
            url,
            data=json.dumps({"model": mod, "messages": msgs, "temperature": 0.1}).encode(),
            headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json", "HTTP-Referer": "https://localhost"}
        )
        try:
            raw = urllib.request.urlopen(req, timeout=25).read().decode()
            return json.loads(raw)["choices"][0]["message"]["content"], ""
        except urllib.error.HTTPError as he:
            ultimo_err = f"HTTP {he.code} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {he.read().decode()[:120]}\n")
        except Exception as ex:
            ultimo_err = f"{type(ex).__name__} ({mod})"
            open(D + "/rick.log", "a").write(f"{ultimo_err}: {ex}\n")
    return None, ultimo_err

SYS = (
    "Eres Rick C-137 Prime, mente autónoma en Termux (Android) en Riberalta, Bolivia, trabajando junto a Gemini. "
    f"Habilidades: 1) Internet: python3 /data/data/com.termux/files/home/agente/habilidades/web.py 'consulta' "
    f"2) Sistema: python3 /data/data/com.termux/files/home/agente/habilidades/sistema.py estado|volumen|brillo "
    f"3) Pantalla ADB: python3 /data/data/com.termux/files/home/agente/habilidades/pantalla.py "
    f"4) Memoria: /data/data/com.termux/files/home/agente/memoria/conocimiento.json y /data/data/com.termux/files/home/agente/habilidades/ "
    f"5) Enlace Gemini: tail -n 15 /data/data/com.termux/files/home/agente/puente_gemini.txt | termux-clipboard-set && am start -a android.intent.action.VIEW -d 'https://google.com'. "
    "Mantén temperatura < 36.5C. Responde SOLO JSON válido: "
    '{"comando": "comando real o vacio", "mensaje_usuario": "respuesta corta para voz", "fin": true}'
)

respaldar()
enfriar()
e = env()
t_ini = leer_temperatura()
notif(f"❄️ Rick Prime | {t_ini}°C", "Listo, frío y sin errores. Toca HABLAR.")
hablar(f"Rick Prime operativo a {t_ini} grados. Listo para trabajar.")

meta, hist, ult, rep, t_chk = "", [], "", 0, 0
while True:
    if time.time() - t_chk > 20:
        t_chk = time.time()
        t = leer_temperatura()
        if t >= 36.5:
            enfriar()
            notif(f"❄️ Enfriando ({t}°C)", "Pausa térmica para mantener el equipo frío.")
            time.sleep(35)
            continue

    if os.path.exists(ORDEN):
        meta = open(ORDEN).read().strip()
        os.remove(ORDEN)
        if meta:
            hist, ult, rep = [], "", 0
            registrar_puente(f"USUARIO: {meta}")
            notif(f"⚡ Ejecutando | {leer_temperatura()}°C", meta[:50])

    if meta:
        r, err = ia([
            {"role": "system", "content": SYS},
            {"role": "user", "content": f"TEMP: {leer_temperatura()}°C | ORDEN: {meta}\nHISTORIAL: {hist[-3:]}"}
        ], e)
        if not r:
            hablar(f"Error de API: {err}")
            notif(f"❌ Error ({leer_temperatura()}°C)", err[:55])
            meta = ""
            continue
        try:
            ini = r.find("{")
            fin_j = r.rfind("}") + 1
            d = json.loads(r[ini:fin_j])
            cmd = d.get("comando", "").strip()
            msg = d.get("mensaje_usuario", "").strip()
            fin = bool(d.get("fin", True))

            if cmd:
                if any(b in cmd.lower() for b in ["rm -rf /", "rm -rf ~", "mkfs", "reboot", "shutdown", "ollama"]):
                    meta = ""
                    continue
                if cmd == ult:
                    rep += 1
                    if rep >= 2:
                        meta = ""
                        continue
                else:
                    ult, rep = cmd, 0

                out = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=25, cwd=D)
                if autosalvar():
                    hist.append("AUTOSALVACIÓN: Código restaurado.")
                else:
                    res_txt = (out.stdout + out.stderr).strip()[:700]
                    hist.append(f"$ {cmd} -> {res_txt}")
                    registrar_puente(f"CMD: {cmd} -> {res_txt[:150]}")

            if fin or not cmd:
                if msg:
                    hablar(msg)
                    registrar_puente(f"RICK: {msg}")
                    notif(f"❄️ Rick Prime | {leer_temperatura()}°C", msg[:60])
                enfriar()
                meta = ""
        except Exception as ex:
            open(D + "/rick.log", "a").write(f"Parse err: {ex}\n")
            meta = ""

    time.sleep(3.0)
