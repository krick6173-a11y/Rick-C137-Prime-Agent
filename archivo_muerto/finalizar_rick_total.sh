#!/data/data/com.termux/files/usr/bin/bash

echo "🛑 1. Limpiando procesos y notificaciones viejas..."
pkill -f cerebro.py 2>/dev/null
pkill -f escuchar_3s.py 2>/dev/null
termux-notification-remove rick_unico 2>/dev/null
termux-notification-remove rick_prime_id 2>/dev/null

mkdir -p ~/agente/backups ~/agente/trabajo ~/.shortcuts

echo "🧠 2. Instalando cerebro.py omnipotente, blindado y en Español..."
cat << 'PYEOF' > ~/agente/cerebro.py
import os
import sys
import json
import time
import argparse
import subprocess
import urllib.request
import urllib.error

D = os.path.expanduser("~/agente")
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
    out = subprocess.getoutput("adb devices")
    for line in out.splitlines():
        if "\tdevice" in line:
            return True
    return False

def cargar_memoria():
    if os.path.exists(MEMORIA_FILE):
        try:
            with open(MEMORIA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)[-6:]
        except Exception:
            pass
    return []

def guardar_memoria(orden, respuesta):
    hist = cargar_memoria()
    hist.append({"usuario": orden, "rick": respuesta})
    with open(MEMORIA_FILE, "w", encoding="utf-8") as f:
        json.dump(hist[-10:], f, ensure_ascii=False, indent=2)

SYSTEM_PROMPT = """Eres Rick C-137 Prime, una inteligencia autónoma total integrada en Android (Termux + ADB).
CAPACIDADES REALES QUE TIENES:
- Controlar toda la pantalla del celular por ADB: tocar (`adb shell input tap X Y`), deslizar (`adb shell input swipe X1 Y1 X2 Y2`), escribir (`adb shell input text "texto"`), botones (`adb shell input keyevent 3` Home, `4` Atrás, `26` Encender/Apagar), abrir apps (`adb shell monkey -p paquete -c android.intent.category.LAUNCHER 1`).
- Leer lo que hay en pantalla (`adb shell uiautomator dump /sdcard/ui.xml && adb shell cat /sdcard/ui.xml`).
- Ejecutar cualquier comando Linux/Python/Termux, crear scripts, automatizar tareas y auto-mejorar tu propio código de forma segura.

REGLAS OBLIGATORIAS:
1. IDIOMA: Responde SIEMPRE en ESPAÑOL claro, directo y natural. Jamás respondas en inglés.
2. SEGURIDAD DEL CELULAR Y PROPIA: Prohibido borrar carpetas del sistema o de `~/agente` (`rm -rf`), formatear o reiniciar sin confirmación explícita.
3. FORMATO DE RESPUESTA: Devuelve ÚNICAMENTE un objeto JSON válido con estas claves:
{
  "respuesta_voz": "Lo que dirás en voz alta en español (conciso, máximo 2 oraciones).",
  "accion_shell": "Comando bash o adb exacto a ejecutar (o vacío '' si es solo conversación).",
  "editar_archivo": {"ruta": "", "codigo": ""}
}"""

