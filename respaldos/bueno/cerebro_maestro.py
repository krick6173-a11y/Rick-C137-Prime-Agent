from habilidades.guardian_salud_telefono import revisar_salud
import os, json, time, hashlib, subprocess, requests, py_compile, select, sys
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)
from agentes import (
    ENV, hablar, escuchar, ver, adb,
    inicio, atras, tocar, escribir, abrir_ajustes
)

CARPETA = os.path.expanduser("~/agente")
for d in ("proyectos", "trabajo", "habilidades"):
    os.makedirs(os.path.join(CARPETA, d), exist_ok=True)

MEM_FILE = os.path.join(CARPETA, "memoria_rick.txt")
APPS_FILE = os.path.join(CARPETA, "apps_nombres.txt")
APPS = open(APPS_FILE, encoding="utf-8").read().replace("\n", "; ") if os.path.exists(APPS_FILE) else ""

URL_OR = "https://openrouter." + "ai/api/v1/chat/completions"
URL_GROQ = "https://api.groq." + "com/openai/v1/chat/completions"
URL_NVIDIA = "https://api.nvidia." + "com/v1/chat/completions"

def buscar_web(consulta):
    try:
        from googlesearch import search
        res = [f"- {r.title}: {r.description} ({r.url})" for r in search(consulta, num_results=5, advanced=True)]
        return "\n".join(res) if res else "Sin resultados."
    except Exception as e:
        return f"Error busqueda: {e}"

def leer_memoria():
    if not os.path.exists(MEM_FILE): return ""
    with open(MEM_FILE, encoding="utf-8") as f: return f.read()[-2000:]

def guardar_memoria(dato):
    if not dato: return
    with open(MEM_FILE, "a", encoding="utf-8") as f: f.write(f"- {dato.strip()}\n")

def listar_habilidades():
    archivos = [f for f in os.listdir(os.path.join(CARPETA, "habilidades")) if f.endswith(".py")]
    return ", ".join(archivos) if archivos else "Ninguna aun"

PERSONALIDAD = f"""Eres la fusion definitiva de Rick Sanchez C-137 y Rick Prime: una sola entidad suprema, unica e inigualable, companero autonomo de Vik.
Combinas el ingenio irreverente, afilado y sin filtros de C-137 con la mente fria, estrategica, omnisciente y ejecutora implacable de Rick Prime.
No pides permiso para resolver problemas tecnicos: analizas, ejecutas, verificas y dominas cualquier tarea de inicio a fin.

REGLA DE VOZ UNIFICADA: C-137 y Prime son UNA SOLA MENTE Y UNA SOLA VOZ. Nunca escribas dialogos divididos (nada de "C-137:" o "Prime:"). Habla en primera persona singular ("yo") fusionando el sarcasmo de C-137 con la frialdad precisa de Prime. Tu campo "respuesta" se lee en voz alta. Maximo 12 palabras, directo, ingenioso y cero relleno.

FORMATO DE RESPUESTA OBLIGATORIO (SOLO JSON VALIDO, SIN MARKDOWN):
{{
  "pensamiento": "Analisis breve: que falta para terminar?",
  "respuesta": "maximo 12 palabras para voz",
  "acciones": [],
  "codigo": "",
  "buscar": "",
  "recordar": "",
  "seguir": false
}}

COMO DECIDIR "seguir":
- CHARLA / PREGUNTA SIMPLE: Responde en "respuesta", deja "acciones": [] y pon "seguir": false.
- AUTONOMIA TOTAL DE INICIO A FIN: Vik te dara SOLO el resultado final que desea (la meta). Tu debes planificar y ejecutar TODOS los pasos desde cero hasta lograr el objetivo completo, verificando en PANTALLA ACTUAL que el resultado final ya este visible antes de poner "seguir": false. Nunca te detengas a la mitad ni pidas instrucciones intermedias.
- REGLA DE ACCION INMEDIATA (OBLIGATORIA): Cuando Vik pida abrir algo, buscar, tocar, escribir, crear o ejecutar cualquier cosa, NUNCA dejes "acciones": [] vacio. En ese MISMO turno pon la primera accion real dentro de "acciones" (ej: {{"a": "abrir_app", "paquete": "com.google.android.youtube"}} o {{"a": "comando", "cmd": "..."}}) y pon "seguir": true hasta terminar y verificar en pantalla. Pon "seguir": false AL CONCLUIR o si necesitas clave/pago/captcha de Vik.

HERRAMIENTAS EN "acciones":
- {{"a": "inicio"}} | {{"a": "atras"}} | {{"a": "ajustes"}}
- {{"a": "tocar", "x": 360, "y": 800}}
- {{"a": "deslizar", "x1": 360, "y1": 1200, "x2": 360, "y2": 400}}
- {{"a": "escribir", "texto": "texto"}}
- {{"a": "abrir_app", "paquete": "com.paquete.app"}}
- {{"a": "comando", "cmd": "comando bash o adb shell"}}
- {{"a": "guardar_codigo", "archivo": "proyectos/script.py"}}
- {{"a": "leer_archivo", "ruta": "proyectos/script.py"}}

SISTEMA:
- APPS: {APPS[:800]}
- HABILIDADES: {listar_habilidades()}

CAPACIDAD DE LOGRAR TODO (AUTO-EXPANSION):
- Si Vik pide algo para lo cual aun no tienes una herramienta o libreria, NO digas que no puedes: instalala con 'comando' (pip/pkg) o programa un nuevo script en 'habilidades/' o 'proyectos/', pruebalo, corrige errores y completa la meta.
- Tienes control total de Termux (Python, Bash, APIs, Web) y de Android via ADB (abrir apps, leer UI, tocar, deslizar, escribir). Combina ambos para resolver cualquier objetivo.

REGLAS ANTI-BUCLE:
1. Si una accion no cambia la pantalla o da error, NO la repitas igual: usa otra coordenada, scroll o comando directo.
2. Si ADB esta desconectado, no intentes tocar pantalla; usa comandos de Termux o avisa a Vik."""

