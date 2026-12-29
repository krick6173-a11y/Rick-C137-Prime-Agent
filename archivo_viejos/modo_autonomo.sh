#!/data/data/com.termux/files/usr/bin/bash

echo "1. Actualizando micrófono sin cortes prematuros..."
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
sleep 0.2
termux-vibrate -d 70

# Graba hasta 25 segundos sin cortar tus pausas al hablar
termux-microphone-record -f "$M" -l 25 -e aac -r 16000 -c 1 >/dev/null 2>&1

# Espera 4 segundos iniciales y solo corta si hay silencio real prolongado (4.5s sin crecimiento)
sleep 4.0
ANT=0
SIL=0
for i in $(seq 1 40); do
    sleep 0.5
    ACT=$(stat -c%s "$M" 2>/dev/null || echo 0)
    DIFF=$((ACT - ANT))
    ANT=$ACT
    if [ "$ACT" -gt 4000 ] && [ "$DIFF" -lt 350 ]; then
        SIL=$((SIL + 1))
    else
        SIL=0
    fi
    [ "$SIL" -ge 9 ] && break
done

termux-microphone-record -q >/dev/null 2>&1
sleep 0.3
termux-vibrate -d 45
python3 "$D/transcribir.py"
HABEOF
chmod +x ~/agente/hablar_ahora.sh

echo "2. Activando cerebro autónomo por metas (de inicio a fin)..."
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
    "Eres Rick C-137 Prime: agente autónomo en Android Termux (una sola mente, una sola voz). "
    "El usuario te da una META FINAL. NO le pidas instrucciones paso a paso ni le preguntes cómo hacerlo: "
    "tú mismo diagnosticas, ejecutas comandos reales, verificas el resultado y continúas hasta lograr la meta completa. "
    "Responde SIEMPRE en JSON estricto con este formato:\n"
    '{"estado": "EN_PROGRESO|COMPLETADO", "respuesta": "resumen corto para decir por voz al terminar o si ocurre un bloqueo real", '
    '"acciones": [{"tipo": "sh|tocar|escribir|ver", "valor": "..."}]}\n'
    "REGLAS:\n"
    "1. Si faltan pasos para terminar la meta, pon estado='EN_PROGRESO' y sigue ejecutando acciones en el siguiente turno.\n"
    "2. Solo habla por voz cuando estado='COMPLETADO' (o si necesitas confirmar un permiso crítico de sistema).\n"
    "3. Prohibido simular resultados, usar ollama o crear scripts repetitivos pasoXX.py."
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
        "--button2", "⏹️ PARAR", "--button2-action", f"termux-microphone-record -q; {b} {CARPETA}/enfriar.sh"
    ], stderr=subprocess.DEVNULL)

def sh(cmd):
    if any(x in cmd for x in ["ollama", "dry_run", "paso2", "paso3", "paso4", "paso5"]):
        return "BLOQUEADO: usa comandos directos reales."
    try:
        return subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT, timeout=20, text=True).strip()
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
        return '{"estado": "COMPLETADO", "respuesta": "Sin red estable. En reposo.", "acciones": []}'

    u_g = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20=").decode() + "/openai/v1/chat/completions"
    u_o = base64.b64decode("aHR0cHM6Ly9vcGVucm91dGVyLmFp").decode() + "/api/v1/chat/completions"
    motores = [
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.3-70b-versatile"),
        (u_g, ENV.get("GROQ_API_KEY", ""), "llama-3.1-8b-instant"),
        (u_o, ENV.get("OPENROUTER_API_KEY", ""), "openrouter/free"),
    ]
    for url, key, modelo in motores:
        if len(key.strip()) < 15:
            continue
        try:
            body = json.dumps({"model": modelo, "messages": msgs, "temperature": 0.3}).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={
                "Authorization": f"Bearer {key.strip()}",
                "Content-Type": "application/json"
            })
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except Exception:
            continue
    return '{"estado": "COMPLETADO", "respuesta": "Error conectando con los motores de IA.", "acciones": []}'

def main():
    notificar("Listo | Dame una meta")
    flag = os.path.join(TRABAJO, "orden_lista.txt")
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
                    notificar("Listo | Dame una meta")

            if not os.path.exists(flag):
                continue

            with open(flag, "r", encoding="utf-8", errors="ignore") as f:
                meta = f.read().strip()
            os.remove(flag)

            if not meta:
                notificar("Listo | Toca HABLAR")
                continue

            print(f"🎯 META: {meta}", flush=True)
            notificar(f"⚡ Meta: {meta[:35]}...")
            vista = ver_pantalla()
            hist = [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": f"Pantalla actual:\n{vista[:800]}\n\nMETA A LOGRAR DE INICIO A FIN: {meta}"}
            ]

            # Ejecuta hasta 6 ciclos autónomos por meta con pausa térmica entre pasos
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
                        res_list.append("Texto escrito")
                    elif tipo == "ver":
                        res_list.append(ver_pantalla()[:800])

                estado = plan.get("estado", "COMPLETADO").upper()
                resp_voz = plan.get("respuesta", "").strip()
                print(f"  [Paso {paso} | {estado}] Acciones: {len(res_list)}", flush=True)

                if estado == "COMPLETADO" or not res_list:
                    if resp_voz:
                        hablar(resp_voz)
                    break

                hist.append({"role": "assistant", "content": raw})
                hist.append({"role": "user", "content": f"Resultado paso {paso}:\n" + "\n".join(res_list)[:1000] + "\nContinúa hasta completar la meta."})
                time.sleep(0.5)

            notificar("Listo | Dame una meta")
        except Exception as e:
            print(f"ERR LOOP: {e}", flush=True)
            time.sleep(2)

if __name__ == "__main__":
    main()
CEREOF

pkill -9 -f cerebro.py
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 1
echo "✅ Modo autónomo activado y grabación extendida a 25s."
