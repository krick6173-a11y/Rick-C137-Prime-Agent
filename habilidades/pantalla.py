import subprocess, xml.etree.ElementTree as ET, re, sys

def obtener_elementos():
    subprocess.run(["adb", "shell", "uiautomator", "dump", "/sdcard/ui.xml"], capture_output=True)
    res = subprocess.run(["adb", "shell", "cat", "/sdcard/ui.xml"], capture_output=True, text=True)
    if "<hierarchy" not in res.stdout:
        print("SIN_ADB: Activa Depuración Inalámbrica y conecta adb connect IP:PUERTO")
        return []
    xml_str = res.stdout[res.stdout.find("<hierarchy"):]
    root = ET.fromstring(xml_str)
    items = []
    for node in root.iter("node"):
        txt = (node.attrib.get("text") or node.attrib.get("content-desc") or "").strip()
        bounds = node.attrib.get("bounds", "")
        m = re.findall(r"\d+", bounds)
        if txt and len(m) == 4:
            x = (int(m[0]) + int(m[2])) // 2
            y = (int(m[1]) + int(m[3])) // 2
            items.append((txt, x, y))
    return items

if __name__ == "__main__":
    buscar = " ".join(sys.argv[1:]).lower()
    els = obtener_elementos()
    if not els:
        sys.exit(0)
    if buscar:
        for txt, x, y in els:
            if buscar in txt.lower():
                subprocess.run(["adb", "shell", "input", "tap", str(x), str(y)])
                print(f"TOCADO: '{txt}' en ({x}, {y})")
                sys.exit(0)
        print(f"No encontré '{buscar}'. Visible:", [e[0] for e in els[:12]])
    else:
        for txt, x, y in els[:25]:
            print(f"- {txt} -> ({x},{y})")
