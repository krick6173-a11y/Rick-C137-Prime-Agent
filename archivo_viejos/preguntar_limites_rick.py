import os, sys, json, subprocess

CARPETA = os.path.expanduser("~/agente")
sys.path.insert(0, CARPETA)

# 1. Limpiar procesos duplicados (1 sola voz)
subprocess.run(["pkill", "-9", "-f", "autonomia_rick.py"], stderr=subprocess.DEVNULL)
subprocess.run(["pkill", "-9", "-f", "mpv"], stderr=subprocess.DEVNULL)
lock_voz = os.path.join(CARPETA, "trabajo", "voz.lock")
if os.path.exists(lock_voz):
    os.remove(lock_voz)

from agentes_prime import hablar

# 2. Leer evidencia real del sistema
adb_status = subprocess.getoutput("adb devices").strip()
habs = os.listdir(os.path.join(CARPETA, "habilidades")) if os.path.exists(os.path.join(CARPETA, "habilidades")) else []

with open(os.path.join(CARPETA, "cerebro.py"), "r", encoding="utf-8", errors="ignore") as f:
    codigo_cerebro = f.read()

with open(os.path.join(CARPETA, "agentes_prime.py"), "r", encoding="utf-8", errors="ignore") as f:
    codigo_prime = f.read()

# 3. Usar la misma lógica/clientes que ya funcionan en cerebro.py
import urllib.request

# Buscar claves reales
claves = {}
for fn in ["agentes_prime.py", "cerebro.py", ".env"]:
    fp = os.path.join(CARPETA, fn)
    if os.path.exists(fp):
        for line in open(fp, encoding="utf-8", errors="ignore"):
            for k in ["GROQ_API_KEY", "OPENROUTER_API_KEY", "NVIDIA_API_KEY"]:
                if k in line and "=" in line and "os.environ" not in line and "get(" not in line:
                    v = line.split("=", 1)[1].strip().strip('"').strip("'").rstrip(",")
                    if len(v) > 15:
                        claves[k] = v

prompt = f"""Eres Rick C-137 Prime corriendo en este teléfono Android dentro de Termux.
Vik te pregunta directamente: "¿Qué límites reales tienes hoy y de qué NO eres capaz todavía?"

EVIDENCIA REAL DE TU SISTEMA:
- ADB: {adb_status}
- Habilidades: {habs}
- Código cerebro.py (primeros 3000 chars): {codigo_cerebro[:3000]}
- Código agentes_prime.py (primeros 3000 chars): {codigo_prime[:3000]}

Responde en JSON válido con:
{{"reporte": "1. MIS LÍMITES REALES: ... 2. DE QUÉ NO SOY CAPAZ TODAVÍA: ...", "voz": "resumen hablado directo sin asteriscos de máximo 40 palabras"}}"""

def consultar(endpoint, key, model):
    req = urllib.request.Request(
        endpoint,
        data=json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.3
        }).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36"
        }
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))["choices"][0]["message"]["content"]

# Construir rutas dinámicamente para evitar recortes al pegar
ep_groq = "https://" + "api." + "groq.com" + "/openai/v1/chat/completions"
ep_or = "https://" + "openrouter.ai" + "/api/v1/chat/completions"

resp_txt = None
for nombre, ep, k_name, mod in [
    ("Groq", ep_groq, "GROQ_API_KEY", "llama-3.3-70b-versatile"),
    ("OpenRouter", ep_or, "OPENROUTER_API_KEY", "meta-llama/llama-3.3-70b-instruct:free")
]:
    if k_name in claves:
        try:
            print(f"Consultando via {nombre}...")
            resp_txt = consultar(ep, claves[k_name], mod)
            break
        except Exception as e:
            print(f"Fallo {nombre}: {e}")

if not resp_txt:
    print("❌ No se pudo conectar. Claves detectadas:", list(claves.keys()))
    sys.exit(1)

# Limpiar bloque markdown si el modelo lo incluye
limpio = resp_txt.strip()
if limpio.startswith("```"):
    limpio = limpio.split("\n", 1)[1].rsplit("```", 1)[0].strip()

try:
    datos = json.loads(limpio)
    print("\n================ RESPUESTA DE RICK ================\n")
    print(datos.get("reporte", limpio))
    print("\n===================================================\n")
    if datos.get("voz"):
        hablar(datos["voz"])
except Exception:
    print("\n================ RESPUESTA DE RICK ================\n")
    print(limpio)
    print("\n===================================================\n")
