import os, sys; sys.exit(0) if os.popen("pgrep -f autonomia_rick.py").read().count("\n") > 1 else None
#!/usr/bin/env python3
import os, sys, json, time, subprocess

CARPETA = os.path.expanduser("~/agente")
sys.path.insert(0, CARPETA)
from cerebro import pedir_ia, sh, SYSTEM
from agentes_prime import hablar

METAS_FILE = os.path.join(CARPETA, "trabajo", "metas_activas.txt")
MEM_FILE = os.path.join(CARPETA, "memoria_rick.txt")
LOCK_AUTO = os.path.join(CARPETA, "trabajo", "autonomia.lock")

def salud_apta():
    try:
        out = subprocess.check_output(["termux-battery-status"], text=True, timeout=6)
        bat = json.loads(out)
        nivel = bat.get("percentage", 50)
        temp = bat.get("temperature", 35.0)
        cargando = "CHARGING" in str(bat.get("status", "")).upper()
        if temp >= 39.0:
            return False, f"Temperatura alta ({temp}°C)"
        if not cargando and nivel < 30:
            return False, f"Batería baja ({nivel}%)"
        return True, "OK"
    except Exception:
        return True, "OK"

def ejecutar_ciclo_autonomo():
    if os.path.exists(LOCK_AUTO):
        return
    apta, motivo = salud_apta()
    if not apta:
        print(f"⏸️ Autonomía en pausa: {motivo}")
        return
    if not os.path.exists(METAS_FILE):
        return
    metas = open(METAS_FILE, encoding="utf-8").read().strip()
    metas_reales = [l for l in metas.splitlines() if l.strip() and "Mantener batería" not in l]
    if not metas_reales:
        return

    open(LOCK_AUTO, "w").close()
    try:
        memoria = open(MEM_FILE, encoding="utf-8").read()[-1000:] if os.path.exists(MEM_FILE) else ""
        prompt_auto = (
            f"MODO AUTONOMO ACTIVO EN SEGUNDO PLANO.\n"
            f"METAS PENDIENTES:\n{chr(10).join(metas_reales)}\n"
            f"ULTIMOS AVANCES:\n{memoria}\n"
            f"Ejecuta un paso real, concreto y verificable ahora mismo usando 'cmd' para avanzar en una de las metas. "
            f"Si lograste un resultado importante que Vik deba saber, ponlo en 'respuesta'; si es un avance interno silencioso, deja 'respuesta' vacía."
        )
        bruto = pedir_ia([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt_auto}])
        i, f = bruto.find("{"), bruto.rfind("}") + 1
        plan = json.loads(bruto[i:f])

        for ac in plan.get("acciones", []):
            if ac.get("tipo") == "cmd":
                res = sh(ac.get("valor", ""))
                print(f"🤖 AUTO-EJECUTADO: {res[:200]}")

        avance = plan.get("recordar") or plan.get("respuesta")
        if avance:
            with open(MEM_FILE, "a", encoding="utf-8") as fm:
                fm.write(f"- [AUTO] {avance.strip()}\n")

        if plan.get("respuesta"):
            hablar(plan["respuesta"])
    except Exception as e:
        print(f"Error ciclo autónomo: {e}")
    finally:
        if os.path.exists(LOCK_AUTO):
            os.remove(LOCK_AUTO)

if __name__ == "__main__":
    ejecutar_ciclo_autonomo()
