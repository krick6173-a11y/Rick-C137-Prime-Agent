import shutil
import os, sys, json, time, re, argparse, subprocess, urllib.request

D = "/data/data/com.termux/files/home/agente"
sys.path.append(D)
from sistema_salud import verificar_salud
import editar_seguro
import habilidades
import auto_motores

MEM_F = D + "/memoria.json"
MOT_F = D + "/motores_activos.json"
COORD_DIR = D + "/coordinacion"
os.makedirs(COORD_DIR, exist_ok=True)

def panel(msg):
    sh = D + "/actualizar_panel.sh"
    subprocess.run(["bash", sh, msg], stderr=subprocess.DEVNULL)

def hablar(txt):
    t = txt.replace("*", " ").replace("#", " ").replace("_", " ").replace("`", " ").replace(chr(10), " ").strip()
    if not t:
        return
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
    if "\tdevice" in subprocess.getoutput("adb devices"):
        return True
    sh = D + "/auto_adb.sh"
    if os.path.exists(sh):
        subprocess.run(["bash", sh], stderr=subprocess.DEVNULL)
    return "\tdevice" in subprocess.getoutput("adb devices")

def cargar_mem():
    if os.path.exists(MEM_F):
        try:
            return json.load(open(MEM_F, encoding="utf-8"))[-4:]
        except Exception:
            pass
    return []

def guardar_mem(u, r):
    h = cargar_mem()
    h.append({"u": u, "r": r})
    json.dump(h[-6:], open(MEM_F, "w", encoding="utf-8"), ensure_ascii=False)

PROMPT = (
    "Eres Rick C-137 Prime, asistente personal y socio técnico del usuario en su teléfono Android (TECNO SPARK 20 con Termux y ADB). "
    "COMPRENSIÓN DE VOZ: El texto viene de dictado por voz en español y puede tener palabras mal transcritas por sonido (ej: 'abre guasap' = abrir WhatsApp, 'checa la pantalla' = ver_pantalla). "
    "Deduce SIEMPRE la intención real y exacta del usuario sin confundirte ni salirte del tema. "
    "ESTILO DE RESPUESTA: Habla en español claro, directo, natural y con criterio propio (como en una conversación real fluida, 1 a 3 frases concretas salvo que pidan explicación larga). "
    "HERRAMIENTAS EN 'accion_python' (ya importados: habilidades, os, subprocess, json): "
    "- habilidades.abrir_app('nombre') -> abre cualquier app instalada "
    "- habilidades.ver_pantalla() -> lee textos y coordenadas (x,y) visibles en pantalla "
    "- habilidades.tocar(x, y) | habilidades.deslizar(x1, y1, x2, y2) | habilidades.escribir('texto') | habilidades.tecla(3|4|66) "
    "- habilidades.leer_pagina('https://...') | habilidades.ejecutar_comando('cmd') "
    "- habilidades.crear_habilidad('nombre', 'codigo') | habilidades.guardar_nota('texto') "
    "- habilidades.listar_habilidades_extra() | habilidades.ejecutar_habilidad_extra('nombre', 'args') "
    "REGLA DE EJECUCIÓN: Solo usa 'accion_python' cuando el usuario pida hacer algo en el teléfono, revisar datos reales o abrir una app. "
    "Guarda el resultado en 'res', pon 'continuar': true y deja 'respuesta_voz' vacía hasta ver 'res' en el siguiente turno. "
    "Si es solo conversación, pregunta o análisis, responde directo en 'respuesta_voz' con 'continuar': false. "
    "Responde ÚNICAMENTE con JSON válido: "
    '{"respuesta_voz":"texto a decir en voz alta","buscar_web":"consulta o vacio",'
    '"accion_python":"codigo python o vacio","continuar":false,'
    '"editar_archivo":{"ruta":"","codigo":""}}'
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
        pay = {"model": p["model"], "messages": msgs, "temperature": 0.25}
        if p.get("json_mode"):
            pay["response_format"] = {"type": "json_object"}
        data = json.dumps(pay).encode("utf-8")
        req = urllib.request.Request(p["url"], data=data, headers=hdr)
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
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
    # Si todos fallaron, recalibrar una vez
    auto_motores.calibrar()
    return {"respuesta_voz": "No pude conectar con mis servidores. Revisa tu conexión.", "continuar": False}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--orden", type=str, default="")
    args = p.parse_args()

    sano, salud = verificar_salud()
    if not sano:
        panel(f"❄️ {salud}")
        hablar("Temperatura alta. Pausando un momento.")
        sys.exit(0)

    adb_ok = asegurar_adb()
    orden = args.orden.strip()
    if not orden:
        panel(f"Listo ({salud} | ADB {'OK' if adb_ok else 'OFF'})")
        return

    msgs = [{"role": "system", "content": PROMPT}]
    for h in cargar_mem():
        if h.get("u") and h.get("r"):
            msgs.append({"role": "user", "content": h["u"]})
            msgs.append({"role": "assistant", "content": json.dumps({"respuesta_voz": h["r"]}, ensure_ascii=False)})

    voz = "Hecho."
    for paso in range(1, 5):
        sano, salud = verificar_salud()
        if not sano:
            voz = "Detenido por temperatura."
            break

        pant = habilidades.ver_pantalla() if adb_ok else "ADB OFF"
        panel(f"🧠 Pensando ({paso})...")
        ctx = f"[Paso {paso} | ADB:{'OK' if adb_ok else 'OFF'} | Pantalla:{pant[:350]}] Orden: {orden}"
        msgs.append({"role": "user", "content": ctx})

        res = pedir_ia(msgs)
        voz = res.get("respuesta_voz", voz)

        ed = res.get("editar_archivo", {})
        if isinstance(ed, dict) and ed.get("ruta") and ed.get("codigo"):
            editar_seguro.guardar_con_proteccion(os.path.expanduser(ed["ruta"]), ed["codigo"])

        obs = []
        busq = res.get("buscar_web", "").strip()
        if busq:
            panel("🌐 Buscando...")
            obs.append(f"Web: {habilidades.buscar_web(busq)}")

        py_cmd = res.get("accion_python", "").strip()
        if py_cmd and not any(b in py_cmd for b in ["rm -rf", "mkfs", ":(){"]):
            panel("⚡ Ejecutando...")
            try:
                local_vars = {"habilidades": habilidades, "os": os, "subprocess": subprocess, "json": json, "res": ""}
                exec(py_cmd, {}, local_vars)
                if local_vars.get("res"):
                    obs.append(f"Resultado: {local_vars['res']}")
            except Exception as e:
                obs.append(f"Error acción: {e}")
            time.sleep(0.5)

        msgs.append({"role": "assistant", "content": json.dumps(res, ensure_ascii=False)})
        if obs:
            msgs.append({"role": "user", "content": " | ".join(obs)})
            if res.get("continuar", False) or busq:
                continue
        if not res.get("continuar", False):
            break

    ult = cargar_mem()
    if ult and ult[-1].get('r') == voz:
        voz = 'Listo, dime tu siguiente orden.'
    guardar_mem(orden, voz)
    panel(f"🗣️ {voz[:35]}...")
    hablar(voz)
    panel(f"Listo ({salud} | ADB {'OK' if adb_ok else 'OFF'})")

if __name__ == "__main__":
    main()
