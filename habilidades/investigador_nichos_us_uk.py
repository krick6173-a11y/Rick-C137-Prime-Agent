import os, json, time, requests

CARPETA = os.path.expanduser("~/agente")
SALIDA_DIR = os.path.join(CARPETA, "proyectos", "monetizacion_a_escala")
os.makedirs(SALIDA_DIR, exist_ok=True)

def investigar_y_generar(nicho="personal finance and AI tools"):
    from googlesearch import search
    resultados = []
    for r in search(f"trending {nicho} USA UK 2026", num_results=5, advanced=True):
        resultados.append(f"- {r.title}: {r.description}")
    
    reporte = os.path.join(SALIDA_DIR, f"nicho_{int(time.time())}.txt")
    with open(reporte, "w", encoding="utf-8") as f:
        f.write(f"NICHO: {nicho}\n\nTENDENCIAS DETECTADAS:\n" + "\n".join(resultados))
    return f"Reporte generado en {reporte}"

if __name__ == "__main__":
    print(investigar_y_generar())
