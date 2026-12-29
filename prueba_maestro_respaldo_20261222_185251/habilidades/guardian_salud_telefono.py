import os, json, subprocess, time

def revisar_salud():
    try:
        out = subprocess.check_output(["termux-battery-status"], text=True, timeout=8)
        bat = json.loads(out)
    except Exception:
        # Respaldo directo por dumpsys si termux-api tarda
        raw = subprocess.getoutput("adb shell dumpsys battery")
        bat = {"percentage": 50, "temperature": 35.0, "status": "UNKNOWN"}
        for line in raw.splitlines():
            if "level:" in line: bat["percentage"] = int(line.split(":")[1].strip())
            if "temperature:" in line: bat["temperature"] = int(line.split(":")[1].strip()) / 10.0
            if "status:" in line: bat["status"] = line.split(":")[1].strip()

    nivel = bat.get("percentage", 50)
    temp = bat.get("temperature", 35.0)
    estado = str(bat.get("status", ""))
    cargando = "CHARGING" in estado.upper() or estado == "2"

    alertas = []
    # 1. Proteccion termica (evita degradacion quimica de la bateria y pantalla)
    if temp >= 41.0:
        alertas.append(f"ALERTA TERMICA ({temp}°C): Pausando tareas pesadas, bajando brillo y cerrando cache para enfriar.")
        subprocess.run(["adb", "shell", "settings", "put", "system", "screen_brightness", "40"], stderr=subprocess.DEVNULL)
        subprocess.run(["adb", "shell", "pm", "trim-caches", "500M"], stderr=subprocess.DEVNULL)

    # 2. Proteccion de ciclo de carga (alarga la vida util de la bateria al evitar estres por 100% o <20%)
    if cargando and nivel >= 85:
        alertas.append(f"CARGA AL {nivel}%: Desconecta el cargador para alargar la vida util de la bateria.")
    elif not cargando and nivel <= 20:
        alertas.append(f"BATERIA BAJA ({nivel}%): Conecta el cargador y activo ahorro de energia.")
        subprocess.run(["adb", "shell", "settings", "put", "global", "low_power", "1"], stderr=subprocess.DEVNULL)

    # 3. Limpieza de procesos huerfanos de audio/red
    subprocess.run(["pkill", "-9", "parec"], stderr=subprocess.DEVNULL)

    return {
        "bateria": f"{nivel}%",
        "temperatura": f"{temp}°C",
        "cargando": cargando,
        "alertas": alertas if alertas else ["Estado optimo: temperatura y bateria saludables."]
    }

if __name__ == "__main__":
    print(json.dumps(revisar_salud(), indent=2, ensure_ascii=False))
