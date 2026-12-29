import os
import subprocess
import re

BASE_DIR = os.path.expanduser("~/agente")
CEREBRO_PATH = os.path.join(BASE_DIR, "cerebro.py")
HABILIDADES_DIR = os.path.join(BASE_DIR, "habilidades")

def check_process(name):
    try:
        out = subprocess.check_output(["pgrep", "-af", name], text=True)
        return True, out.strip()
    except subprocess.CalledProcessError:
        return False, None

def check_adb():
    try:
        out = subprocess.check_output(["adb", "devices"], text=True, stderr=subprocess.DEVNULL)
        lines = [l for l in out.splitlines() if "\tdevice" in l]
        return len(lines) > 0, out.strip()
    except Exception:
        return False, "ADB no instalado o sin respuesta"

print("="*45)
print("🤖 RADIOGRAFÍA COMPLETA DE RICK EN TERMUX")
print("="*45)

# 1. Estructura de archivos
print("\n📁 1. ARCHIVOS Y COMPONENTES:")
if not os.path.exists(BASE_DIR):
    print(f"❌ No se encontró la carpeta {BASE_DIR}")
else:
    for root, dirs, files in os.walk(BASE_DIR):
        level = root.replace(BASE_DIR, '').count(os.sep)
        indent = '  ' * level
        print(f"{indent}📂 {os.path.basename(root)}/")
        for f in files:
            size = os.path.getsize(os.path.join(root, f))
            print(f"{indent}  📄 {f} ({size} bytes)")

# 2. Estado de ejecución y conexiones
print("\n⚡ 2. ESTADO ACTUAL Y CONEXIONES:")
adb_ok, adb_msg = check_adb()
print(f"• Control ADB (Pantalla/Toques): {'✅ CONECTADO' if adb_ok else '❌ DESCONECTADO'}")

for proc in ["cerebro.py", "watchdog.sh", "rick-start.sh"]:
    running, _ = check_process(proc)
    print(f"• Proceso {proc}: {'🟢 ACTIVO' if running else '⚪ DETENIDO'}")

# 3. Análisis de capacidades en cerebro.py
print("\n🧠 3. CAPACIDADES DETECTADAS EN CEREBRO.PY:")
capacidades = {
    "Modelos IA / APIs (OpenRouter, Qwen, etc.)": [r"openrouter", r"openai", r"dashscope", r"requests\.post", r"api_key"],
    "Visión de Pantalla (UI / Capturas / OCR)": [r"uiautomator", r"screencap", r"tesseract", r"dump", r"xml"],
    "Control Físico (Taps, Swipes, Texto)": [r"input tap", r"input swipe", r"input text", r"keyevent"],
    "Memoria Persistente (Historial/JSON/DB)": [r"json\.dump", r"sqlite", r"memoria", r"history", r"\.json"],
    "Voz y Audio (TTS / Notificaciones)": [r"termux-tts", r"edge-tts", r"termux-notification", r"espeak"],
    "Autocorrección / Detección de cambios": [r"hash", r"diff", r"retry", r"except", r"fallback"]
}

if os.path.exists(CEREBRO_PATH):
    with open(CEREBRO_PATH, "r", encoding="utf-8", errors="ignore") as f:
        code = f.read().lower()
    
    for cap, patterns in capacidades.items():
        found = any(re.search(p, code) for p in patterns)
        print(f"  {'✅' if found else '❌'} {cap}")
        
    # Extraer funciones definidas
    funcs = re.findall(r"def\s+([a-zA-Z0-9_]+)\s*\(", code)
    print(f"\n⚙️ Funciones programadas en cerebro.py ({len(funcs)}):")
    print("  " + (", ".join(funcs) if funcs else "Ninguna función detectada"))
else:
    print("❌ No se encontró cerebro.py para analizar.")

# 4. Habilidades modulares
print("\n🛠️ 4. HABILIDADES MODULARES (~/agente/habilidades):")
if os.path.exists(HABILIDADES_DIR):
    skills = [f for f in os.listdir(HABILIDADES_DIR) if f.endswith(".py")]
    if skills:
        for s in skills:
            print(f"  🔹 {s}")
    else:
        print("  ⚠️ Carpeta vacía (sin módulos extra).")
else:
    print("  ❌ Carpeta de habilidades no creada.")

print("\n" + "="*45)
print("📋 Copia todo este resultado y pégalo en el chat")
print("="*45)
