import subprocess, os, re, time, xml.etree.ElementTree as ET

def obtener_serial():
    try:
        out = subprocess.check_output(["adb", "devices"], text=True, timeout=4)
        for line in out.splitlines()[1:]:
            if "\tdevice" in line and not line.startswith("emulator-"):
                return line.split("\t")[0].strip()
    except Exception:
        pass
    return "192.168.1.3:5555"

def ejecutar_adb(cmd):
    serial = obtener_serial()
    res = subprocess.run(f"adb -s {serial} shell {cmd}", shell=True, capture_output=True, text=True, timeout=15)
    if res.returncode != 0:
        return f"ERROR_ADB: {res.stderr.strip()}"
    return res.stdout.strip() or "OK"

def leer_pantalla():
    serial = obtener_serial()
    subprocess.run(f"adb -s {serial} shell rm -f /sdcard/ui.xml && rm -f /tmp/ui.xml", shell=True)
    ejecutar_adb("uiautomator dump --compressed /sdcard/ui.xml")
    subprocess.run(f"adb -s {serial} pull /sdcard/ui.xml /tmp/ui.xml", shell=True, capture_output=True)
    if not os.path.exists("/tmp/ui.xml"):
        return "ERROR_ADB: No se pudo leer la pantalla."
    elementos = []
    try:
        tree = ET.parse("/tmp/ui.xml")
        for node in tree.findall(".//node"):
            texto = node.attrib.get("text", "").strip()
            desc = node.attrib.get("content-desc", "").strip()
            bounds = node.attrib.get("bounds", "")
            m = re.match(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
            if (texto or desc) and m:
                x1, y1, x2, y2 = map(int, m.groups())
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                label = texto or desc
                elementos.append(f"{label} -> ({cx},{cy})")
    except Exception as e:
        return f"ERROR_XML: {e}"
    return " | ".join(dict.fromkeys(elementos))[:1800] or "Pantalla sin texto."

def tocar(x, y):
    return ejecutar_adb(f"input tap {int(x)} {int(y)}")

def deslizar(x1, y1, x2, y2, ms=300):
    return ejecutar_adb(f"input swipe {int(x1)} {int(y1)} {int(x2)} {int(y2)} {int(ms)}")

def abrir_url(url):
    return ejecutar_adb(f'am start -a android.intent.action.VIEW -d "{url}"')

if __name__ == "__main__":
    print(leer_pantalla())
