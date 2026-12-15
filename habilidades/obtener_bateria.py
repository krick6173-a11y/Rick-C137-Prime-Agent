import subprocess,json

def ejecutar(arg,adb,hablar):
    if arg=="bateria":
        r=subprocess.run(["termux-battery-status"],timeout=10,capture_output=True,text=True)
        try:
            d=json.loads(r.stdout)
            n=d.get("percentage",0)
            t=f"Bateria al {n}%"
        except:
            t="Error al obtener bateria"
        hablar(t)
        return t
    return ""