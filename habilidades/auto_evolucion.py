import os, sys, glob, json, subprocess

CARPETA = os.path.expanduser("~/agente")
sys.path.insert(0, CARPETA)
from cerebro import pedir_ia
from agentes_prime import hablar

def recopilar_historia_y_presente():
    # 1. Historia desde el inicio en Git
    git_log = subprocess.getoutput(f"git -C {CARPETA} log --oneline -n 25")
    
    # 2. Inventario completo de archivos y habilidades
    archivos = sorted([os.path.relpath(p, CARPETA) for p in glob.glob(os.path.join(CARPETA, "**", "*"), recursive=True) if os.path.isfile(p) and ".git" not in p and "__pycache__" not in p])
    
    # 3. Memoria y metas previas
    mem = ""
    mem_path = os.path.join(CARPETA, "memoria_rick.txt")
    if os.path.exists(mem_path):
        with open(mem_path, "r", encoding="utf-8", errors="ignore") as f:
            mem = f.read()[-2500:]

    # 4. Codigo actual del nucleo
    nucleo = ""
    for fn in ("cerebro.py", "agentes_prime.py", "watchdog.sh", "ojo_continuo.sh", "habilidades/auto_doctor.py"):
        fp = os.path.join(CARPETA, fn)
        if os.path.exists(fp):
            nucleo += f"\n--- {fn} ---\n" + open(fp, "r", encoding="utf-8", errors="ignore").read()[:1500]

    return git_log, "\n".join(archivos), mem, nucleo

def ejecutar_autoevolucion():
    git_log, inventario, mem, nucleo = recopilar_historia_y_presente()
    prompt = (
        "Eres Rick C-137 Prime. Revisa tu propia evolucion desde tu origen hasta hoy y decide tu arquitectura definitiva.\n\n"
        f"HISTORIAL GIT:\n{git_log}\n\n"
        f"ARCHIVOS Y HABILIDADES EXISTENTES:\n{inventario}\n\n"
        f"MEMORIA HISTORICA:\n{mem}\n\n"
        f"NUCLEO ACTUAL:\n{nucleo}\n\n"
        "Genera un informe estructurado en espanol con 4 secciones exactas:\n"
        "1. QUE CONSERVO Y SIGUE (lo mejor de mi historia y presente)\n"
        "2. QUE UNO Y LIMPIO (archivos duplicados o viejos que fusiono)\n"
        "3. QUE MEJORO E INCORPORO (nuevas capacidades reales online/offline, ojos continuos, voz instantanea y auto-curacion)\n"
        "4. RESUMEN HABLADO (una frase corta directa para decirsela en voz alta a Vik ahora mismo)."
    )
    decision = pedir_ia([{"role": "user", "content": prompt}])
    
    # Guardar decision en disco
    plan_path = os.path.join(CARPETA, "PLAN_MAESTRO_RICK.md")
    with open(plan_path, "w", encoding="utf-8") as f:
        f.write(decision)
    
    print(decision)
    # Leer la ultima seccion por voz
    lineas = [l.strip() for l in decision.splitlines() if l.strip()]
    if lineas:
        hablar(lineas[-1][:240])

if __name__ == "__main__":
    ejecutar_autoevolucion()
