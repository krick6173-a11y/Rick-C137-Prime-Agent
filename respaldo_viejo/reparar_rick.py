import os, subprocess, time, requests

HOME = os.path.expanduser("~")
CARPETA = os.path.join(HOME, "agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
SHORTCUTS_TASKS = os.path.join(HOME, ".shortcuts", "tasks")
os.makedirs(TRABAJO, exist_ok=True)
os.makedirs(SHORTCUTS_TASKS, exist_ok=True)

print("1. Deteniendo procesos viejos y limpiando bloqueos...")
for proc in ("watchdog.sh", "cerebro.py", "parec", "rec", "mpv"):
    subprocess.run(["pkill", "-9", "-f", proc], stderr=subprocess.DEVNULL)
time.sleep(1)

print("2. Reparando hablar_ahora.sh y widget silencioso...")
hablar_sh = os.path.join(CARPETA, "hablar_ahora.sh")
with open(hablar_sh, "w") as f:
    f.write(f"""#!/data/data/com.termux/files/usr/bin/bash
CARPETA="{CARPETA}"
mkdir -p "$CARPETA/trabajo"
if ! pgrep -f "python3.*cerebro.py" > /dev/null; then
    nohup python3 -u "$CARPETA/cerebro.py" > "$CARPETA/rick.log" 2>&1 &
    sleep 1
fi
touch "$CARPETA/trabajo/activar_oido.flag"
termux-toast -s "🎙️ Rick escuchando..." 2>/dev/null
""")
os.chmod(hablar_sh, 0o755)

widget_sh = os.path.join(SHORTCUTS_TASKS, "Hablar_con_Rick")
with open(widget_sh, "w") as f:
    f.write(f"""#!/data/data/com.termux/files/usr/bin/bash
/data/data/com.termux/files/usr/bin/bash "{hablar_sh}"
""")
os.chmod(widget_sh, 0o755)

print("3. Reparando enfriar.sh (proteccion termica y bateria bajo barra unica)...")
enfriar_sh = os.path.join(CARPETA, "enfriar.sh")
with open(enfriar_sh, "w") as f:
    f.write(f"""#!/data/data/com.termux/files/usr/bin/bash
SERIAL=$(adb devices | awk '/\\tdevice$/ && $1 !~ /^emulator-/ {{print $1; exit}}')
[ -z "$SERIAL" ] && SERIAL="192.168.1.3:5555"
TEMP=$(adb -s "$SERIAL" shell dumpsys battery 2>/dev/null | awk '/temperature:/ {{printf "%.1f", $2/10}}')
NIVEL=$(adb -s "$SERIAL" shell dumpsys battery 2>/dev/null | awk '/level:/ {{print $2}}')
adb -s "$SERIAL" shell am kill-all 2>/dev/null
adb -s "$SERIAL" shell settings put global low_power 1 2>/dev/null
MSG="Batería ${{NIVEL:-?}}% | ${{TEMP:-?}}°C. Segundo plano cerrado."
termux-notification --id "rick_prime_unico" --title "🧪 Rick C-137 Prime ❄️" --content "$MSG" --ongoing --priority high --button1 "🎙️ HABLAR" --button1-action "/data/data/com.termux/files/usr/bin/bash {hablar_sh}" --button2 "❄️ ENFRIANDO" --button2-action "/data/data/com.termux/files/usr/bin/bash {enfriar_sh}"
termux-tts-speak -l es -r 1.18 "Equipo enfriado a ${{TEMP:-?}} grados." 2>/dev/null
""")
os.chmod(enfriar_sh, 0o755)

print("4. Reparando agentes_prime.py (oido OpenSL_ES + voz + ADB real)...")
with open(os.path.join(CARPETA, "agentes_prime.py"), "w") as f:
    f.write(f"""import subprocess, os, re, time, requests, unicodedata, array, math, wave

CARPETA = "{CARPETA}"

def leer_env():
    datos = {{}}
    env_p = os.path.join(CARPETA, ".env")
    if os.path.exists(env_p):
        with open(env_p) as f:
            for linea in f:
                if "=" in linea and not linea.strip().startswith("#"):
                    k, v = linea.strip().split("=", 1)
                    datos[k.strip()] = v.strip().strip("'\\"")
    return datos

ENV = leer_env()

def obtener_adb():
    try:
        out = subprocess.check_output(["adb", "devices"], text=True, timeout=4)
        for line in out.splitlines()[1:]:
            if "\\tdevice" in line and not line.startswith("emulator-"):
                return line.split("\\t")[0].strip()
    except Exception:
        pass
    return ENV.get("ADB", "192.168.1.3:5555")

def adb(*args):
    serial = obtener_adb()
    r = subprocess.run(["adb", "-s", serial] + list(args), capture_output=True, text=True, timeout=15)
    return (r.stdout + r.stderr).strip()

def hablar(texto):
    if not texto or not texto.strip():
        return
    print(f"🗣️ RICK: {{texto}}", flush=True)
    subprocess.run(["pkill", "-9", "parec"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-9", "mpv"], stderr=subprocess.DEVNULL)
    mp3 = os.path.join(CARPETA, "resp.mp3")
    try:
        subprocess.run(
            ["edge-tts", "--voice", "es-MX-JorgeNeural", "--rate=+20%", "--pitch=-16Hz", "--text", texto, "--write-media", mp3],
            check=True, timeout=12, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        subprocess.run(["mpv", "--no-video", "--really-quiet", "--audio-buffer=0.2", mp3], check=True, timeout=20)
    except Exception:
        subprocess.run(["termux-tts-speak", "-l", "es", "-r", "1.18", texto], stderr=subprocess.DEVNULL)
    finally:
        if os.path.exists(mp3):
            try: os.remove(mp3)
            except Exception: pass

UMBRAL = 650
TROZOS_SILENCIO = 30
TROZOS_ESPERA = 100
TROZOS_MAXIMO = 300

def _preparar_audio():
    if subprocess.run(["pulseaudio", "--check"], stderr=subprocess.DEVNULL).returncode != 0:
        subprocess.run(["pulseaudio", "--start", "--exit-idle-time=-1"], stderr=subprocess.DEVNULL)
        time.sleep(2)
    fuentes = subprocess.run(["pactl", "list", "short", "sources"], capture_output=True, text=True).stdout
    if "OpenSL_ES_source" not in fuentes:
        subprocess.run(["pactl", "load-module", "module-sles-source"], capture_output=True)
        time.sleep(0.8)

def _nivel(trozo):
    a = array.array("h")
    a.frombytes(trozo[: len(trozo) // 2 * 2])
    return math.sqrt(sum(x * x for x in a) / len(a)) if a else 0

def escuchar():
    _preparar_audio()
    subprocess.run(["termux-vibrate", "-d", "90"], stderr=subprocess.DEVNULL)
    subprocess.run(["play", "-n", "synth", "0.10", "sin", "1050", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p = subprocess.Popen(
        ["parec", "-d", "OpenSL_ES_source", "--format=s16le", "--rate=16000", "--channels=1"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
    )
    previo, audio = [], []
    hablando = False
    callado, esperando = 0, 0
    try:
        while True:
            trozo = p.stdout.read(3200)
            if not trozo: break
            fuerte = _nivel(trozo) > UMBRAL
            if not hablando:
                previo.append(trozo)
                previo = previo[-5:]
                esperando += 1
                if fuerte:
                    hablando = True
                    audio = previo[:]
                    print("🎙️ Voz detectada...", flush=True)
                elif esperando >= TROZOS_ESPERA:
                    break
            else:
                audio.append(trozo)
                callado = 0 if fuerte else callado + 1
                if callado >= TROZOS_SILENCIO or len(audio) >= TROZOS_MAXIMO:
                    print("🔇 Fin de voz (3s silencio).", flush=True)
                    break
    finally:
        p.kill()
        subprocess.run(["pkill", "-9", "parec"], stderr=subprocess.DEVNULL)
    subprocess.run(["play", "-n", "synth", "0.08", "sin", "650", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not audio: return ""
    ruta = os.path.join(CARPETA, "trabajo", "voz.wav")
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(b"".join(audio))
    url_w = "https://api.groq." + "com/openai/v1/audio/transcriptions"
    for mod in ("whisper-large-v3-turbo", "whisper-large-v3"):
        try:
            with open(ruta, "rb") as f:
                r = requests.post(url_w, headers={{"Authorization": "Bearer " + ENV.get("GROQ_API_KEY", "")}},
                                  files={{"file": f}}, data={{"model": mod, "language": "es", "response_format": "text"}}, timeout=15)
            if r.status_code == 200 and r.text.strip():
                if os.path.exists(ruta): os.remove(ruta)
                return r.text.strip()
        except Exception: pass
    if os.path.exists(ruta): os.remove(ruta)
    return ""

def ver_pantalla():
    adb("shell", "uiautomator", "dump", "--compressed", "/sdcard/pantalla.xml")
    xml = adb("shell", "cat", "/sdcard/pantalla.xml")
    if "bounds=" not in xml: return "Pantalla sin lectura UI."
    cosas = []
    for m in re.finditer(r'(?:text|content-desc)="([^"]+)"[^>]*?bounds="\\[(\\d+),(\\d+)\\]\\[(\\d+),(\\d+)\\]"', xml):
        t, x1, y1, x2, y2 = m.groups()
        if t.strip(): cosas.append(f"{{t.strip()}} ({{(int(x1)+int(x2))//2}},{{(int(y1)+int(y2))//2}})")
    return " | ".join(dict.fromkeys(cosas))[:1400] or "Pantalla vacía"

def tocar(x, y): return adb("shell", "input", "tap", str(x), str(y))

def escribir(texto):
    limpio = unicodedata.normalize("NFD", str(texto))
    limpio = "".join(c for c in limpio if unicodedata.category(c) != "Mn")
    limpio = re.sub(r"[^A-Za-z0-9 .,@_-]", "", limpio)
    return adb("shell", "input", "text", limpio.replace(" ", "%s"))
""")

print("5. Reparando cerebro.py (sin bucles mudos + barra unica + auto-modelo Groq)...")
with open(os.path.join(CARPETA, "cerebro.py"), "w") as f:
    f.write(f"""import os, sys, json, time, hashlib, subprocess, requests
from agentes_prime import ENV, adb, hablar, escuchar, ver_pantalla, tocar, escribir

sys.stdout.reconfigure(line_buffering=True)
CARPETA = "{CARPETA}"
TRABAJO = os.path.join(CARPETA, "trabajo")
FLAG_OIDO = os.path.join(TRABAJO, "activar_oido.flag")
MEM_FILE = os.path.join(CARPETA, "memoria_rick.txt")
DIR_ACTUAL = CARPETA
BASH = "/data/data/com.termux/files/usr/bin/bash"

def notificar_estado(estado_texto):
    for viejo in ("rick_unico", "rick_prime", "alerta_calor", "enfriar"):
        subprocess.run(["termux-notification-remove", viejo], stderr=subprocess.DEVNULL)
    subprocess.run([
        "termux-notification",
        "--id", "rick_prime_unico",
        "--title", "🧪 Rick C-137 Prime",
        "--content", estado_texto,
        "--ongoing",
        "--priority", "high",
        "--button1", "🎙️ HABLAR",
        "--button1-action", f"{{BASH}} {{CARPETA}}/hablar_ahora.sh",
        "--button2", "❄️ ENFRIANDO",
        "--button2-action", f"{{BASH}} {{CARPETA}}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd, timeout=30):
    global DIR_ACTUAL
    cmd = cmd.strip()
    if cmd.startswith("cd ") and "&&" not in cmd and ";" not in cmd:
        destino = os.path.abspath(os.path.join(DIR_ACTUAL, cmd[3:].strip()))
        if os.path.isdir(destino):
            DIR_ACTUAL = destino
            return f"Carpeta actual: {{DIR_ACTUAL}}"
        return f"Error: no existe {{destino}}"
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, cwd=DIR_ACTUAL)
        out = (r.stdout + "\\n" + r.stderr).strip()
        return out[:1800] if out else "OK"
    except Exception as e:
        return f"Error: {{e}}"

def pedir_ia(mensajes):
    motores = []
    if ENV.get("GROQ_API_KEY", "").startswith("gsk_"):
        for mod in ("openai/gpt-oss-120b", "llama-3.1-8b-instant", "qwen/qwen3-32b"):
            motores.append(("groq", "https://api.groq." + "com/openai/v1/chat/completions", ENV["GROQ_API_KEY"], mod))
    if ENV.get("OPENROUTER_API_KEY", "").startswith("sk-or-"):
        motores.append(("openrouter", "https://openrouter." + "ai/api/v1/chat/completions", ENV["OPENROUTER_API_KEY"], "openrouter/free"))
    if ENV.get("NVIDIA_API_KEY", "").startswith("nvapi-"):
        motores.append(("nvidia", "https://api.nvidia." + "com/v1/chat/completions", ENV["NVIDIA_API_KEY"], "meta/llama-3.3-70b-instruct"))

    for nombre, url, key, mod in motores:
        try:
            r = requests.post(url, headers={{"Authorization": f"Bearer {{key}}", "Content-Type": "application/json"}},
                              json={{"model": mod, "messages": mensajes, "temperature": 0.2}}, timeout=25)
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"]
            print(f"WARN {{nombre}} ({{mod}}) HTTP {{r.status_code}}")
        except Exception as e:
            print(f"Fallo {{nombre}}: {{e}}")
    return '{{"respuesta": "Sin conexión con los motores de IA, revisa tu red.", "acciones": [], "seguir": false}}'

SYSTEM = '''Eres el único y supremo Rick C-137 Prime: genio omnisciente, directo, sarcástico y ejecutor omnipotente del teléfono Android de Vik.
Tienes control total mediante Bash y ADB, cuidando siempre la batería, temperatura y vida útil del celular sin bucles.
Responde SIEMPRE en JSON puro válido:
{{
  "respuesta": "frase corta en español para voz (máximo 15 palabras)",
  "acciones": [
    {{"tipo": "cmd", "valor": "comando bash"}},
    {{"tipo": "adb", "valor": "shell input keyevent 3"}},
    {{"tipo": "app", "valor": "com.paquete.app"}},
    {{"tipo": "tocar", "x": 500, "y": 800}},
    {{"tipo": "escribir", "valor": "texto"}}
  ],
  "recordar": "",
  "seguir": false
}}
Reglas:
- Si Vik hace una pregunta o reflexión, deja "acciones": [] y "seguir": false para responder de inmediato.
- Nunca hagas bucles silenciosos: si ejecutas algo, dilo en "respuesta".'''

notificar_estado("Listo. Toca HABLAR para dar una orden.")
print("🟢 Rick C-137 Prime auto-reparado, único y esperando órdenes...")

while True:
    if not os.path.exists(FLAG_OIDO):
        time.sleep(0.25)
        continue
    try: os.remove(FLAG_OIDO)
    except Exception: pass

    notificar_estado("🎙️ Escuchando (habla ahora)...")
    orden = escuchar()
    basura = ("gracias", "gracias.", "gracias por ver el video", "subtítulos", "amén", "suscríbete")
    if not orden or orden.lower().strip(" .!?,") in basura:
        notificar_estado("Listo. Toca HABLAR para dar una orden.")
        hablar("No escuché una orden clara.")
        continue

    notificar_estado("🧠 Pensando y ejecutando...")
    print(f"\\n🎤 ORDEN DE VIK: {{orden}}")
    memoria = open(MEM_FILE, encoding="utf-8").read()[-1200:] if os.path.exists(MEM_FILE) else ""
    historial = [{{"role": "user", "content": orden}}]
    feedback = ""
    ultima_huella = ""
    repeticiones = 0

    for paso in range(1, 6):
        if os.path.exists(FLAG_OIDO):
            try: os.remove(FLAG_OIDO)
            except Exception: pass
            notificar_estado("🎙️ Nueva orden prioritaria...")
            nueva = escuchar()
            if nueva:
                historial = [{{"role": "user", "content": nueva}}]
                feedback = ""
                repeticiones = 0

        pantalla = ver_pantalla()
        huella = hashlib.md5(pantalla.encode()).hexdigest()
        if huella == ultima_huella and paso > 1:
            repeticiones += 1
        else:
            repeticiones = 0
        ultima_huella = huella
        if repeticiones >= 2:
            hablar("La pantalla no cambia, detengo para cuidar el celular.")
            break

        estado = f"PASO {{paso}}/5\\nCARPETA: {{DIR_ACTUAL}}\\nMEMORIA: {{memoria}}\\nPANTALLA: {{pantalla}}\\nRESULTADO: {{feedback}}"
        msgs = [{{"role": "system", "content": SYSTEM}}] + historial[-4:] + [{{"role": "user", "content": estado}}]

        bruto = pedir_ia(msgs)
        try:
            i, f = bruto.find("{{"), bruto.rfind("}}") + 1
            plan = json.loads(bruto[i:f])
        except Exception:
            plan = {{"respuesta": bruto[:110], "acciones": [], "seguir": False}}

        voz = plan.get("respuesta", "")
        acciones = plan.get("acciones", [])
        seguir = bool(plan.get("seguir", False))
        if plan.get("recordar"):
            with open(MEM_FILE, "a", encoding="utf-8") as fm:
                fm.write(f"- {{plan['recordar'].strip()}}\\n")

        res_paso = []
        for ac in acciones:
            t = ac.get("tipo")
            if t == "cmd": res_paso.append(sh(ac.get("valor", "")))
            elif t == "adb": res_paso.append(adb(*str(ac.get("valor", "")).removeprefix("adb ").strip().split()))
            elif t == "app": res_paso.append(adb("shell", "monkey", "-p", str(ac.get("valor")), "-c", "android.intent.category.LAUNCHER", "1"))
            elif t == "tocar": res_paso.append(tocar(ac.get("x"), ac.get("y")))
            elif t == "escribir": res_paso.append(escribir(ac.get("valor", "")))

        feedback = "\\n".join(res_paso)
        if feedback: print(f"⚙️ EJECUTADO: {{feedback[:300]}}")
        if voz: hablar(voz)

        historial.append({{"role": "assistant", "content": json.dumps(plan, ensure_ascii=False)}})
        if not seguir or not acciones:
            break
        time.sleep(0.8)

    notificar_estado("Listo. Toca HABLAR para dar una orden.")
""")

print("6. Iniciando watchdog unico y verificando barra...")
subprocess.Popen(["nohup", "/data/data/com.termux/files/usr/bin/bash", os.path.join(CARPETA, "watchdog.sh")],
                 stdout=open(os.path.join(CARPETA, "watchdog.log"), "w"), stderr=subprocess.STDOUT)
time.sleep(2)
with open(os.path.join(CARPETA, "rick.log")) as f:
    print(f.read())
print("✅ AUTO-REPARACION COMPLETADA.")