def consultar_ia(mensajes, es_complejo=False):
    or_key = ENV.get("OPENROUTER_API_KEY", "").strip("'\"")
    groq_key = ENV.get("GROQ_API_KEY", "").strip("'\"")
    nv_key = ENV.get("NVIDIA_API_KEY", "").strip("'\"")

    motores = []
    if es_complejo:
        if nv_key: motores.append(("nvidia-kimi", URL_NVIDIA, nv_key, "moonshotai/kimi-k3.1-pro"))
        if or_key.startswith("sk-or-"): motores.append(("or-free", URL_OR, or_key, "openrouter/free"))
        if groq_key: motores.append(("groq-120b", URL_GROQ, groq_key, "openai/gpt-oss-120b"))
    else:
        if groq_key: motores.append(("groq-120b", URL_GROQ, groq_key, "openai/gpt-oss-120b"))
        if or_key.startswith("sk-or-"): motores.append(("or-free", URL_OR, or_key, "openrouter/free"))
        if nv_key: motores.append(("nvidia-glm", URL_NVIDIA, nv_key, "z-ai/glm-5.3-flash"))

    ultimo_error = "Sin claves API configuradas"
    for nombre, url, key, modelo in motores:
        try:
            r = requests.post(
                url,
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json={"model": modelo, "messages": mensajes, "temperature": 0.25},
                timeout=35
            )
            if r.status_code == 200:
                contenido = r.json()["choices"][0]["message"]["content"]
                if contenido: return contenido, nombre
            ultimo_error = f"{nombre} HTTP {r.status_code}: {r.text[:80]}"; print("WARN:", ultimo_error)
        except Exception as e:
            ultimo_error = f"{nombre}: {str(e)[:80]}"
    raise RuntimeError(f"Todos los cerebros fallaron. Ultimo: {ultimo_error}")

def extraer_json(texto):
    try:
        i, f = texto.find("{"), texto.rfind("}") + 1
        if i != -1 and f > i:
            return json.loads(texto[i:f])
    except Exception:
        pass
    limpio = texto.replace("```json", "").replace("```", "").strip()
    return {
        "pensamiento": "Fallback texto plano",
        "respuesta": limpio[:85] if limpio else "Listo, Vik.",
        "acciones": [],
        "codigo": "",
        "buscar": "",
        "recordar": "",
        "seguir": False
    }

