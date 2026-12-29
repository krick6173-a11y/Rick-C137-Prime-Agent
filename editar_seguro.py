import os, shutil, py_compile, datetime

def guardar_con_proteccion(ruta_destino, nuevo_codigo):
    if os.path.exists(ruta_destino):
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = os.path.basename(ruta_destino)
        shutil.copy2(ruta_destino, f"{os.path.expanduser('~/agente/backups')}/{nombre}.{ts}.bak")
    
    ruta_temp = ruta_destino + ".tmp"
    with open(ruta_temp, "w", encoding="utf-8") as f:
        f.write(nuevo_codigo)
    
    try:
        py_compile.compile(ruta_temp, doraise=True)
        os.replace(ruta_temp, ruta_destino)
        return True, "Código verificado y guardado con éxito."
    except Exception as e:
        if os.path.exists(ruta_temp):
            os.remove(ruta_temp)
        return False, f"Bloqueado por error de sintaxis: {e}"
