import os, glob

CARPETA = os.path.expanduser("~/agente")
archivos = [
    "agentes_prime.py",
    "oido_whisper.py",
    "hablar_ahora.sh",
    "enfriar.sh",
    "watchdog.sh",
    "ojo_continuo.sh",
    "cerebro.py",
]

for nombre in archivos:
    ruta = os.path.join(CARPETA, nombre)
    print("\n" + "="*45)
    print("ARCHIVO:", nombre)
    print("="*45)
    if os.path.exists(ruta):
        with open(ruta, "r", encoding="utf-8", errors="ignore") as f:
            print(f.read())
    else:
        print("NO EXISTE")

print("\n" + "="*45)
print("ULTIMAS 25 LINEAS DE rick.log")
print("="*45)
log_path = os.path.join(CARPETA, "rick.log")
if os.path.exists(log_path):
    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
        print("".join(f.readlines()[-25:]))

print("\n" + "="*45)
print("ARCHIVOS EN ~/agente/trabajo/")
print("="*45)
for f in glob.glob(os.path.join(CARPETA, "trabajo", "*")):
    print(os.path.basename(f), os.path.getsize(f), "bytes")
