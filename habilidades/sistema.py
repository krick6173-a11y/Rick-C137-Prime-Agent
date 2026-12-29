import sys, subprocess, json

accion = sys.argv[1] if len(sys.argv) > 1 else "estado"
if accion == "estado":
    bat = subprocess.run(["termux-battery-status"], capture_output=True, text=True).stdout
    print("Batería:", bat.strip())
elif accion == "volumen" and len(sys.argv) > 2:
    subprocess.run(["termux-volume", "music", sys.argv[2]])
    print("Volumen ajustado a", sys.argv[2])
elif accion == "brillo" and len(sys.argv) > 2:
    subprocess.run(["termux-brightness", sys.argv[2]])
    print("Brillo ajustado a", sys.argv[2])
