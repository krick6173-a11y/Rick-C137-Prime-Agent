#!/usr/bin/env python3
import os, sys, subprocess

CARPETA = os.path.expanduser("~/agente")
LOG_BG = os.path.join(CARPETA, "trabajo", "tarea_bg.log")

def lanzar_segundo_plano(comando, etiqueta="Tarea en segundo plano"):
    os.makedirs(os.path.dirname(LOG_BG), exist_ok=True)
    script_wrap = f"""
    ({comando}) > "{LOG_BG}" 2>&1
    python3 -c 'import sys; sys.path.append("{CARPETA}"); from agentes_prime import hablar; hablar("Vik, terminé: {etiqueta}.")'
    """
    subprocess.Popen(["bash", "-c", script_wrap], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return f"Lanzado en segundo plano: {etiqueta}"

if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(lanzar_segundo_plano(" ".join(sys.argv[1:])))
