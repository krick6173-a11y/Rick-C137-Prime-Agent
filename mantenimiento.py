import os, glob, time, subprocess

D = "/data/data/com.termux/files/home/agente"

def limpiar_desgaste():
    # 1. Mantener solo los últimos 10 backups para no llenar el almacenamiento
    backups = sorted(glob.glob(f"{D}/backups/*.bak"), key=os.path.getmtime)
    for viejo in backups[:-10]:
        os.remove(viejo)

    # 2. Recortar rick.log si supera 200 KB
    log_f = f"{D}/rick.log"
    if os.path.exists(log_f) and os.path.getsize(log_f) > 200000:
        lines = open(log_f, encoding="utf-8", errors="ignore").readlines()[-100:]
        open(log_f, "w", encoding="utf-8").writelines(lines)

    # 3. Liberar candado si quedó viejo (> 40s)
    lock = f"{D}/bloqueo.lock"
    if os.path.exists(lock) and (time.time() - os.path.getmtime(lock)) > 40:
        os.remove(lock)

    # 4. Asegurar que no haya micrófonos colgados
    subprocess.run(["termux-microphone-record", "-q"], stderr=subprocess.DEVNULL)

if __name__ == "__main__":
    limpiar_desgaste()
    print("✅ Mantenimiento anti-desgaste completado.")
