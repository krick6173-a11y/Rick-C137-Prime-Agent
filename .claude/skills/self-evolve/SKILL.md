---
name: self-evolve
description: Rick detecta sus propios errores, propone un parche, lo aplica con respaldo y verifica que compila.
---

# Self-evolve — Rick se repara solo

Úsalo cuando `log.txt` o `memoria.json` muestren un error repetido, o cuando Vik diga
"Rick, mejora eso" / "arregla eso".

## Pasos

1. **Leer el error**
   ```bash
   tail -n 30 ~/agente/log.txt
   python -c "import json;print(json.dumps(json.load(open('/data/data/com.termux/files/home/agente/memoria.json'))['errores'][-5:], indent=1, ensure_ascii=False))"
   ```

2. **Identificar el archivo culpable** (`cerebro.py`, `agentes.py`, `oido_bg.py`, `memoria.py`, `sugerir.py`).

3. **Respaldar antes de tocar nada**
   ```python
   from autoevolucion import versionar_archivos
   print(versionar_archivos())
   ```

4. **Aplicar el parche con verificación**
   ```python
   from autoevolucion import aplicar_parche
   ok, msg = aplicar_parche("agentes.py", nuevo_codigo)
   print(ok, msg)
   ```
   Si `ok` es False, el archivo ya se restauró solo al último respaldo.

5. **Probar**
   ```bash
   python -m py_compile ~/agente/*.py
   python ~/agente/probar_cerebros.py
   ```

6. **Registrar en memoria**
   ```python
   from memoria import guardar_conversacion
   guardar_conversacion("auto-evolucion", "parche aplicado: <resumen>", [])
   ```

7. **Avisar a Vik en voz alta**
   ```bash
   termux-tts-speak -l es "Rick se actualizo solo"
   ```

## Reglas
- Nunca editar código sin respaldo previo (`autoevolucion.crear_respaldo`).
- Si el parche no compila, NO forzar: restaurar y avisar.
- Si el mismo error vuelve 3 veces, avisar a Vik y parar (no loop infinito).
- Responder siempre en español, de forma clara y directa.
