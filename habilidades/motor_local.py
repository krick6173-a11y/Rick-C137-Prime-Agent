import os, re, subprocess, json

def responder_offline(orden):
    o = orden.lower().strip()
    if any(k in o for k in ("bateria", "batería", "temperatura", "salud", "estado")):
        out = subprocess.getoutput("python3 ~/agente/habilidades/guardian_salud_telefono.py")
        return {"respuesta": f"Modo local activo. {out}", "acciones": [], "seguir": False}
    if "wifi" in o or "red" in o or "ip" in o:
        ip = subprocess.getoutput("ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i==\"src\") print $(i+1)}'")
        return {"respuesta": f"Modo local. Tu IP interna es {ip or 'sin red Wi-Fi'}.", "acciones": [], "seguir": False}
    if "abrir " in o or "abre " in o:
        app = re.sub(r".*(abrir|abre)\s+", "", o).strip()
        mapa = {
            "whatsapp": "com.whatsapp",
            "youtube": "com.google.android.youtube",
            "chrome": "com.android.chrome",
            "navegador": "com.android.chrome",
            "configuracion": "com.android.settings",
            "ajustes": "com.android.settings",
            "termux": "com.termux"
        }
        pkg = mapa.get(app, app)
        return {"respuesta": f"Abriendo {app} en modo local.", "acciones": [{"tipo": "app", "valor": pkg}], "seguir": False}
    if "inicio" in o or "salir" in o or "home" in o:
        return {"respuesta": "Volviendo al inicio.", "acciones": [{"tipo": "inicio", "valor": ""}], "seguir": False}
    if "atras" in o or "atrás" in o or "volver" in o:
        return {"respuesta": "Retrocediendo.", "acciones": [{"tipo": "atras", "valor": ""}], "seguir": False}
    return {
        "respuesta": "Estoy operando en modo autónomo sin internet. Puedo controlar tu teléfono, abrir apps, revisar batería y ejecutar scripts locales.",
        "acciones": [],
        "seguir": False
    }
