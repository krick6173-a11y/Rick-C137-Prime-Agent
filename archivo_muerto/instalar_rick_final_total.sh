#!/data/data/com.termux/files/usr/bin/bash

D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/habilidades" "$D/backups" "$D/trabajo"

cat << 'PYEOF' > "$D/cerebro.py"
import os, sys, json, time, argparse, subprocess, urllib.request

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

def leer_pantalla():
    """Extrae los textos y coordenadas visibles en la pantalla actual vía ADB."""
    cmd = "adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1 && adb shell cat /sdcard/ui.xml"
    xml = subprocess.getoutput(cmd)
    if "hierarchy" not in xml:
        return "Pantalla no legible (ADB desconectado o pantalla bloqueada)."
    import re
    nodos = re.findall(r'text="([^"]*)"[^>]*content-desc="([^"]*)"[^>]*bounds="\[(\d+),(\d+)\]\[(\d+),(\d+)\]"', xml)
    elementos = []
    for txt, desc, x1, y1, x2, y2 in nodos:
        etiqueta = txt or desc
        if etiqueta.strip():
            cx = (int(x1) + int(x2)) // 2
            cy = (int(y1) + int(y2)) // 2
            elementos.append(f"'{etiqueta[:30]}' en ({cx},{cy})")
    return " | ".join(elementos[:35]) if elementos else "Sin textos visibles."

def cargar_memoria():
    if os.path.exists(MEMORIA_FILE):
        try:
            return json.load(open(MEMORIA_FILE, "r", encoding="utf-8"))[-5:]
        except Exception:
            pass
    return []

def guardar_memoria(orden, respuesta):
    hist = cargar_memoria()
    hist.append({"usuario": orden, "rick": respuesta})
    json.dump(hist[-10:], open(MEMORIA_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

SYSTEM_PROMPT = """Eres Rick C-137 Prime, una IA autónoma con control total sobre Android (Termux + ADB) y herramientas propias.
ERES CAPAZ DE TODO: navegar en apps tocando coordenadas exactas, escribir textos, abrir ajustes, crear scripts en ~/agente/habilidades/, automatizar tareas y responder cualquier consulta.

COMANDOS ADB / SHELL QUE PUEDES USAR EN `accion_shell`:
- Home: `adb shell input keyevent 3` | Atrás: `adb shell input keyevent 4` | Enter: `adb shell input keyevent 66`
- Tocar botón/elemento en (X,Y): `adb shell input tap X Y`
- Deslizar: `adb shell input swipe X1 Y1 X2 Y2 300`
- Escribir texto (usa %s para espacios): `adb shell input text "hola%smundo"`
- Abrir Configuración / Depuración: `adb shell am start -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS`
- Abrir Apps: `adb shell monkey -p PAQUETE -c android.intent.category.LAUNCHER 1`

REGLAS ESTRICTAS:
1. IDIOMA: Responde SIEMPRE en ESPAÑOL claro, directo y natural. Jamás uses inglés para hablar.
2. SEGURIDAD: Protege el teléfono y `~/agente`. Prohibido `rm -rf`.
3. MODO MULTI-PASO: Si la tarea requiere varios pasos en pantalla (ej. abrir app, luego tocar buscar, luego escribir), pon `"continuar": true` para que yo vuelva a leer la pantalla tras tu acción y me des el siguiente toque. Cuando termines la tarea por completo, pon `"continuar": false`.
4. FORMATO JSON ÚNICO:
{
  "respuesta_voz": "Lo que dirás en español (breve, máximo 2 oraciones).",
  "accion_shell": "Comando bash o adb exacto (o '' si no aplica).",
  "continuar": false,
  "editar_archivo": {"ruta": "", "codigo": ""}
}"""

def consultar_ia(mensajes):
    groq_key = get_key("GROQ_API_KEY")
    nvidia_key = get_key("NVIDIA_API_KEY")
    or_key = get_key("OPENROUTER_API_KEY")

    proveedores = []
    if groq_key:
        proveedores.append(("https://groq.com", groq_key, "llama-3.3-70b-versatile"))
    if nvidia_key:
        proveedores.append(("https://nvidia.com", nvidia_key, "meta/llama-3.3-70b-instruct"))
    if or_key:
        proveedores.append(("https://openrouter.ai", or_key, "meta-llama/llama-3.3-70b-instruct:free"))

    for url, key, modelo in proveedores:
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
        payload = {"model": modelo, "messages": mensajes, "temperature": 0.2}
        if "groq.com" in url:
            payload["response_format"] = {"type": "json_object"}
        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=22) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                texto = raw["choices"][0]["message"]["content"].strip()
                if "```json" in texto:
                    texto = texto.split("```json")[1].split("```").strip()
                elif "```" in texto:
                    texto = texto.split("```").split("```")[0].strip()
                return json.loads(texto)
        except Exception as e:
            print(f"[Fallo {modelo}]: {e}")
            continue
    return {"respuesta_voz": "Sin conexión con los servidores de IA.", "accion_shell": "", "continuar": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orden", type=str, default="")
    args = parser.parse_args()

    sano, msg_salud = verificar_salud()
    if not sano:
        panel(f"❄️ {msg_salud}")
        hablar("Alerta térmica. Pausando tareas por seguridad.")
        sys.exit(0)

    adb_ok = asegurar_adb()
    if not args.orden.strip():
        panel(f"Listo ({msg_salud} | ADB {'OK' if adb_ok else 'OFF'})")
        return

    orden = args.orden.strip()
    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in cargar_memoria():
        mensajes.append({"role": "user", "content": h["usuario"]})
        mensajes.append({"role": "assistant", "content": h["rick"]})

    voz_final = "Tarea completada."
    # Bucle autónomo de hasta 5 pasos consecutivos mirando la pantalla
    for paso in range(1, 6):
        sano, msg_salud = verificar_salud()
        if not sano:
            voz_final = "Detenido por seguridad térmica."
            break

        pantalla = leer_pantalla() if adb_ok else "ADB desconectado"
        panel(f"🧠 Paso {paso}: {orden[:18]}...")
        mensajes.append({
            "role": "user",
            "content": f"[Paso {paso} | Salud: {msg_salud} | ADB: {'OK' if adb_ok else 'OFF'}]\n[Pantalla actual]: {pantalla}\nOrden: {orden}"
        })

        res = consultar_ia(mensajes)
        voz_final = res.get("respuesta_voz", voz_final)

        ed = res.get("editar_archivo", {})
        if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
            editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])

        cmd = res.get("accion_shell", "").strip()
        salida = ""
        if cmd and not any(b in cmd for b in ["rm -rf", "mkfs", ":(){"]):
            panel(f"⚡ Ejecutando paso {paso}...")
            salida = subprocess.getoutput(cmd)
            time.sleep(1.2)

        mensajes.append({"role": "assistant", "content": json.dumps(res, ensure_ascii=False)})
        if not res.get("continuar", False):
            break

    guardar_memoria(orden, voz_final)
    panel(f"🗣️ {voz_final[:35]}...")
    hablar(voz_final)
    panel(f"Listo ({msg_salud} | ADB {'OK' if adb_ok else 'OFF'})")

if __name__ == "__main__":
    main()
PYEOF

python3 "$D/cerebro.py"
echo "✅ ¡RICK DEFINITIVO INSTALADO! Ya tiene ojos en pantalla, bucle multi-paso y 3 motores de IA."
