import sys, shutil, subprocess, py_compile, os

if len(sys.argv) < 3:
    print("Uso: modificar_seguro.py <archivo_destino> <archivo_nuevo_temp>")
    sys.exit(1)

dest, temp = sys.argv[1], sys.argv[2]
backup = dest + ".bak_seguro"

try:
    py_compile.compile(temp, doraise=True)
    if os.path.exists(dest):
        shutil.copy2(dest, backup)
    shutil.move(temp, dest)
    subprocess.run(["git", "-C", os.path.expanduser("~/agente"), "add", "-A"], stderr=subprocess.DEVNULL)
    subprocess.run(["git", "-C", os.path.expanduser("~/agente"), "commit", "-m", f"Auto-mejora verificada: {os.path.basename(dest)}"], stderr=subprocess.DEVNULL)
    print("OK: Cambio verificado y aplicado sin errores.")
except Exception as e:
    if os.path.exists(backup):
        shutil.copy2(backup, dest)
    print(f"BLOQUEADO: Error detectado ({e}). Sistema intacto.")
    sys.exit(1)
