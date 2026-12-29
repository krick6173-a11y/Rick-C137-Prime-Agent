import os, sys, glob, subprocess

CARPETA = os.path.expanduser("~/agente")
sys.path.insert(0, CARPETA)
from cerebro import pedir_ia
from agentes_prime import hablar

git_log = subprocess.getoutput(f"git -C {CARPETA} log --stat -n 15")
remotos = subprocess.getoutput(f"git -C {CARPETA} remote -v")
archivos = sorted([os.path.relpath(p, CARPETA) for p in glob.glob(os.path.join(CARPETA, "**", "*"), recursive=True) if os.path.isfile(p) and ".git" not in p and "__pycache__" not in p])
progreso = open(os.path.join(CARPETA, "progreso.json"), errors="ignore").read() if os.path.exists(os.path.join(CARPETA, "progreso.json")) else ""
metas = open(os.path.join(CARPETA, "metas_actuales.json"), errors="ignore").read() if os.path.exists(os.path.join(CARPETA, "metas_actuales.json")) else ""

prompt = (
    "Eres Rick C-137 Prime. Vik te pide que te revises desde el inicio, veas tu GitHub/Git, tu progreso, "
    "detectes donde te estas dando vueltas sin avanzar y des la solucion directa.\n\n"
    f"REMOTOS GITHUB:\n{remotos}\n\n"
    f"HISTORIAL GIT:\n{git_log[:2500]}\n\n"
    f"PROGRESO Y METAS:\n{progreso}\n{metas}\n\n"
    f"INVENTARIO ACTUAL ({len(archivos)} archivos):\n" + "\n".join(archivos[:60]) + "\n\n"
    "Responde claro en espanol con 3 puntos:\n"
    "1. DONDE ME ESTOY DANDO VUELTAS (archivos duplicados o fallos repetidos)\n"
    "2. MI PROGRESO REAL Y GITHUB (que tengo construido de valor)\n"
    "3. SOLUCION EXACTA QUE APLICO YA (en 3 pasos concretos)\n"
    "Al final escribe una linea que empiece con VOZ: con un resumen directo de 2 frases para decirselo hablado a Vik."
)

res = pedir_ia([{"role": "user", "content": prompt}])
open(os.path.join(CARPETA, "DIAGNOSTICO_RICK.md"), "w", encoding="utf-8").write(res)
print(res)

for l in res.splitlines():
    if l.strip().startswith("VOZ:"):
        hablar(l.replace("VOZ:", "").strip())
        break
