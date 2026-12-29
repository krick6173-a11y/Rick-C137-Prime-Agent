import os, sys, glob, py_compile, subprocess

CARPETA = os.path.expanduser("~/agente")
TRABAJO = os.path.join(CARPETA, "trabajo")

def reparar_todo():
    reporte = []
    # 1. Revisar sintaxis de todos los .py y restaurar desde Git si alguno se rompio
    for ruta in glob.glob(os.path.join(CARPETA, "*.py")) + glob.glob(os.path.join(CARPETA, "habilidades", "*.py")):
        try:
            py_compile.compile(ruta, doraise=True)
        except Exception as e:
            rel = os.path.relpath(ruta, CARPETA)
            subprocess.run(["git", "-C", CARPETA, "checkout", "HEAD", "--", rel], stderr=subprocess.DEVNULL)
            reporte.append(f"Restaurado {rel} por error de sintaxis")

    # 2. Limpiar dispositivos ADB fantasma y asegurar conexion local
    devs = subprocess.getoutput("adb devices")
    if "emulator-5554" in devs:
        subprocess.run(["adb", "disconnect", "emulator-5554"], stderr=subprocess.DEVNULL)
        reporte.append("Desconectado emulator-5554")
    if "192.168.1.3:5555\tdevice" not in devs:
        subprocess.run(["adb", "connect", "192.168.1.3:5555"], stderr=subprocess.DEVNULL)
        reporte.append("Reconectado ADB 192.168.1.3:5555")

    # 3. Asegurar permisos de ejecucion en scripts y widget
    for sh in glob.glob(os.path.join(CARPETA, "*.sh")) + [os.path.expanduser("~/.shortcuts/Hablar_con_Rick")]:
        if os.path.exists(sh):
            os.chmod(sh, 0o755)

    # 4. Limpiar archivos temporales huérfanos
    for tmp in glob.glob(os.path.join(TRABAJO, "*.tmp*")):
        try:
            os.remove(tmp)
        except Exception:
            pass

    return " | ".join(reporte) if reporte else "Sistema 100% sano y operativo."

if __name__ == "__main__":
    print(reparar_todo())
