import os
p = os.path.expanduser("~/agente/cerebro.py")
t = open(p).read()
open(p + ".bak", "w").write(t)

def cambiar(viejo, nuevo):
    global t
    if viejo not in t:
        print("NO ENCONTRADO:", viejo[:50])
        return
    t = t.replace(viejo, nuevo, 1)
    print("ok")

REGLAS = '''
PERSONALIDAD += """
COMO TRABAJAR (genio rapido):
- Prefiere comandos directos sobre tocar pantalla: "am start -a android.intent.action.VIEW -d URL" abre sitios, "input text", "input keyevent 66" (Enter), "input swipe".
- Los comandos adb shell se escriben SIN la palabra adb: {"a":"comando","cmd":"input keyevent 66"}.
- Planea la tarea completa y manda VARIOS pasos juntos en "acciones" en una sola respuesta.
- Mira Pantalla y las ultimas acciones: nunca repitas algo que no cambio nada; prueba otra ruta.
- Cuando la meta este cumplida pon seguir false y di el resultado en 10 palabras. Mientras falte algo pon seguir true.
"""
'''

cambiar("def consultar_ia(", REGLAS + "\ndef consultar_ia(")
cambiar("timeout=15)", "timeout=30)")
cambiar('            cmd = str(ac["cmd"])\n', '            cmd = str(ac["cmd"])\n            if cmd.startswith(("input ", "monkey ", "screencap", "uiautomator", "pm ", "dumpsys", "settings ")): cmd = "adb shell " + cmd\n')
cambiar("    hablar(resp)\n", "    if not seguir or not acciones: hablar(resp)\n")
cambiar('historial, auto_objetivo = [], ""', 'historial, auto_objetivo = [], ""\nmeta, pasos, hechas = "", 0, []')
cambiar('        print("Vik:", frase)\n', '        print("Vik:", frase)\n        meta, pasos, hechas = frase, 0, []\n')
cambiar('auto_objetivo = f"Continua objetivo: {frase}. Revisa resultado y completa siguiente paso."', 'pasos += 1\n            firma = json.dumps(acciones, sort_keys=True)\n            hechas.append(firma)\n            if pasos >= 25 or hechas.count(firma) >= 3:\n                hablar("Me trabe. Dime que sigue.")\n            else:\n                auto_objetivo = f"META: {meta}. Pasos hechos: {pasos}. Ultimas acciones: {hechas[-3:]}. Revisa la pantalla y haz lo que falta, sin repetir lo que no funciono."')
cambiar("time.sleep(1.5)", "time.sleep(0.8)")
cambiar("        time.sleep(0.7)\n", "        time.sleep(0.5)\n")
open(p, "w").write(t)
