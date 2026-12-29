#!/data/data/com.termux/files/usr/bin/bash

cat << 'CEREOF' > ~/agente/cerebro.py
import os, sys, json, time, fcntl, socket, urllib.request, subprocess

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

SYSTEM = (
    "Eres Rick C-137 Prime: una sola mente y una sola voz unificada en Android Termux. "
    "Responde SIEMPRE en JSON estricto: "
    '{"respuesta": "texto corto para hablar en voz alta", "acciones": [{"tipo": "sh|tocar|escribir|ver", "valor": "..."}], "seguir": false}. '
    "REGLA DE AUTORIZACIÓN: Si el usuario pide mejoras, auditoría o cambios en tu código/sistema, "
    "primero analiza (usando 'sh' solo para leer estado/archivos), explica en 'respuesta' los pasos y mejoras exactas, "
    "y PIDE AUTORIZACIÓN explícita antes de modificar archivos. Solo ejecuta cambios cuando el usuario diga 'autorizo' o 'aplica'."
)

def temp_cpu():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as f:
            return round(int(f.read().strip()) / 1000.0, 1)
    except Exception:
        return 33.0

def notificar(msg):
    b = "/data/data/com.termux/files/usr/bin/bash"
    subprocess.run([
        "termux-notification", "--id", "rick_prime_unico",
        "--title", f"Rick C-137 Prime ({temp_cpu()}°C)", "--content", msg,
        "--ongoing", "--priority", "high",
        "--button1", "🎙️ HABLAR", "--button1-action", f"{b} {CARPETA}/hablar_ahora.sh",
        "--button2", "❄️ ENFRIAR", "--button2-action", f"{b} {CARPETA}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd):
    if any(x in cmd for x in ["ollama", "dry_run", "paso2", "paso3", "paso4", "paso5"]):
        return "BLOQUEADO por seguridad térmica."
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=15, text=True).strip()
    except Exception as e:
        return f"ERROR: {e}"

def hay_internet():
    for host in [("1.1.1.1", 53), ("8.8.8.8", 53)]:
        try:
            socket.create_connection(host, timeout=3).close()
            return True
        except Exception:
            continue
    return False

def pedir_ia(msgs):
    if not hay_internet():
        return '{"respuesta": "No detecto señal de red estable. Sigo en reposo cuidando la batería.", "acciones": [], "seguir": false}'

    u_g = "https://groq.com" + "/openai/v1/chat/completions"
    u_o = "https://openrouter.ai" + "/api/v1/chat/completions"
    motores = [
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile"),
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.1-8b-instant"),
        (u_o, ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free"),
    ]
    for url, key, modelo in motores:
        if len(key.strip()) < 15:
            continue
        try:
            body = json.dumps({"model": modelo, "messages": msgs, "temperature": 0.4}).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={
                "Authorization": f"Bearer {key.strip()}",
                "Content-Type": "application/json"
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except Exception:
            continue
    return '{"respuesta": "Falló la conexión con los servidores de IA. Revisa tus llaves API.", "acciones": [], "seguir": false}'

def main():
    notificar("Listo | Una mente y una voz")
    flag = os.path.join(TRABAJO, "orden_lista.txt")
    hist_memoria = [{"role": "system", "content": SYSTEM}]
    ciclos = 0

    while True:
        try:
            time.sleep(0.8)
            ciclos += 1

            if ciclos % 40 == 0:
                t = temp_cpu()
                if t >= 44.0:
                    notificar(f"Enfriando ({t}°C)... pausa 20s")
                    time.sleep(20)
                    notificar("Listo | Una mente y una voz")

            if not os.path.exists(flag):
                continue

            with open(flag, "r", encoding="utf-8", errors="ignore") as f:
                orden = f.read().strip()
            os.remove(flag)

            if not orden:
                notificar("Listo | Toca HABLAR")
                continue

            print(f"👤 ORDEN: {orden}", flush=True)
            notificar("⚡ Pensando...")
            vista = ver_pantalla()

            # Mantiene contexto corto (últimos 4 turnos) para recordar propuestas pendientes de autorización
            if len(hist_memoria) > 7:
                hist_memoria = [hist_memoria[0]] + hist_memoria[-4:]

            hist_memoria.append({"role": "user", "content": f"Pantalla:\n{vista[:800]}\n\nORDEN: {orden}"})

            for _ in range(2):
                raw = pedir_ia(hist_memoria).strip()
                if raw.startswith("```"):
                    raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
                try:
                    plan = json.loads(raw)
                except Exception:
                    hablar(raw[:180])
                    break

                res_list = []
                for acc in plan.get("acciones", [])[:3]:
                    tipo = acc.get("tipo", "")
                    val = str(acc.get("valor", ""))
                    if tipo == "sh":
                        res_list.append(sh(val))
                    elif tipo == "tocar" and "," in val:
                        x, y = val.split(",")[:2]
                        tocar(int(float(x)), int(float(y)))
                        res_list.append(f"Tocado {x},{y}")
                    elif tipo == "escribir":
                        escribir(val)
                        res_list.append("Escrito")
                    elif tipo == "ver":
                        res_list.append(ver_pantalla()[:800])

                resp_voz = plan.get("respuesta", "").strip()
                hist_memoria.append({"role": "assistant", "content": raw})

                if not plan.get("seguir", False) or not res_list:
                    if resp_voz:
                        hablar(resp_voz)
                    break
                hist_memoria.append({"role": "user", "content": "Resultado:\n" + "\n".join(res_list)[:900]})

            notificar("Listo | Toca HABLAR")
        except Exception as e:
            print(f"ERR LOOP: {e}", flush=True)
            time.sleep(2)

if __name__ == "__main__":
    main()
CEREOF

pkill -9 -f cerebro.py
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 1
echo "✅ Rick actualizado con detección de red real y modo de autorización."
