#!/data/data/com.termux/files/usr/bin/bash

echo "🧹 1. Matando procesos atorados y limpiando TODAS las notificaciones..."
pkill -9 -f cerebro.py 2>/dev/null
pkill -9 -f escuchar_3s.py 2>/dev/null
pkill -9 -f hablar_ahora.sh 2>/dev/null
termux-microphone-record -q 2>/dev/null

# Borrar cualquier notificación vieja o fantasma de Termux:API
cmd notification snooze --id rick_unico 2>/dev/null
for id in rick_unico rick_prime_id rick_salud rick_estado rick 0 1 2 3 4 5; do
    termux-notification-remove "$id" 2>/dev/null
done

D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/backups" "$D/trabajo" ~/.shortcuts

echo "📲 2. Creando controlador de notificación ÚNICA (actualizar_panel.sh)..."
cat << 'SHEOF' > "$D/actualizar_panel.sh"
#!/data/data/com.termux/files/usr/bin/bash
ESTADO=${1:-"Listo y Protegido"}
BTN_HABLAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/hablar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"
BTN_ENFRIAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/enfriar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"

termux-notification \
  --id "rick_unico_oficial" \
  --title "🧪 Rick C-137 Prime" \
  --content "$ESTADO" \
  --ongoing \
  --priority high \
  --alert-once \
  --button1 "🎙️ HABLAR" \
  --button1-action "$BTN_HABLAR" \
  --button2 "❄️ ENFRIAR" \
  --button2-action "$BTN_ENFRIAR"
SHEOF
chmod +x "$D/actualizar_panel.sh"

echo "❄️ 3. Creando botón ENFRIAR anti-atoros (enfriar_ahora.sh)..."
cat << 'SHEOF' > "$D/enfriar_ahora.sh"
#!/data/data/com.termux/files/usr/bin/bash
pkill -9 -f cerebro.py 2>/dev/null
pkill -9 -f escuchar_3s.py 2>/dev/null
termux-microphone-record -q 2>/dev/null
rm -f /data/data/com.termux/files/home/agente/bloqueo.lock
termux-toast "❄️ Rick reiniciado y enfriando"
bash /data/data/com.termux/files/home/agente/actualizar_panel.sh "Enfriando (Listo)"
SHEOF
chmod +x "$D/enfriar_ahora.sh"

echo "🎙️ 4. Creando oído anti-atoros en Español (escuchar_3s.py)..."
cat << 'PYEOF' > "$D/escuchar_3s.py"
import os, time, subprocess, urllib.request, json, uuid

D = "/data/data/com.termux/files/home/agente"
audio = D + "/trabajo/voz.m4a"
orden = D + "/orden_voz.txt"
env_f = D + "/.env"

def panel(msg):
    subprocess.run(["bash", D + "/actualizar_panel.sh", msg], stderr=subprocess.DEVNULL)

def get_key(nombre):
    if os.path.exists(env_f):
        for l in open(env_f):
            if l.strip().startswith(nombre + "="):
                return l.split("=", 1)[1].strip().strip("\"'")
    return ""

# Liberar micrófono previo por si estaba atorado
subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.3)
if os.path.exists(audio):
    os.remove(audio)

panel("🎙️ ESCUCHANDO... Habla ahora")
subprocess.run(["termux-vibrate", "-d", "60"], stderr=subprocess.DEVNULL)
subprocess.run(["termux-microphone-record", "-f", audio, "-l", "30"], stderr=subprocess.DEVNULL)

time.sleep(2.0)
ultimo_tam = os.path.getsize(audio) if os.path.exists(audio) else 0
silencio = 0.0
hablo = False

# Máximo 20 segundos para que nunca se quede atorado
for _ in range(40):
    time.sleep(0.5)
    if not os.path.exists(audio):
        break
    tam = os.path.getsize(audio)
    diff = tam - ultimo_tam
    ultimo_tam = tam

    if diff > 1300:
        hablo = True
        silencio = 0.0
    else:
        silencio += 0.5

    if hablo and silencio >= 2.5:
        break
    if not hablo and silencio >= 6.0:
        break

subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)
time.sleep(0.3)
subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)

if not hablo or not os.path.exists(audio) or os.path.getsize(audio) < 2500:
    panel("Listo (No escuché voz)")
    exit(0)

