import os
import subprocess
import json
import glob

print("="*50)
print("🛡️ INICIANDO AUDITORÍA TOTAL Y BLINDAJE DE RICK 🛡️")
print("="*50)

# 1. Buscar carpetas y archivos de Rick
rutas_posibles = [os.path.expanduser("~/agente"), os.path.expanduser("~/rick"), os.path.expanduser("~")]
archivos_encontrados = []

for ruta in rutas_posibles:
    if os.path.exists(ruta):
        for f in glob.glob(f"{ruta}/*.py") + glob.glob(f"{ruta}/*.sh"):
            if f not in archivos_encontrados:
                archivos_encontrados.append(f)

print(f"\n📂 ARCHIVOS ENCONTRADOS ({len(archivos_encontrados)}):")
for f in archivos_encontrados:
    tamano = os.path.getsize(f)
    print(f"  - {f} ({tamano} bytes)")

# 2. Revisar procesos activos (¿Hay duplicados?)
print("\n⚙️ PROCESOS ACTIVOS DE RICK:")
ps = subprocess.getoutput("ps aux | grep -E 'python|bash|sh' | grep -v grep")
for line in ps.splitlines():
    if any(k in line for k in ["cerebro", "vigilante", "watchdog", "rick", "hablar"]):
        print(f"  -> {line}")

# 3. Revisar estado de ADB
print("\n📱 ESTADO DE CONEXIÓN ADB:")
adb_out = subprocess.getoutput("adb devices")
print(adb_out)

# 4. Revisar salud térmica y batería del teléfono
print("\n🌡️ SALUD DEL CELULAR (Batería y Temperatura):")
bat_info = subprocess.getoutput("termux-battery-status")
try:
    bat = json.loads(bat_info)
    temp = bat.get("temperature", "Desconocida")
    porcentaje = bat.get("percentage", "Desconocido")
    estado = bat.get("status", "Desconocido")
    print(f"  - Temperatura actual: {temp}°C (Límite seguro: < 38°C)")
    print(f"  - Batería: {porcentaje}% ({estado})")
except Exception as e:
    print(f"  - Error leyendo batería (verifica termux-api): {e}")

# 5. Verificar mecanismos de autoprotección (editar_seguro y sintaxis)
print("\n🔒 VERIFICACIÓN DE AUTOPROTECCIÓN Y SINTAXIS:")
for f in archivos_encontrados:
    if f.endswith(".py"):
        check = subprocess.getoutput(f"python3 -m py_compile {f}")
        if check == "":
            print(f"  ✅ {os.path.basename(f)}: Sintaxis perfecta (sin errores).")
        else:
            print(f"  ❌ {os.path.basename(f)}: ERROR DE SINTAXIS -> {check}")

# 6. Revisar últimos errores en logs
print("\n📜 ÚLTIMOS REGISTROS / ERRORES:")
logs = glob.glob(os.path.expanduser("~/**/*.log"), recursive=True)
if logs:
    for l in logs[:3]:
        print(f"--- {l} ---")
        print(subprocess.getoutput(f"tail -n 5 {l}"))
else:
    print("  - No se encontraron archivos .log recientes.")

print("\n" + "="*50)
print("✅ AUDITORÍA TERMINADA. Pega este resultado para analizarlo.")
print("="*50)
