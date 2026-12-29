import subprocess, json, os

def estado_completo():
    info = {"bateria": "desconocida", "estado": "", "temp_c": 33.0}
    try:
        out = subprocess.check_output(["termux-battery-status"], timeout=4).decode()
        d = json.loads(out)
        info["bateria"] = f"{d.get('percentage')}%"
        info["estado"] = d.get("status", "")
        if "temperature" in d:
            info["temp_c"] = round(float(d["temperature"]), 1)
    except Exception:
        for i in range(10):
            z = f"/sys/class/thermal/thermal_zone{i}/temp"
            if os.path.exists(z):
                try:
                    v = int(open(z).read().strip())
                    t = v / 1000.0 if v > 1000 else float(v)
                    if 20 <= t <= 85:
                        info["temp_c"] = round(t, 1)
                        break
                except Exception:
                    pass
    subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL)
    return info

if __name__ == "__main__":
    print(json.dumps(estado_completo(), ensure_ascii=False))