panel("🧠 Transcribiendo tu voz...")
k = get_key("GROQ_API_KEY")
b = uuid.uuid4().hex
data = open(audio, "rb").read()
nl = "\r\n"
body = (
    f"--{b}{nl}Content-Disposition: form-data; name=\"file\"; filename=\"voz.m4a\"{nl}"
    f"Content-Type: audio/mp4{nl}{nl}"
).encode() + data + (
    f"{nl}--{b}{nl}Content-Disposition: form-data; name=\"model\"{nl}{nl}whisper-large-v3-turbo{nl}"
    f"--{b}{nl}Content-Disposition: form-data; name=\"language\"{nl}{nl}es{nl}"
    f"--{b}--{nl}"
).encode()

url = "https://groq.com"
req = urllib.request.Request(url, data=body, headers={
    "Authorization": f"Bearer {k}",
    "User-Agent": "Mozilla/5.0",
    "Content-Type": f"multipart/form-data; boundary={b}"
})

try:
    txt = json.loads(urllib.request.urlopen(req, timeout=20).read().decode())["text"].strip()
    if txt:
        open(orden, "w").write(txt)
    else:
        panel("Listo (Audio vacío)")
except Exception as e:
    panel(f"Error oído: {str(e)[:30]}")
PYEOF

echo "🧠 5. Reparando URLs y blindaje en cerebro.py..."
cat << 'PYEOF' > "$D/cerebro.py"
import os, sys, json, argparse, subprocess, urllib.request

D = "/data/data/com.termux/files/home/agente"
sys.path.append(D)
from sistema_salud import verificar_salud
import editar_seguro

ENV_FILE = os.path.join(D, ".env")
MEMORIA_FILE = os.path.join(D, "memoria.json")

def get_key(nombre):
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith(nombre + "="):
                    return line.split("=", 1)[1].strip().strip("\"'")
    return os.environ.get(nombre, "")

def panel(estado):
    subprocess.run(["bash", os.path.join(D, "actualizar_panel.sh"), estado], stderr=subprocess.DEVNULL)

def hablar(texto):
    limpio = texto.replace('"', '').replace("'", "").replace("\n", " ")
    subprocess.run(["termux-tts-speak", "-l", "es", limpio], stderr=subprocess.DEVNULL)

def asegurar_adb():
    subprocess.run(["bash", os.path.join(D, "auto_adb.sh")], stderr=subprocess.DEVNULL)
    return "\tdevice" in subprocess.getoutput("adb devices")

def cargar_memoria():
    if os.path.exists(MEMORIA_FILE):
        try:
            return json.load(open(MEMORIA_FILE, "r", encoding="utf-8"))[-4:]
        except Exception:
            pass
    return []

