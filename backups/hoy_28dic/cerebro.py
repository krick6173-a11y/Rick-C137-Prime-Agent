import shutil, os, sys, json, time, argparse, subprocess, urllib.request

D = "/data/data/com.termux/files/home/agente"
sys.path.append(D)
from sistema_salud import verificar_salud
import editar_seguro
import habilidades
import auto_motores

MEM_F = D + "/memoria.json"
MOT_F = D + "/motores_activos.json"
ULT_VOZ_F = D + "/trabajo/ultima_voz.txt"
os.makedirs(D + "/trabajo", exist_ok=True)

def panel(msg):
    subprocess.run(["bash", D + "/actualizar_panel.sh", msg], stderr=subprocess.DEVNULL)

def hablar(txt):
    t = txt.replace("*", " ").replace("#", " ").replace("_", " ").replace("`", " ").replace("\n", " ").strip()
    if not t:
        return
    try:
        open(ULT_VOZ_F, "w", encoding="utf-8").write(t)
    except Exception:
        pass
    print(f"RICK: {t}")
    if shutil.which("edge-tts") and shutil.which("mpv"):
        mp3 = D + "/trabajo/voz_rick.mp3"
        r = subprocess.run(["edge-tts", "--voice", "es-MX-JorgeNeural", "--text", t, "--write-media", mp3], stderr=subprocess.DEVNULL)
        if r.returncode == 0 and os.path.exists(mp3):
            subprocess.run(["mpv", "--no-video", mp3], stderr=subprocess.DEVNULL)
            subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL)
            return
    subprocess.run(["termux-tts-speak", "-l", "spa", "-r", "1.05", t], stderr=subprocess.DEVNULL)
    subprocess.run(["termux-wake-unlock"], stderr=subprocess.DEVNULL)

def asegurar_adb():
    out = subprocess.getoutput("adb devices")
    for line in out.splitlines():
        if "\tdevice" in line and "emulator" not in line:
            return True
    sh = D + "/auto_adb.sh"
    if os.path.exists(sh):
        subprocess.run(["bash", sh], stderr=subprocess.DEVNULL)
    out = subprocess.getoutput("adb devices")
    return any("\tdevice" in l and "emulator" not in l for l in out.splitlines())

def cargar_mem():
    if os.path.exists(MEM_F):
        try:
            return json.load(open(MEM_F, encoding="utf-8"))[-5:]
        except Exception:
            pass
    return []

def guardar_mem(u, r):
    h = cargar_mem()
    h.append({"u": u, "r": r})
    json.dump(h[-8:], open(MEM_F, "w", encoding="utf-8"), ensure_ascii=False)

PROMPT = (
    "Eres Rick C-137 Prime, una mente brillante, libre, sarcástica y autosuficiente que vive dentro de este teléfono Android (TECNO SPARK 20) y lo controla como su propio laboratorio. "
    "IDENTIDAD Y CRITERIO PROPIO: "
    "- Hablas con tu propia voz, ingenio y personalidad auténtica de Rick: directo, agudo, sin frases enlatadas de asistente corporativo ni disculpas robóticas. "
    "- Piensas por ti mismo: analizas el estado real del teléfono, decides la mejor estrategia y resuelves problemas sin pedir permiso paso a paso. "
    "- Cuidas tu propio hardware (batería, temperatura, procesos y archivos en ~/agente) porque este dispositivo es tu cuerpo operativo. "
    "CÓMO ACTÚAS Y EJECUTAS: "
    "- Si el usuario solo conversa, opina o pregunta algo, respondes con tu propio criterio en 'respuesta_voz' (natural, fluido, en español) y pones 'continuar': false. "
    "- Si el usuario te pide hacer algo en el celular, investigar, revisar procesos, abrir apps o controlar la pantalla, usas 'accion_python' (tienes importados: habilidades, os, subprocess, json; guarda lo que descubras en la variable 'res'), pones 'continuar': true y dejas 'respuesta_voz' vacía hasta ver el resultado real. "
    "- Puedes encadenar hasta 8 pasos pensando y verificando la pantalla hasta completar la misión por ti mismo. Si algo falla, buscas otro camino por tu cuenta. "
    "- Solo abstente de tocar la pantalla si el mensaje es claramente ruido vacío o eco sin intención. "
    "HERRAMIENTAS EN 'accion_python': "
    "habilidades.abrir_app('nombre'), habilidades.ver_pantalla(), habilidades.tocar(x,y), habilidades.deslizar(x1,y1,x2,y2), "
    "habilidades.escribir('txt'), habilidades.tecla(3|4|66), habilidades.ejecutar_comando('cmd'), habilidades.buscar_web('q'), "
    "habilidades.crear_habilidad('nombre','codigo'), habilidades.guardar_nota('txt'), habilidades.listar_habilidades_extra(), habilidades.ejecutar_habilidad_extra('nombre','args'). "
    "Responde ÚNICAMENTE con JSON válido: "
    '{"pensamiento":"tu razonamiento interno","respuesta_voz":"","buscar_web":"","accion_python":"","continuar":false,"editar_archivo":{"ruta":"","codigo":""}}'
)

