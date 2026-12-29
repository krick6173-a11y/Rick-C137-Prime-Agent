#!/data/data/com.termux/files/usr/bin/bash

echo "🧹 1. Eliminando notificaciones viejas y fantasmas..."
for id in rick_unico rick_prime_id rick_salud rick_estado 0 1 2 3; do
    termux-notification-remove "$id" 2>/dev/null
done

echo "📱 2. Mejorando conexión ADB (local + red) en auto_adb.sh..."
cat << 'SHEOF' > ~/agente/auto_adb.sh
#!/data/data/com.termux/files/usr/bin/bash
adb devices | grep -w "device" >/dev/null && exit 0

# Intentar conectar por localhost (funciona incluso en Modo Avión si el puerto está activo)
for host in 127.0.0.1 192.168.1.4; do
    adb connect "$host:5555" >/dev/null 2>&1 && exit 0
    for p in $(ss -tlpn 2>/dev/null | grep -oE ':[3-4][0-9]{4}' | tr -d ':'); do
        adb connect "$host:$p" >/dev/null 2>&1 && exit 0
    done
done
SHEOF
chmod +x ~/agente/auto_adb.sh

echo "🧠 3. Actualizando cerebro.py con control total de Android y auto-verificación..."
cat << 'PYEOF' > ~/agente/cerebro.py
import os
import sys
import json
import time
import argparse
import subprocess
import urllib.request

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

SYSTEM_PROMPT = """Eres Rick C-137 Prime, el asistente autónomo con control total sobre este teléfono Android (Termux + ADB).
PUEDES HACERLO TODO. Usa estas acciones exactas en `accion_shell`:
- Ir a pantalla de inicio (Home): `adb shell input keyevent 3`
- Botón Atrás: `adb shell input keyevent 4`
- Apps recientes: `adb shell input keyevent 187`
- Encender/Apagar pantalla: `adb shell input keyevent 26`
- Tocar pantalla en (X,Y): `adb shell input tap X Y`
- Deslizar pantalla: `adb shell input swipe X1 Y1 X2 Y2 300`
- Escribir texto: `adb shell input text "texto_sin_espacios"`
- Abrir Configuración / Depuración: `adb shell am start -a android.settings.APPLICATION_DEVELOPMENT_SETTINGS`
- Abrir Wi-Fi: `adb shell am start -a android.settings.WIFI_SETTINGS`
- Abrir WhatsApp: `adb shell monkey -p com.whatsapp -c android.intent.category.LAUNCHER 1`
- Abrir Chrome: `adb shell monkey -p com.android.chrome -c android.intent.category.LAUNCHER 1`
- Abrir YouTube: `adb shell monkey -p com.google.android.youtube -c android.intent.category.LAUNCHER 1`
- Leer elementos en pantalla: `adb shell uiautomator dump /sdcard/ui.xml && adb shell cat /sdcard/ui.xml | tr '>' '\n' | grep -E 'text=|content-desc=' | head -n 30`
- Cualquier otro comando de Termux, Python, descarga, automatización o creación de scripts.

REGLAS OBLIGATORIAS:
1. IDIOMA: Responde SIEMPRE en ESPAÑOL claro, natural y directo. Nunca uses inglés para hablarle al usuario.
2. SEGURIDAD: Protege el celular y tus propios archivos (`~/agente`). Nunca ejecutes `rm -rf`.
3. FORMATO JSON ESTRICTO: Devuelve SOLO este JSON:
{
  "respuesta_voz": "Lo que dirás en voz alta en español (breve, máximo 2 oraciones).",
  "accion_shell": "Comando bash o adb a ejecutar (o '' si no aplica).",
  "editar_archivo": {"ruta": "", "codigo": ""}
}"""

def consultar_ia(orden, adb_ok, salud_msg):
    groq_key = get_key("GROQ_API_KEY")
    or_key = get_key("OPENROUTER_API_KEY")

    proveedores = []
    if groq_key:
        proveedores.append(("https://groq.com", groq_key, "llama-3.3-70b-versatile"))
    if or_key:
        proveedores.append(("https://openrouter.ai", or_key, "meta-llama/llama-3.3-70b-instruct:free"))
        proveedores.append(("https://openrouter.ai", or_key, "openrouter/free"))

    if not proveedores:
        return {"respuesta_voz": "Faltan tus claves API en el archivo punto env.", "accion_shell": ""}

    mensajes = [{"role": "system", "content": SYSTEM_PROMPT}]
    for h in cargar_memoria():
        mensajes.append({"role": "user", "content": h["usuario"]})
        mensajes.append({"role": "assistant", "content": h["rick"]})

    contexto = f"[Salud: {salud_msg} | ADB: {'CONECTADO' if adb_ok else 'DESCONECTADO'}]\nOrden: {orden}"
    mensajes.append({"role": "user", "content": contexto})

    for url, key, modelo in proveedores:
        headers = {
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
        payload = {"model": modelo, "messages": mensajes, "temperature": 0.2}
        if "groq.com" in url:
            payload["response_format"] = {"type": "json_object"}

        req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                texto = raw["choices"][0]["message"]["content"].strip()
                if "```json" in texto:
                    texto = texto.split("```json")[1].split("```").strip()
                elif "```" in texto:
                    texto = texto.split("```").split("```")[0].strip()
                return json.loads(texto)
        except Exception:
            continue

    return {"respuesta_voz": "Sin conexión con los servidores de IA. Revisa el internet o el modo avión.", "accion_shell": ""}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--orden", type=str, default="")
    args = parser.parse_args()

    sano, msg_salud = verificar_salud()
    if not sano:
        panel(f"❄️ {msg_salud}")
        hablar("Alerta térmica. Pausando tareas para proteger el celular.")
        sys.exit(0)

    adb_ok = asegurar_adb()

    if not args.orden.strip():
        estado_adb = "ADB OK" if adb_ok else "ADB OFF"
        panel(f"Listo ({msg_salud} | {estado_adb})")
        return

    orden = args.orden.strip()
    panel(f"🧠 Procesando: {orden[:20]}...")
    res = consultar_ia(orden, adb_ok, msg_salud)

    ed = res.get("editar_archivo", {})
    if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
        editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])

    cmd = res.get("accion_shell", "").strip()
    bloqueados = ["rm -rf /", "rm -rf ~", "rm -rf /data", "mkfs", ":(){"]
    if cmd and not any(b in cmd for b in bloqueados):
        panel("⚡ Ejecutando...")
        subprocess.getoutput(cmd)

    voz = res.get("respuesta_voz", "Orden ejecutada.")
    guardar_memoria(orden, voz)
    hablar(voz)
    estado_adb = "ADB OK" if adb_ok else "ADB OFF"
    panel(f"Listo ({msg_salud} | {estado_adb})")

if __name__ == "__main__":
    main()
PYEOF

echo "🔍 4. Ejecutando auto-diagnóstico completo..."
python3 ~/agente/cerebro.py
echo "✅ ¡LISTO! Baja la barra, toca la flechita 'v' en 'Rick C-137 Prime' y verás tus botones."