def guardar_memoria(orden, respuesta):
    hist = cargar_memoria()
    hist.append({"usuario": orden, "rick": respuesta})
    json.dump(hist[-8:], open(MEMORIA_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

SYSTEM_PROMPT = """Eres Rick C-137 Prime, asistente autónomo en Android (Termux + ADB).
Acciones disponibles para `accion_shell`:
- Home: `adb shell input keyevent 3` | Atrás: `adb shell input keyevent 4`
- Tocar (X,Y): `adb shell input tap X Y` | Deslizar: `adb shell input swipe X1 Y1 X2 Y2 300`
- Abrir Ajustes/Depuración: `adb shell am start -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS`
- Abrir Apps: `adb shell monkey -p PAQUETE -c android.intent.category.LAUNCHER 1`
REGLAS:
1. Responde SIEMPRE en ESPAÑOL claro y breve (máximo 2 frases en voz).
2. Devuelve SOLO JSON válido:
{"respuesta_voz": "...", "accion_shell": "...", "editar_archivo": {"ruta": "", "codigo": ""}}"""

def consultar_ia(orden, adb_ok, salud_msg):
    groq_key = get_key("GROQ_API_KEY")
    or_key = get_key("OPENROUTER_API_KEY")

    proveedores = []
    if groq_key:
        proveedores.append(("https://groq.com", groq_key, "llama-3.3-70b-versatile"))
    if or_key:
        proveedores.append(("https://openrouter.ai", or_key, "meta-llama/llama-3.3-70b-instruct:free"))
        proveedores.append(("https://openrouter.ai", or_key, "openrouter/free"))

    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in cargar_memoria():
        mensajes.append({"role": "user", "content": h["usuario"]})
        mensajes.append({"role": "assistant", "content": h["rick"]})
    mensajes.append({"role": "user", "content": f"[Salud: {salud_msg} | ADB: {'OK' if adb_ok else 'OFF'}] {orden}"})

    for url, key, modelo in proveedores:
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
        payload = {"model": modelo, "messages": mensajes, "temperature": 0.2}
        if "groq.com" in url:
            payload["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                texto = raw["choices"][0]["message"]["content"].strip()
                if "```json" in texto:
                    texto = texto.split("```json")[1].split("```")[0].strip()
                elif "```" in texto:
                    texto = texto.split("```")[1].split("```")[0].strip()
                return json.loads(texto)
        except Exception as e:
            print(f"[Error {modelo}]: {e}")
            continue
    return {"respuesta_voz": "No pude conectar con el servidor de IA. Revisa tu internet.", "accion_shell": ""}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orden", type=str, default="")
    args = parser.parse_args()

    sano, msg_salud = verificar_salud()
    if not sano:
        panel(f"❄️ {msg_salud}")
        hablar("Alerta de temperatura. Pausando por seguridad.")
        sys.exit(0)

    adb_ok = asegurar_adb()
    if not args.orden.strip():
        panel(f"Listo ({msg_salud} | ADB {'OK' if adb_ok else 'OFF'})")
        return

    orden = args.orden.strip()
    panel(f"🧠 Pensando: {orden[:22]}...")
    res = consultar_ia(orden, adb_ok, msg_salud)

    ed = res.get("editar_archivo", {})
    if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
        editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])

    cmd = res.get("accion_shell", "").strip()
    if cmd and not any(b in cmd for b in ["rm -rf", "mkfs", ":(){"]):
        panel("⚡ Ejecutando...")
        subprocess.getoutput(cmd)

    voz = res.get("respuesta_voz", "Listo.")
    guardar_memoria(orden, voz)
    panel(f"🗣️ {voz[:35]}...")
    hablar(voz)
    panel(f"Listo ({msg_salud} | ADB {'OK' if adb_ok else 'OFF'})")

if __name__ == "__main__":
    main()
PYEOF

echo "🔒 6. Configurando candado anti-atoros en hablar_ahora.sh..."
cat << 'SHEOF' > "$D/hablar_ahora.sh"
#!/data/data/com.termux/files/usr/bin/bash
D="/data/data/com.termux/files/home/agente"
LOCK="$D/bloqueo.lock"

# Si lleva más de 35 segundos bloqueado, forzar limpieza automática
if [ -f "$LOCK" ]; then
    AHORA=$(date +%s)
    CREADO=$(stat -c %Y "$LOCK" 2>/dev/null || echo 0)
    if [ $((AHORA - CREADO)) -lt 35 ]; then
        termux-toast "Rick ya está escuchando o procesando..."
        exit 0
    fi
    pkill -9 -f escuchar_3s.py 2>/dev/null
    termux-microphone-record -q 2>/dev/null
fi

touch "$LOCK"
termux-wake-lock
rm -f "$D/orden_voz.txt"

python3 "$D/escuchar_3s.py" >> "$D/rick.log" 2>&1

if [ -f "$D/orden_voz.txt" ]; then
    ORDEN=$(cat "$D/orden_voz.txt")
    if [ -n "$ORDEN" ]; then
        python3 "$D/cerebro.py" --orden "$ORDEN" >> "$D/rick.log" 2>&1
    fi
fi

rm -f "$LOCK"
SHEOF
chmod +x "$D/hablar_ahora.sh"

# Widget limpio
rm -f ~/.shortcuts/*
ln -sf "$D/hablar_ahora.sh" ~/.shortcuts/Hablar_con_Rick
chmod +x ~/.shortcuts/Hablar_con_Rick

# Iniciar una sola notificación limpia
python3 "$D/cerebro.py"
echo "✅ ¡RICK REPARADO! Solo verás UNA notificación, sin atoros y respondiendo en español."