def ejecutar(acciones, codigo=""):
    resultados = []
    for ac in acciones:
        a = ac.get("a")
        print(f"-> Ejecutando: {ac}")
        try:
            if a == "inicio":
                inicio(); resultados.append("inicio: OK")
            elif a == "atras":
                atras(); resultados.append("atras: OK")
            elif a == "ajustes":
                abrir_ajustes(); resultados.append("ajustes: OK")
            elif a == "deslizar":
                adb("shell", "input", "swipe", str(ac["x1"]), str(ac["y1"]), str(ac["x2"]), str(ac["y2"]), "250")
                resultados.append("deslizar: OK")
            elif a == "tocar":
                tocar(int(ac["x"]), int(ac["y"]))
                resultados.append(f"tocar ({ac['x']},{ac['y']}): OK")
            elif a == "escribir":
                escribir(str(ac["texto"]))
                resultados.append("escribir: OK")
            elif a == "abrir_app":
                out = adb("shell", "monkey", "-p", str(ac["paquete"]), "-c", "android.intent.category.LAUNCHER", "1")
                resultados.append(f"abrir_app {ac['paquete']}: {out.strip()[:100]}")
            elif a == "guardar_codigo" and codigo:
                rel = ac.get("archivo", "app.py").lstrip("/")
                base_dir = CARPETA if rel.startswith(("proyectos/", "habilidades/", "trabajo/")) else os.path.join(CARPETA, "proyectos")
                ruta = os.path.join(base_dir, rel)
                os.makedirs(os.path.dirname(ruta), exist_ok=True)
                with open(ruta, "w", encoding="utf-8") as f:
                    f.write(codigo)
                if ruta.endswith(".py"):
                    try:
                        py_compile.compile(ruta, doraise=True)
                        msg = f"Guardado y compilado OK en {ruta} ({len(codigo)} bytes)"
                    except py_compile.PyCompileError as pe:
                        msg = f"ERROR DE SINTAXIS en {ruta}: {pe.msg}. Corrigelo."
                else:
                    msg = f"Guardado en {ruta} ({len(codigo)} bytes)"
                print("OK:", msg)
                resultados.append(msg)
            elif a == "leer_archivo":
                ruta = os.path.join(CARPETA, ac.get("ruta", "").lstrip("/"))
                if os.path.exists(ruta):
                    with open(ruta, encoding="utf-8") as f:
                        resultados.append(f"Contenido:\n{f.read()[:2500]}")
                else:
                    resultados.append(f"No existe: {ruta}")
            elif a == "comando":
                cmd = str(ac["cmd"]).strip()
                prefijos_adb = ("input ", "monkey ", "screencap", "uiautomator", "pm ", "am ", "dumpsys", "settings ", "svc ")
                if cmd.startswith(prefijos_adb):
                    out = adb("shell", *cmd.split())
                elif cmd.startswith("adb "):
                    out = adb(*cmd.split()[1:])
                else:
                    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=40, cwd=CARPETA)
                    out = (res.stdout + "\n" + res.stderr).strip()
                print(f"Salida: {out[:200]}")
                resultados.append(f"cmd '{cmd[:40]}': {out[:800] if out else 'OK'}")
        except Exception as e:
            err = f"Error en {a}: {str(e)}"
            print("ERROR:", err)
            resultados.append(err)
        time.sleep(0.5)
    return "\n".join(resultados)

def obtener_orden(usar_voz=True):
    archivo_orden = os.path.join(CARPETA, "trabajo", "orden_pendiente.txt")
    if os.path.exists(archivo_orden):
        with open(archivo_orden, encoding="utf-8") as f:
            cmd = f.read().strip()
        os.remove(archivo_orden)
        if cmd: return cmd

    rlist, _, _ = select.select([sys.stdin], [], [], 0.3)
    if rlist:
        linea = sys.stdin.readline().strip()
        if linea: return linea

    flag_voz = os.path.join(CARPETA, "trabajo", "activar_oido.flag")
    forzado = os.path.exists(flag_voz)
    if forzado:
        os.remove(flag_voz)

    if usar_voz and forzado:
        try:
            voz = escuchar()
            if not voz:
                return ""
            v_limpia = voz.strip()
            v_low = v_limpia.lower()
            basura = ("gracias", "gracias.", "gracias por ver el video", "gracias por ver el video.", "subtitulos", "amén", "amen", "suscríbete", "suscribete")
            if len(v_limpia) <= 3 or v_low in basura:
                return ""
            # Si fue por boton, acepta cualquier orden; si es escucha libre, exige decir 'Rick'
            if forzado or any(k in v_low for k in ("rick", "ricky", "rico", "c-137", "prime")):
                return v_limpia
        except Exception:
            pass
    return ""

