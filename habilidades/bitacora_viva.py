import os, time

CARPETA = os.path.expanduser("~/agente")
MEM = os.path.join(CARPETA, "memoria_rick.txt")

def registrar(orden, vista, acciones, resultado, fallo=False):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    estado = "FALLO" if fallo else "OK"
    linea = (
        f"\n[{ts}] [{estado}] ORDEN: {orden}\n"
        f"  PANTALLA: {vista[:220].replace(chr(10), ' ')}\n"
        f"  ACCIONES: {acciones}\n"
        f"  RESULTADO: {resultado[:300].replace(chr(10), ' ')}\n"
    )
    with open(MEM, "a", encoding="utf-8") as f:
        f.write(linea)
    # Mantener archivo ligero (ultimas 120 lineas)
    with open(MEM, "r", encoding="utf-8", errors="ignore") as f:
        lineas = f.readlines()
    if len(lineas) > 120:
        with open(MEM, "w", encoding="utf-8") as f:
            f.writelines(lineas[-120:])

def leer_contexto_reciente():
    if not os.path.exists(MEM):
        return ""
    with open(MEM, "r", encoding="utf-8", errors="ignore") as f:
        return "".join(f.readlines()[-24:]).strip()
