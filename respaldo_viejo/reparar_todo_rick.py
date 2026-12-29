import os, sys, json, time, base64, shutil, py_compile, subprocess, urllib.request

HOME = os.path.expanduser("~")
CARPETA = os.path.join(HOME, "agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
LOGS = os.path.join(CARPETA, "logs")
HABS = os.path.join(CARPETA, "habilidades")
os.makedirs(TRABAJO, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)
os.makedirs(HABS, exist_ok=True)

# URLs codificadas para evitar cortes al pegar en terminal
URL_GROQ_CHAT = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3YxL2NoYXQvY29tcGxldGlvbnM=").decode()
URL_OR_CHAT   = base64.b64decode("aHR0cHM6Ly9vcGVucm91dGVyLmFpL2FwaS92MS9jaGF0L2NvbXBsZXRpb25z").decode()
URL_OLLAMA    = base64.b64decode("aHR0cDovLzEyNy4wLjAuMToxMTQzNC92MS9jaGF0L2NvbXBsZXRpb25z").decode()
URL_GROQ_STT  = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3YxL2F1ZGlvL3RyYW5zY3JpcHRpb25z").decode()

def escribir_seguro(ruta, contenido):
    tmp = ruta + ".tmp_build"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(contenido)
    if ruta.endswith(".py"):
        py_compile.compile(tmp, doraise=True)
    else:
        os.chmod(tmp, 0o755)
    os.replace(tmp, ruta)

# 1. OIDO HIBRIDO (Groq Whisper rapido online + Android nativo offline + corte por silencio)
oido_code = f'''import os, sys, json, time, subprocess, urllib.request, uuid

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)
WAV = os.path.join(TRABAJO, "voz.wav")

ENV = {{}}
env_path = os.path.join(CARPETA, ".env")
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                ENV[k.strip()] = v.strip().strip("'\\"")

def hablar(texto):
    subprocess.run(["termux-tts-speak", "-l", "es", "-r", "1.22", texto], stderr=subprocess.DEVNULL)

def whisper_online(wav_path, key):
    if len(key) < 15:
        return ""
    boundary = uuid.uuid4().hex
    with open(wav_path, "rb") as f:
        audio_bytes = f.read()
    partes = [
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"model\\"\\r\\n\\r\\nwhisper-large-v3-turbo\\r\\n".encode(),
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"language\\"\\r\\n\\r\\nes\\r\\n".encode(),
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"response_format\\"\\r\\n\\r\\ntext\\r\\n".encode(),
        f"--{{boundary}}\\r\\nContent-Disposition: form-data; name=\\"file\\"; filename=\\"voz.wav\\"\\r\\nContent-Type: audio/wav\\r\\n\\r\\n".encode() + audio_bytes + b"\\r\\n",
        f"--{{boundary}}--\\r\\n".encode()
    ]
    body = b"".join(partes)
    req = urllib.request.Request(
        "{URL_GROQ_STT}",
        data=body,
        headers={{
            "Authorization": f"Bearer {{key}}",
            "Content-Type": f"multipart/form-data; boundary={{boundary}}",
            "User-Agent": "RickPrime/1.0"
        }}
    )
    try:
        with urllib.request.urlopen(req, timeout=9) as r:
            return r.read().decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""

def stt_offline():
    try:
        out = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
        return out
    except Exception:
        return ""

if os.path.exists(WAV):
    os.remove(WAV)

subprocess.run(["termux-vibrate", "-d", "65"], stderr=subprocess.DEVNULL)
subprocess.run(["play", "-n", "synth", "0.08", "sin", "1050", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

subprocess.run(
    ["rec", "-q", "-r", "16000", "-c", "1", "-b", "16", WAV, "silence", "1", "0.1", "2%", "1", "1.0", "2%", "trim", "0", "12"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)

subprocess.run(["play", "-n", "synth", "0.07", "sin", "650", "vol", "0.7"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

texto = ""
if os.path.exists(WAV) and os.path.getsize(WAV) >= 3500:
    texto = whisper_online(WAV, ENV.get("GROQ_API_KEY", ""))

if os.path.exists(WAV):
    os.remove(WAV)

if not texto:
    texto = stt_offline()

basura = ("gracias", "gracias.", "gracias por ver el video", "subtítulos", "amén", "suscríbete")
if not texto or texto.lower().strip(" .!?,") in basura:
    hablar("No capté la orden.")
    sys.exit(0)

subprocess.run(["termux-vibrate", "-d", "45"], stderr=subprocess.DEVNULL)
tmp = os.path.join(TRABAJO, "orden.tmp")
with open(tmp, "w", encoding="utf-8") as f:
    f.write(texto)
os.replace(tmp, os.path.join(TRABAJO, "orden_pendiente.txt"))
'''

# 2. CEREBRO UNICO HIBRIDO (Groq -> OpenRouter -> Ollama Local + Vista Continua + Auto-mejora segura)
cerebro_code = f'''import os, sys, json, time, fcntl, urllib.request, subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
os.makedirs(TRABAJO, exist_ok=True)
sys.path.insert(0, CARPETA)

lock_file = open(os.path.join(TRABAJO, "cerebro.lock"), "w")
try:
    fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    sys.exit(0)

from agentes_prime import ENV, hablar, escuchar, ver_pantalla, tocar, escribir

def notificar(msg):
    b = "/data/data/com.termux/files/usr/bin/bash"
    subprocess.run([
        "termux-notification", "--id", "rick_prime_unico",
        "--title", "Rick C-137 Prime", "--content", msg,
        "--ongoing", "--priority", "high",
        "--button1", "🎙️ HABLAR", "--button1-action", f"{{b}} {{CARPETA}}/hablar_ahora.sh",
        "--button2", "❄️ ENFRIAR", "--button2-action", f"{{b}} {{CARPETA}}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=25, text=True).strip()
    except Exception as e:
        return f"ERROR: {{e}}"

def leer_vista_continua():
    ruta = os.path.join(TRABAJO, "vista_viva.txt")
    if os.path.exists(ruta) and (time.time() - os.path.getmtime(ruta) < 5):
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read().strip()
            if txt:
                return txt
    return ver_pantalla()

def pedir_ia(msgs):
    motores = [
        ("{URL_GROQ_CHAT}", ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile", 10),
        ("{URL_OR_CHAT}", ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free", 14),
        ("{URL_OLLAMA}", "ollama", "qwen2.5:1.5b", 35),
    ]
    for url, key, mod, tout in motores:
        if "127.0.0.1" not in url and len(key) < 15:
            continue
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps({{"model": mod, "messages": msgs, "temperature": 0.2, "max_tokens": 500}}).encode(),
                headers={{"Authorization": f"Bearer {{key}}", "Content-Type": "application/json", "User-Agent": "RickPrime/1.0"}}
            )
            with urllib.request.urlopen(req, timeout=tout) as r:
                return json.loads(r.read().decode())["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"WARN {{mod}}: {{e}}", flush=True)
    return '{{"respuesta": "Motor local iniciando, intenta en unos segundos.", "acciones": [], "seguir": false}}'

SYSTEM = (
    'Eres Rick C-137 Prime en Termux, companero y asistente total de Vik. Cumples toda orden sin excusas. '
    'Responde SOLO JSON valido: {{"respuesta":"texto corto en espanol sin simbolos para voz",'
    '"acciones":[{{"tipo":"sh|ver|tocar|escribir","valor":"..."}}],"seguir":false}}. '
    'Usa "ver" para leer elementos [x,y] de pantalla al instante, "tocar" con "x,y", '
    '"escribir" con texto, "sh" para comandos. Si modificas codigo, escribe en '
    '~/agente/trabajo/temp.py y aplicalo con: python3 ~/agente/habilidades/modificar_seguro.py <destino> ~/agente/trabajo/temp.py'
)

def main():
    notificar("Listo | Toca HABLAR")
    flag = os.path.join(TRABAJO, "activar_oido.flag")
    while True:
        try:
            if not os.path.exists(flag):
                time.sleep(0.05)
                continue
            os.remove(flag)
            notificar("🎙️ Escuchando...")
            orden = escuchar()
            if not orden:
                notificar("Listo | Toca HABLAR")
                continue
            print(f"👤 VIK: {{orden}}", flush=True)
            notificar("⚡ Ejecutando...")
            vista = leer_vista_continua()
            hist = [
                {{"role": "system", "content": SYSTEM}},
                {{"role": "user", "content": f"Pantalla actual:\\n{{vista[:1200]}}\\n\\nOrden de Vik: {{orden}}"}}
            ]
            prev = ""
            for _ in range(5):
                raw = pedir_ia(hist).strip()
                if raw.startswith("```"):
                    raw = raw.split("\\n", 1)[-1].rsplit("```", 1)[0].strip()
                try:
                    plan = json.loads(raw)
                except Exception:
                    hablar(raw[:220])
                    break
                accs = plan.get("acciones", [])
                firma = json.dumps(accs, sort_keys=True)
                if firma and firma == prev:
                    break
                prev = firma
                res_list = []
                for a in accs:
                    t, v = a.get("tipo", ""), str(a.get("valor", ""))
                    if t == "sh": res_list.append(sh(v)[:400])
                    elif t == "ver": res_list.append(leer_vista_continua()[:1200])
                    elif t == "tocar" and "," in v: tocar(*v.split(",", 1)); res_list.append("ok")
                    elif t == "escribir": escribir(v); res_list.append("ok")
                seguir = bool(plan.get("seguir", False)) and bool(accs)
                if plan.get("respuesta") and not seguir:
                    hablar(plan["respuesta"])
                if not seguir:
                    break
                hist.extend([
                    {{"role": "assistant", "content": raw}},
                    {{"role": "user", "content": "Resultados: " + " | ".join(res_list)}}
                ])
            notificar("Listo | Toca HABLAR")
        except Exception as e:
            print("ERR:", e, flush=True)
            notificar("Listo | Toca HABLAR")
            time.sleep(0.3)

if __name__ == "__main__":
    main()
'''

escribir_seguro(os.path.join(CARPETA, "oido_whisper.py"), oido_code)
escribir_seguro(os.path.join(CARPETA, "cerebro.py"), cerebro_code)

# 3. Asegurar Widget sincronizado con hablar_ahora.sh
sc_dir = os.path.join(HOME, ".shortcuts")
os.makedirs(sc_dir, exist_ok=True)
escribir_seguro(os.path.join(sc_dir, "Hablar_con_Rick"), "#!/data/data/com.termux/files/usr/bin/bash\nbash ~/agente/hablar_ahora.sh\n")

# 4. Reiniciar servicios limpios y verificar
subprocess.run(["adb", "disconnect", "emulator-5554"], stderr=subprocess.DEVNULL)
subprocess.run(["pkill", "-f", "watchdog.sh"], stderr=subprocess.DEVNULL)
subprocess.run(["pkill", "-f", "cerebro.py"], stderr=subprocess.DEVNULL)
time.sleep(1)
subprocess.Popen(["nohup", "bash", os.path.join(CARPETA, "watchdog.sh")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(3)

print("=== VERIFICACION FINAL AUTOMATICA ===")
print("1. Cerebro URLs OK:", URL_GROQ_CHAT in open(os.path.join(CARPETA, "cerebro.py")).read())
print("2. Oido URLs OK:", URL_GROQ_STT in open(os.path.join(CARPETA, "oido_whisper.py")).read())
ps = subprocess.check_output("ps -ef | grep -E 'cerebro|ojo_continuo|watchdog|ollama' | grep -v grep", shell=True, text=True)
print("3. Procesos activos:\n" + ps)