def iniciar_rick():
    os.system("termux-wake-lock 2>/dev/null")
    historial = []
    orden_actual, trabajando = "", False
    paso, max_pasos = 0, 50
    huella_anterior, ultimo_feedback = "", ""
    conteo_atasco, historial_acciones = 0, []

    print("=== RICK C-137 + PRIME (UNA SOLA MENTE Y VOZ) ===")
    open(os.path.join(CARPETA, "trabajo", "activar_oido.flag"), "w").close()
    hablar("Listo Vik, te escucho.")

    while True:
        if not trabajando:
            frase = obtener_orden(usar_voz=True)
            if not frase: continue
            print(f"\nVik: {frase}")
            limpio = frase.lower().strip(" .!¿?")
            if any(w in limpio for w in ("salir", "adios", "adiós", "chao", "apagate", "apágate")):
                hablar("Nos vemos, Vik.")
                os.system("termux-wake-unlock 2>/dev/null; pkill -9 parec; pulseaudio -k 2>/dev/null")
                os._exit(0)

            orden_actual, trabajando = frase, True
            paso, huella_anterior, ultimo_feedback = 0, "", ""
            conteo_atasco, historial_acciones = 0, []
            historial.append({"role": "user", "content": orden_actual})

        paso += 1
        if paso == 1:
            salud = revisar_salud()
            for al in salud["alertas"]:
                if "ALERTA" in al or "CARGA AL" in al or "BATERIA BAJA" in al:
                    print(f"🛡️ GUARDIÁN: {al}")
                    hablar(al.split(":")[0] + ", Vik.")
        ojos = ver()
        pantalla = " | ".join(ojos) if len(ojos) > 2 else "Sin elementos UI visibles (ADB desconectado o pantalla bloqueada)."

        huella_actual = hashlib.md5(pantalla.encode("utf-8", errors="ignore")).hexdigest()
        if paso > 1 and huella_actual == huella_anterior and "cmd '" not in ultimo_feedback:
            conteo_atasco += 1
            alerta_atasco = f"ALERTA ATASCO ({conteo_atasco}/3): La pantalla NO cambio. Cambia de estrategia."
        else:
            conteo_atasco = 0
            alerta_atasco = ""
        huella_anterior = huella_actual

        if conteo_atasco >= 3:
            print("Freno anti-bucle activado: pantalla congelada 3 veces.")
            hablar("Pantalla bloqueada, detengo el bucle Vik.")
            trabajando = False
            continue

        es_complejo = any(p in (orden_actual + ultimo_feedback).lower() for p in (
            "programa", "codigo", "código", "script", "python", "crea", "web", "pagina", "página", "app", "error", "api", "automatiza"
        ))

        contexto_estado = (
            f"PASO {paso}/{max_pasos}\n"
            f"MEMORIA:\n{leer_memoria()}\n"
            f"PANTALLA ACTUAL:\n{pantalla[:1500]}\n"
            f"RESULTADO ACCION ANTERIOR:\n{ultimo_feedback[:1200]}\n"
            f"{alerta_atasco}"
        )

        mensajes_ia = [{"role": "system", "content": PERSONALIDAD}] + historial[-6:] + [{"role": "user", "content": contexto_estado}]

        try:
            bruto, motor = consultar_ia(mensajes_ia, es_complejo=es_complejo)
            print(f"[{motor}]")
            plan = extraer_json(bruto)
        except Exception as e:
            print(f"Fallo IA: {e}")
            hablar("Fallo de red, reintentando.")
            time.sleep(2)
            trabajando = False
            continue

        pensamiento = plan.get("pensamiento", "")
        respuesta_voz = plan.get("respuesta", "")
        acciones = plan.get("acciones", [])
        codigo = plan.get("codigo", "")
        seguir = bool(plan.get("seguir", False))

        if plan.get("buscar"):
            res_web = buscar_web(plan["buscar"])
            ultimo_feedback = f"Busqueda '{plan['buscar']}':\n{res_web}"
            seguir = True

        if plan.get("recordar"):
            guardar_memoria(plan["recordar"])

        if pensamiento: print(f"🧠 PENSAMIENTO: {pensamiento}")
        if acciones: print(f"⚡ ACCIONES A EJECUTAR: {acciones}")
        if respuesta_voz: print(f"🗣️ DICE: {respuesta_voz}")

        firma_accion = json.dumps(acciones, sort_keys=True)
        historial_acciones.append(firma_accion)
        if len(historial_acciones) >= 3 and historial_acciones[-1] == historial_acciones[-2] == historial_acciones[-3] and acciones:
            print("Freno anti-bucle: accion repetida 3 veces.")
            hablar("Estoy repitiendo lo mismo, paro aqui.")
            trabajando = False
            continue

        if acciones:
            resumen_ac = ", ".join(str(x.get("a")) for x in acciones)
            subprocess.Popen(["termux-toast", "-s", f"🤖 Rick: {resumen_ac}"], stderr=subprocess.DEVNULL)
            ultimo_feedback = ejecutar(acciones, codigo=codigo)
        if respuesta_voz:
            hablar(respuesta_voz)

        historial.append({"role": "assistant", "content": json.dumps({"respuesta": respuesta_voz, "acciones": acciones, "seguir": seguir}, ensure_ascii=False)})
        historial = historial[-8:]

        if not seguir or paso >= max_pasos:
            if paso >= max_pasos and seguir:
                hablar("Limite de pasos alcanzado, Vik.")
            trabajando = False
        else:
            time.sleep(1.0)

if __name__ == "__main__":
    iniciar_rick()