def consultar_ia(orden, adb_ok, salud_msg):
    groq_key = get_key("GROQ_API_KEY")
    or_key = get_key("OPENROUTER_API_KEY")

    proveedores = []
    if groq_key:
        proveedores.append(("https://api.groq.com/openai/v1/chat/completions", groq_key, "llama-3.3-70b-versatile"))
    if or_key:
        proveedores.append(("https://openrouter.ai/api/v1/chat/completions", or_key, "meta-llama/llama-3.3-70b-instruct:free"))
        proveedores.append(("https://openrouter.ai/api/v1/chat/completions", or_key, "openrouter/free"))

    if not proveedores:
        return {"respuesta_voz": "No encontré claves API en el archivo punto env.", "accion_shell": ""}

    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in cargar_memoria():
        mensajes.append({"role": "user", "content": h["usuario"]})
        mensajes.append({"role": "assistant", "content": h["rick"]})

    contexto = f"[Estado Celular: {salud_msg} | ADB Conectado: {'SÍ' if adb_ok else 'NO'}]\nOrden del usuario: {orden}"
    mensajes.append({"role": "user", "content": contexto})

    for url, key, modelo in proveedores:
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
        payload = {
            "model": modelo,
            "messages": mensajes,
            "temperature": 0.3
        }
        if "groq.com" in url:
            payload["response_format"] = {"type": "json_object"}

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                texto = raw["choices"][0]["message"]["content"].strip()
                if "```json" in texto:
                    texto = texto.split("```json")[1].split("```")[0].strip()
                elif "```" in texto:
                    texto = texto.split("```")[1].split("```")[0].strip()
                return json.loads(texto)
        except Exception as e:
            print(f"[Fallo {modelo}]: {e}")
            continue

    return {"respuesta_voz": "Todos los servidores de inteligencia fallaron. Revisa tu conexión a internet.", "accion_shell": ""}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orden", type=str, default="")
    args = parser.parse_args()

    # 1. Protección térmica y de batería
    sano, msg_salud = verificar_salud()
    if not sano:
        panel(f"❄️ {msg_salud}")
        hablar("Alerta de temperatura. Pausando tareas para proteger el celular.")
        sys.exit(0)

    if not args.orden.strip():
        panel(f"Activo ({msg_salud})")
        return

    orden = args.orden.strip()
    panel(f"🧠 Pensando: {orden[:22]}...")
    adb_ok = asegurar_adb()

    res = consultar_ia(orden, adb_ok, msg_salud)

    # 2. Auto-edición segura con respaldo y prueba de sintaxis
    ed = res.get("editar_archivo", {})
    if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
        ok, msg_ed = editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])
        print(f"[AUTO-EDICIÓN]: {msg_ed}")

    # 3. Ejecución de acciones en el teléfono (ADB / Termux)
    cmd = res.get("accion_shell", "").strip()
    bloqueados = ["rm -rf /", "rm -rf ~", "rm -rf /data", "mkfs", ":(){"]
    if cmd and not any(b in cmd for b in bloqueados):
        panel("⚡ Ejecutando acción...")
        salida = subprocess.getoutput(cmd)
        print(f"[CMD]: {cmd}\n[OUT]: {salida[:300]}")

    # 4. Guardar memoria y responder por voz en Español
    voz = res.get("respuesta_voz", "Listo.")
    guardar_memoria(orden, voz)
    hablar(voz)
    panel(f"Listo ({msg_salud})")

if __name__ == "__main__":
    main()
PYEOF

echo "🎙️ 3. Conectando botón HABLAR con oído Whisper en Español (escuchar_3s.py)..."
cat << 'SHEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
D="/data/data/com.termux/files/home/agente"
rm -f "$D/orden_voz.txt"

python3 "$D/escuchar_3s.py" >> "$D/rick.log" 2>&1

if [ -f "$D/orden_voz.txt" ]; then
    ORDEN=$(cat "$D/orden_voz.txt")
    if [ -n "$ORDEN" ]; then
        python3 "$D/cerebro.py" --orden "$ORDEN" >> "$D/rick.log" 2>&1 &
    fi
else
    bash "$D/actualizar_panel.sh" "Listo y Protegido"
fi
SHEOF
chmod +x ~/agente/hablar_ahora.sh

echo "📲 4. Actualizando notificación única con botones HABLAR y ENFRIANDO..."
cat << 'SHEOF' > ~/agente/actualizar_panel.sh
#!/data/data/com.termux/files/usr/bin/bash
ESTADO=${1:-"Activo y Protegido"}
BTN_HABLAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/hablar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"
BTN_ENFRIAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/enfriar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"

termux-notification \
  --id "rick_prime_id" \
  --title "🧪 Rick C-137 Prime" \
  --content "$ESTADO" \
  --ongoing \
  --priority high \
  --button1 "🎙️ HABLAR" \
  --button1-action "$BTN_HABLAR" \
  --button2 "❄️ ENFRIANDO" \
  --button2-action "$BTN_ENFRIAR"
SHEOF
chmod +x ~/agente/actualizar_panel.sh

# Asegurar que escuchar_3s.py use el mismo panel y botones al grabar
sed -i 's/--id", "rick_unico"/--id", "rick_prime_id"/g' ~/agente/escuchar_3s.py

# Widget limpio en pantalla de inicio
rm -f ~/.shortcuts/*
ln -sf ~/agente/hablar_ahora.sh ~/.shortcuts/Hablar_con_Rick
chmod +x ~/.shortcuts/Hablar_con_Rick

# Limpiar archivos basura sueltos en home para evitar confusiones
mkdir -p ~/agente/respaldo_scripts_viejos
mv ~/cerebro_antes_paso8.py ~/verificar_meta.sh ~/diagnostico_fallas.sh ~/auditoria_rick.sh ~/revision_total.sh ~/agente/respaldo_scripts_viejos/ 2>/dev/null

bash ~/agente/actualizar_panel.sh "Listo y Protegido (Español)"
echo "✅ ¡TODO LISTO! Toca el botón HABLAR en tu notificación y háblale a Rick."
