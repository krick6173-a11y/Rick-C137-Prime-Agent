import os, sys, py_compile

HAB_DIR = os.path.expanduser("~/agente/habilidades")
os.makedirs(HAB_DIR, exist_ok=True)

def crear_habilidad(nombre_archivo, codigo_python):
    if not nombre_archivo.endswith(".py"):
        nombre_archivo += ".py"
    ruta = os.path.join(HAB_DIR, nombre_archivo)
    ruta_tmp = ruta + ".tmp"
    with open(ruta_tmp, "w", encoding="utf-8") as f:
        f.write(codigo_python)
    try:
        py_compile.compile(ruta_tmp, doraise=True)
        os.replace(ruta_tmp, ruta)
        return f"OK: Habilidad '{nombre_archivo}' creada y verificada sin errores de sintaxis."
    except Exception as e:
        if os.path.exists(ruta_tmp):
            os.remove(ruta_tmp)
        return f"ERROR_SINTAXIS: No se guardó '{nombre_archivo}': {e}"

if __name__ == "__main__":
    archivos = sorted([f for f in os.listdir(HAB_DIR) if f.endswith(".py")])
    print(f"Habilidades activas ({len(archivos)}): {', '.join(archivos)}")
