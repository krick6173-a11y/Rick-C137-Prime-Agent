import os, sys, json, time, fcntl, urllib.request, subprocess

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
from habilidades.bitacora_viva import registrar, leer_contexto_reciente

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
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=15, text=True).strip()
    except Exception as e:
        return f"ERROR: {e}"

def leer_vista():
    ruta = os.path.join(TRABAJO, "vista_viva.txt")
    if os.path.exists(ruta) and (time.time() - os.path.getmtime(ruta) < 5):
        txt = open(ruta, "r", encoding="utf-8", errors="ignore").read().strip()
        if txt:
            return txt
    return ver_pantalla()

def url_local(path=""):
    return "http://" + "127.0.0.1" + ":11434" + path

def asegurar_ollama():
    try:
        urllib.request.urlopen(url_local("/api/tags"), timeout=1)
        return True
    except Exception:
        subprocess.Popen(["nohup", "ollama", "serve"], stdout=open(os.path.join(LOGS, "ollama.log"), "a"), stderr=subprocess.STDOUT)
        for _ in range(10):
            time.sleep(0.8)
            try:
                urllib.request.urlopen(url_local("/api/tags"), timeout=1)
                return True
            except Exception:
                pass
    return False

def pedir_ia(msgs):
    u_g = "https://api.groq.com/openai/v1/chat/completions"
    u_o = "https://openrouter." + "ai/api/v1/chat/" + "completions"
    motores = [
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.1-8b-instant", 5),
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile", 7),
        (u_o, ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free", 8),
    ]
    for url, key, mod, tout in motores:
        if len(key) < 15:
            continue
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps({"model": mod, "messages": msgs, "temperature": 0.1, "max_tokens": 350}).encode(),
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "RickPrime/1.0"}
            )
            with urllib.request.urlopen(req, timeout=tout) as r:
                return (json.loads(r.read().decode())["choices"][0]["message"].get("content") or "").strip()
        except Exception as e:
            print(f"WARN {mod}: {e}", flush=True)

    if asegurar_ollama():
        try:
            req = urllib.request.Request(
                url_local("/v1/chat/completions"),
                data=json.dumps({"model": "qwen2.5:1.5b", "messages": msgs, "temperature": 0.1, "max_tokens": 300}).encode(),
                headers={"Authorization": "Bearer ollama", "Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=30) as r:
                return (json.loads(r.read().decode())["choices"][0]["message"].get("content") or "").strip()
        except Exception as e:
            print(f"WARN ollama: {e}", flush=True)

    return '{"respuesta": "Sin conexion ni motor local.", "acciones": [], "seguir": false}'

SYSTEM = (
    'Eres Rick C-137 Prime en Termux. Directo, rapido, sin rodeos. '
    'Responde SOLO JSON valido: {"respuesta":"frase corta para voz sin simbolos",'
    '"acciones":[{"tipo":"sh|ver|tocar|escribir","valor":"..."}],"seguir":false}. '
    'Reglas: usa las coordenadas [x,y] de Pantalla actual para tocar directo sin pedir ver de nuevo. '
    'Pon seguir en false casi siempre; solo true si necesitas leer resultado antes de hablar.'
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
            vista = leer_vista()
            mem = leer_contexto_reciente()
            hist = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Memoria reciente:\n{mem[-800:]}\n\nPantalla actual:\n{vista[:900]}\n\nOrden: {orden}"}
            ]
            accs, res_list = [], []
            for _ in range(2):
                raw = pedir_ia(hist).strip()
                if raw.startswith("```"):
                    raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
                try:
                    plan = json.loads(raw)
                except Exception:
                    hablar(raw[:200])
                    break
                accs = plan.get("acciones", [])
                res_list = []
                for a in accs:
                    t, v = a.get("tipo", ""), str(a.get("valor", ""))
                    if t == "sh": res_list.append(sh(v)[:350])
                    elif t == "ver": res_list.append(leer_vista()[:1000])
                    elif t == "tocar" and "," in v: tocar(*v.split(",", 1)); res_list.append("ok")
                    elif t == "escribir": escribir(v); res_list.append("ok")
                seguir = bool(plan.get("seguir", False)) and bool(accs)
                if plan.get("respuesta") and not seguir:
                    hablar(plan["respuesta"])
                if not seguir:
                    break
                hist.extend([
                    {"role": "assistant", "content": raw},
                    {"role": "user", "content": "Resultado: " + " | ".join(res_list)}
                ])
            registrar(orden, vista, str(accs), " | ".join(res_list), fallo=any("ERROR" in r for r in res_list))
            notificar("Listo | Toca HABLAR")
        except Exception as e:
            print("ERR:", e, flush=True)
            notificar("Listo | Toca HABLAR")
            time.sleep(0.2)

if __name__ == "__main__":
    main()
