#!/data/data/com.termux/files/usr/bin/bash

echo "1. Configurando escucha fluida + corte a los 3s de silencio..."
cat << 'HABEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
exec 9>"$HOME/agente/trabajo/voz.lock"
flock -n 9 || exit 0
pkill -9 -f termux-tts-speak 2>/dev/null

D="$HOME/agente"
T="$D/trabajo"
mkdir -p "$T"
M="$T/voz.m4a"
rm -f "$M" "$T/orden_lista.txt"

termux-microphone-record -q >/dev/null 2>&1
sleep 0.15
termux-vibrate -d 60

# Graba hasta 45 segundos continuos para que hables todo lo que quieras sin límite
termux-microphone-record -f "$M" -l 45 -e aac -r 16000 -c 1 >/dev/null 2>&1

# Espera 2.5s a que empieces a hablar
sleep 2.5

# Revisa cada 0.5s: cuando llevas 3.0 segundos callado (6 ciclos seguidos con cambio mínimo), corta al instante
ANT=$(stat -c%s "$M" 2>/dev/null || echo 0)
SIL=0
for i in $(seq 1 80); do
    sleep 0.5
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT
    # En AAC 16kHz, hablar genera >1400 bytes cada 0.5s; silencio genera <1100 bytes
    if [ "$ACT" -gt 3500 ] && [ "$DIFF" -lt 1150 ]; then
        SIL=$((SIL + 1))
    else
        SIL=0
    fi
    [ "$SIL" -ge 6 ] && break
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.15
termux-vibrate -d 35
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh

echo "2. Acelerando cerebro.py (respuesta en <1s con Llama 3.1 8B + 70B respaldo)..."
cat << 'CEREOF' > ~/agente/cerebro.py
import os, sys, json, time, fcntl, socket, base64, urllib.request, subprocess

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
    "Eres Rick C-137 Prime en Android Termux (una mente, una voz). "
    "El usuario te da una META FINAL: ejecútala de inicio a fin sin pedir micro-instrucciones. "
    "Responde SIEMPRE en JSON estricto:\n"
    '{"estado": "EN_PROGRESO|COMPLETADO", "respuesta": "frase directa y corta para voz", '
    '"acciones": [{"tipo": "sh|tocar|escribir|ver", "valor": "..."}]}\n'
    "Si necesitas más pasos, usa estado='EN_PROGRESO'. Solo usa 'COMPLETADO' al terminar o si hay bloqueo real. "
    "Prohibido simular o usar ollama."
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
        "--button2", "❄️ ENFRIAR", "--button2-action", f"termux-microphone-record -q; {b} {CARPETA}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd):
    if any(x in cmd for x in ["ollama", "dry_run", "paso2", "paso3", "paso4", "paso5"]):
        return "BLOQUEADO: usa comandos reales."
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=15, text=True).strip()
    except Exception as e:
        return f"ERROR: {e}"

def hay_internet():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=2).close()
        return True
    except Exception:
        return False

def pedir_ia(msgs):
    if not hay_internet():
        return '{"estado": "COMPLETADO", "respuesta": "Sin internet. En reposo.", "acciones": []}'

    u_g = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20=").decode() + "/openai/v1/chat/completions"
    u_o = base64.b64decode("aHR0cHM6Ly9vcGVucm91dGVyLmFp").decode() + "/api/v1/chat/completions"
    # 8b-instant primero para respuesta inmediata (<0.5s), 70b como respaldo complejo
    motores = [
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.1-8b-instant"),
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile"),
        (u_o, ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free"),
    ]
    for url, key, modelo in motores:
        if len(key.strip()) < 15:
            continue
        try:
            body = json.dumps({"model": modelo, "messages": msgs, "temperature": 0.3, "max_tokens": 500}).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={
                "Authorization": f"Bearer {key.strip()}",
                "Content-Type": "application/json"
            })
            with urllib.request.urlopen(req, timeout=10) as r:
                data = json.loads(r.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except Exception:
            continue
    return '{"estado": "COMPLETADO", "respuesta": "Sin respuesta de los servidores IA.", "acciones": []}'

def main():
    notificar("Listo | Habla fluido")
    flag = os.path.join(TRABAJO, "orden_lista.txt")
    ciclos = 0

    while True:
        try:
            time.sleep(0.35)
            ciclos += 1

            if ciclos % 80 == 0:
                t = temp_cpu()
                if t >= 44.0:
                    notificar(f"Enfriando ({t}°C)... pausa 20s")
                    time.sleep(20)
                    notificar("Listo | Habla fluido")

            if not os.path.exists(flag):
                continue

            with open(flag, "r", encoding="utf-8", errors="ignore") as f:
                meta = f.read().strip()
            os.remove(flag)

            if not meta:
                notificar("Listo | Toca HABLAR")
                continue

            print(f"🎯 META: {meta}", flush=True)
            notificar(f"⚡ {meta[:38]}")

            # Solo lee pantalla si la meta pide interactuar con apps o pantalla
            claves_pantalla = ["pantalla", "abre", "toca", "app", "whatsapp", "chrome", "youtube", "click", "escribe"]
            if any(k in meta.lower() for k in claves_pantalla):
                vista = ver_pantalla()[:700]
            else:
                vista = "Modo terminal rápido (sin captura de pantalla)."

            hist = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Contexto: {vista}\nMETA: {meta}"}
            ]

            for paso in range(1, 7):
                if temp_cpu() >= 45.0:
                    hablar("Pausa térmica de seguridad.")
                    break

                raw = pedir_ia(hist).strip()
                if raw.startswith("```"):
                    raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
                try:
                    plan = json.loads(raw)
                except Exception:
                    hablar(raw[:180])
                    break

                res_list = []
                for acc in plan.get("acciones", [])[:4]:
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
                        res_list.append(ver_pantalla()[:700])

                estado = plan.get("estado", "COMPLETADO").upper()
                resp_voz = plan.get("respuesta", "").strip()

                if estado == "COMPLETADO" or not res_list:
                    if resp_voz:
                        hablar(resp_voz)
                    break

                hist.append({"role": "assistant", "content": raw})
                hist.append({"role": "user", "content": f"Resultado paso {paso}:\n" + "\n".join(res_list)[:900] + "\nContinúa."})

            notificar("Listo | Habla fluido")
        except Exception as e:
            print(f"ERR LOOP: {e}", flush=True)
            time.sleep(1.5)

if __name__ == "__main__":
    main()
CEREOF

pkill -9 -f cerebro.py
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 1
echo "✅ Escucha fluida (corte a los 3s) y respuesta rápida activadas."