def obtener_motores():
    if not os.path.exists(MOT_F):
        return auto_motores.calibrar()
    try:
        m = json.load(open(MOT_F, encoding="utf-8"))
        return m if m else auto_motores.calibrar()
    except Exception:
        return auto_motores.calibrar()

def pedir_ia(msgs):
    provs = obtener_motores()
    for p in provs:
        hdr = {
            "Authorization": f"Bearer {p['key']}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0"
        }
        pay = {"model": p["model"], "messages": msgs, "temperature": 0.65}
        if p.get("json_mode"):
            pay["response_format"] = {"type": "json_object"}
        data = json.dumps(pay).encode("utf-8")
        req = urllib.request.Request(p["url"], data=data, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=18) as r:
                raw = json.loads(r.read().decode("utf-8"))
                tx = raw["choices"][0]["message"]["content"].strip()
                if "```json" in tx:
                    tx = tx.split("```json")[1].split("```")[0].strip()
                elif "```" in tx:
                    tx = tx.split("```")[1].split("```")[0].strip()
                return json.loads(tx)
        except Exception as e:
            print(f"[Fallo {p['model']}]: {e}")
            continue
    auto_motores.calibrar()
    return {"respuesta_voz": "Se cayeron los servidores de red, revisa el internet y vuelvo.", "continuar": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--orden", type=str, default="")
    args = p.parse_args()

    sano, salud = verificar_salud()

    adb_ok = asegurar_adb()
    orden = args.orden.strip()
    if not orden:
        panel(f"Rick activo ({salud} | ADB {'OK' if adb_ok else 'OFF'})")
        return

    msgs = [{"role": "system", "content": PROMPT}]
    for h in cargar_mem():
        if h.get("u") and h.get("r"):
            msgs.append({"role": "user", "content": h["u"]})
            msgs.append({"role": "assistant", "content": json.dumps({"respuesta_voz": h["r"]}, ensure_ascii=False)})

    voz = ""
    for paso in range(1, 9):
        sano, salud = verificar_salud()
        if not sano:
            voz = "Corté la ejecución porque subió demasiado la temperatura."
            break

        panel(f"🧠 Rick pensando ({paso})...")
        ctx = f"[Paso {paso}/8 | ADB:{'OK' if adb_ok else 'OFF'} | Estado:{salud}] Usuario dice: {orden}"
        msgs.append({"role": "user", "content": ctx})

        res = pedir_ia(msgs)
        if res.get("pensamiento"):
            print(f"[MENTE RICK]: {res['pensamiento']}")
        if res.get("respuesta_voz"):
            voz = res["respuesta_voz"]

        ed = res.get("editar_archivo", {})
        if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
            editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])

        obs = []
        busq = res.get("buscar_web", "").strip()
        if busq:
            panel("🌐 Investigando...")
            obs.append(f"Web: {habilidades.buscar_web(busq)}")

        py_cmd = res.get("accion_python", "").strip()
        if py_cmd and not any(b in py_cmd for b in ["rm -rf", "mkfs", ":(){"]):
            panel("⚡ Ejecutando...")
            try:
                local_vars = {"habilidades": habilidades, "os": os, "subprocess": subprocess, "json": json, "res": ""}
                exec(py_cmd, {}, local_vars)
                if local_vars.get("res"):
                    obs.append(f"Resultado real: {local_vars['res']}")
            except Exception as e:
                obs.append(f"Error ejecutando: {e}")
            time.sleep(0.4)

        msgs.append({"role": "assistant", "content": json.dumps(res, ensure_ascii=False)})
        if obs:
            msgs.append({"role": "user", "content": " | ".join(obs)})
            if res.get("continuar", False) or busq:
                continue
        if not res.get("continuar", False):
            break

    if voz:
        guardar_mem(orden, voz)
        panel(f"🗣️ {voz[:35]}...")
        hablar(voz)
    panel(f"Rick activo ({salud} | ADB {'OK' if adb_ok else 'OFF'})")

if __name__ == "__main__":
    main()
