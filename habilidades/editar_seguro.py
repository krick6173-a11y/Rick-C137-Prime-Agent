import os, shutil, py_compile, subprocess, sys
from datetime import datetime

BACKUP_DIR = os.path.expanduser("~/agente/respaldos_seguros")
os.makedirs(BACKUP_DIR, exist_ok=True)

def actualizar_codigo(ruta_archivo, nuevo_codigo):
    ruta = os.path.expanduser(ruta_archivo)
    nombre = os.path.basename(ruta)
    tmp = ruta + ".tmp"

    # 1. Guardar respaldo con fecha
    if os.path.exists(ruta):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        shutil.copy2(ruta, os.path.join(BACKUP_DIR, f"{nombre}.{ts}.bak"))

    # 2. Escribir en archivo temporal
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(nuevo_codigo)

    # 3. Validar sintaxis y ejecución en seco
    try:
        if ruta.endswith(".py"):
            py_compile.compile(tmp, doraise=True)
            res = subprocess.run([sys.executable, "-c", f"import ast; ast.parse(open('{tmp}').read())"], capture_output=True, text=True)
            if res.returncode != 0:
                raise SyntaxError(res.stderr)
        elif ruta.endswith(".sh"):
            res = subprocess.run(["bash", "-n", tmp], capture_output=True, text=True)
            if res.returncode != 0:
                raise SyntaxError(res.stderr)

        # 4. Reemplazo atómico solo si pasó todas las pruebas
        os.replace(tmp, ruta)
        if ruta.endswith(".sh"):
            os.chmod(ruta, 0o755)
        return True, f"OK: {nombre} actualizado y verificado sin errores."
    except Exception as e:
        if os.path.exists(tmp):
            os.remove(tmp)
        return False, f"BLOQUEADO (se conservó el original): {e}"
