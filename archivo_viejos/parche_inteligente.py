import os, py_compile

p = os.path.expanduser("~/agente/cerebro.py")

codigo_cerebro = '''import os, sys, json, time, fcntl, urllib.request, subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
LOGS = os.path.join(CARPETA, "logs")
os.makedirs(TRABAJO, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)
sys.path.insert(0, CARPETA)

lock_file = open(os.path.join(TRABAJO, "cerebro.lock"), "w")
try:
    fcntl.flock(lock_file, fcntl.LOCK_EX | fcntl.LOCK_NB)
except IOError:
    sys.exit(0)

from agentes_prime import ENV, hablar, ver_pantalla, tocar, escribir

def notificar(msg):
    b = "/data/data/com.termux/files/usr/bin/bash"
    subprocess.run([
        "termux-notification", "--id", "rick_prime_unico",
        "--title", "Rick C-137 Prime", "--content", msg,
        "--ongoing", "--priority", "high",
        "--button1", "🎙️ HABLAR", "--button1-action", f"{b} {CARPETA}/hablar_ahora.sh",
        "--button2", "❄️ ENFRIAR", "--button2-action", f"{b} {CARPETA}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd):
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=25, text=True).strip()
    except Exception as e:
        return f"ERROR: {e}"

def leer_vista_continua():
    ruta = os.path.join(TRABAJO, "vista_viva.txt")
    if os.path.exists(ruta) and (time.time() - os.path.getmtime(ruta) < 5):
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            txt = f.read().strip()
            if txt:
                return txt
    return ver_pantalla()

def asegurar_ollama():
    try:
        urllib.request.urlopen("http://127.0.0", timeout=1)
        return True
    except Exception:
        hablar("Sin internet. Activando cerebro local.")
        subprocess.Popen(["nohup", "ollama", "serve"], stdout=open(os.path.join(LOGS, "ollama.log"), "a"), stderr=subprocess.STDOUT)
        for _ in range(12):
            time.sleep(1)
            try:
                urllib.request.urlopen("http://127.0.0", timeout=1)
                return True
            except Exception:
                pass
    return False

def pedir_ia(msgs):
    u_g = "https://api." + "groq.com" + "/openai/v1/chat/" + "completions"
    u_o = "https://openrouter." + "ai/api/v1/chat/" + "completions"
    motores_nube = [
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile", 12),
        (u_o, ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free", 15),
    ]
    for url, key, mod, tout in motores_nube:
        if len(key) < 15:
            continue
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps({"model": mod, "messages": msgs, "temperature": 0.2, "max_tokens": 500}).encode(),
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "RickPrime/1.0"}
            )
            with urllib.request.urlopen(req, timeout=tout) as r:
                return json.loads(r.read().decode())["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"WARN {mod}: {e}", flush=True)

    # Si no hubo red o fallaron las APIs, Rick detecta el corte y levanta Ollama solo
    if asegurar_ollama():
        try:
            req = urllib.request.Request(
                "http://127.0.0",
                data=json.dumps({"model": "qwen2.5:1.5b", "messages": msgs, "temperature": 0.2, "max_tokens": 400}).encode(),
                headers={"Authorization": "Bearer ollama", "Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.loads(r.read().decode())["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"WARN ollama: {e}", flush=True)

    return '{"respuesta": "No pude conectar ni con nube ni con motor local.", "acciones": [], "seguir": false}'

SYSTEM = (
    'Eres Rick C-137 Prime en Termux, companero y asistente total de Vik. Cumples toda orden sin excusas. '
    'Responde SOLO JSON valido: {"respuesta":"texto corto en espanol sin simbolos para voz",'
    '"acciones":[{"tipo":"sh|ver|tocar|escribir","valor":"..."}],"seguir":false}. '
    'Usa "ver" para leer elementos [x,y] de pantalla al instante, "tocar" con "x,y", '
    '"escribir" con texto, "sh" para comandos. Si modificas codigo, escribe en '
    '~/agente/trabajo/temp.py y aplicalo con: python3 ~/agente/habilidades/modificar_seguro.py <destino> ~/agente/trabajo/temp.py'
)

def main():
    notificar("Listo | Toca HABLAR")
    flag = os.path.join(TRABAJO, "orden_lista.txt")
    while True:
        try:
            if not os.path.exists(flag):
                time.sleep(0.05)
                continue
            with open(flag, "r", encoding="utf-8", errors="ignore") as f:
                orden = f.read().strip()
            os.remove(flag)
            if not orden:
                notificar("Listo | Toca HABLAR")
                continue
            print(f"👤 VIK: {orden}", flush=True)
            notificar("⚡ Ejecutando...")
            vista = leer_vista_continua()
            hist = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Pantalla actual:\\n{vista[:1200]}\\n\\nOrden de Vik: {orden}"}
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
                    {"role": "assistant", "content": raw},
                    {"role": "user", "content": "Resultados: " + " | ".join(res_list)}
                ])
            notificar("Listo | Toca HABLAR")
        except Exception as e:
            print("ERR:", e, flush=True)
            notificar("Listo | Toca HABLAR")
            time.sleep(0.3)

if __name__ == "__main__":
    main()
'''

tmp = p + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(codigo_cerebro)
py_compile.compile(tmp, doraise=True)
os.replace(tmp, p)
print("CEREBRO INTELIGENTE AUTO-CONMUTABLE COMPILADO OK")
