import subprocess, json

TEMP_OBJETIVO = 33.0
TEMP_LIMITE = 38.5

def obtener_temperatura():
    try:
        res = subprocess.check_output(["termux-battery-status"], timeout=2)
        return float(json.loads(res.decode("utf-8")).get("temperature", 32.0))
    except Exception:
        return 32.0

def verificar_salud():
    temp = obtener_temperatura()
    subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL)
    if temp >= TEMP_LIMITE:
        return False, f"Calor {temp}C (limite {TEMP_OBJETIVO}C)"
    return True, f"{temp}C"
