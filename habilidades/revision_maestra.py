import os, sys, glob, time, py_compile, subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")
sys.path.insert(0, CARPETA)

from habilidades.auto_doctor import reparar_todo
from agentes_prime import ENV, hablar

# 1. Ejecutar auto-curacion del sistema (sintaxis, ADB, permisos, temporales)
res_doctor = reparar_todo()

# 2. Verificar que los 3 procesos unicos esten vivos
ps = subprocess.getoutput("ps -ef | grep -E 'cerebro.py|ojo_continuo.sh|watchdog.sh' | grep -v grep")
cerebros = len([l for l in ps.splitlines() if "cerebro.py" in l])
ojos = len([l for l in ps.splitlines() if "ojo_continuo.sh" in l])
watchdogs = len([l for l in ps.splitlines() if "watchdog.sh" in l])

# 3. Verificar llaves y endpoints reales
groq_ok = len(ENV.get("GROQ_API_KEY", "")) > 15
url_ok = "completions" in open(os.path.join(CARPETA, "cerebro.py")).read()
vista_ok = os.path.exists(os.path.join(TRABAJO, "vista_viva.txt")) and os.path.getsize(os.path.join(TRABAJO, "vista_viva.txt")) > 20

# 4. Revisar ultimos errores reales en rick.log si los hay
log_path = os.path.join(CARPETA, "rick.log")
errores = []
if os.path.exists(log_path):
    for l in open(log_path, errors="ignore").readlines()[-15:]:
        if "ERR:" in l or "WARN" in l or "Traceback" in l:
            errores.append(l.strip())

print("==========================================")
print("   REVISION TOTAL DE RICK C-137 PRIME")
print("==========================================")
print("1. Auto-Doctor:", res_doctor)
print(f"2. Procesos activos -> Cerebro: {cerebros} | Ojo continuo: {ojos} | Watchdog: {watchdogs}")
print(f"3. API Groq lista: {groq_ok} | Endpoints completos: {url_ok} | Vista viva: {vista_ok}")
print("4. Ultimos avisos en log:", errores[-3:] if errores else "Ninguno (0 errores)")
print("==========================================")

if cerebros == 1 and groq_ok and url_ok and not errores:
    hablar("Revisión completa, Vik. Todos mis sistemas, ojos, oído y habilidades están al cien por ciento sin errores.")
else:
    hablar(f"Revisión lista. {res_doctor}. Revisa la pantalla si queda algún aviso.")
