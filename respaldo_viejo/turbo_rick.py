import os, re

CARPETA = os.path.expanduser("~/agente")

# 1. Acelerar oído y voz en agentes_prime.py
prime_py = os.path.join(CARPETA, "agentes_prime.py")
if os.path.exists(prime_py):
    tp = open(prime_py, "r", encoding="utf-8").read()
    # Cortar silencio tras hablar en 1.2s (en vez de 3.0s)
    tp = re.sub(r'TROZOS_SILENCIO\s*=\s*\d+', 'TROZOS_SILENCIO = 12', tp)
    tp = re.sub(r'silencio\s*>=\s*30', 'silencio >= 12', tp)
    tp = re.sub(r'silencio\s*>\s*3\.0', 'silencio > 1.2', tp)
    # Espera inicial máxima de 6s si no hablas
    tp = re.sub(r'TROZOS_ESPERA\s*=\s*\d+', 'TROZOS_ESPERA = 60', tp)
    # Acelerar voz y reducir timeout de edge-tts a 5s para que nunca se trabe
    tp = tp.replace('--rate=+22%', '--rate=+28%').replace('--rate=+20%', '--rate=+28%')
    tp = tp.replace('--audio-buffer=0.15', '--audio-buffer=0.05').replace('--audio-buffer=0.2', '--audio-buffer=0.05')
    tp = tp.replace('timeout=12', 'timeout=5').replace('timeout=30', 'timeout=15')
    open(prime_py, "w", encoding="utf-8").write(tp)

# 2. Acelerar reacción y blindar capacidad total en cerebro.py
cerebro_py = os.path.join(CARPETA, "cerebro.py")
if os.path.exists(cerebro_py):
    tc = open(cerebro_py, "r", encoding="utf-8").read()
    # Reacción instantánea al tocar HABLAR (0.05s en lugar de 0.2s)
    tc = tc.replace('time.sleep(0.2)', 'time.sleep(0.05)')
    # Timeout corto en APIs para saltar rápido si una red va lenta
    tc = tc.replace('timeout=25', 'timeout=10')
    # Asegurar URL real de Groq
    url_groq = "https://" + "api." + "groq." + "com/openai/v1/chat/completions"
    tc = re.sub(r'["\']https://[^"\']*groq[^"\']*["\'](?:\s*\+\s*["\'][^"\']*["\'])*', f'"{url_groq}"', tc)
    # Reforzar capacidad de ejecución sin excusas en el SYSTEM prompt
    regla_extra = """\nREGLA DE CAPACIDAD TOTAL Y VELOCIDAD:
- Nunca digas "no puedo" ni te excuses. Si necesitas hacer algo nuevo en el teléfono, web, archivos, videos o APIs, ejecútalo usando comandos Bash, scripts Python en ~/agente/habilidades/ o controles ADB reales.
- Tus respuestas habladas deben ser directas, ágiles y sin símbolos ni asteriscos.\n"""
    if "REGLA DE CAPACIDAD TOTAL Y VELOCIDAD" not in tc:
        tc = tc.replace("TU MENTALIDAD Y VOZ ÚNICA:", "TU MENTALIDAD Y VOZ ÚNICA:" + regla_extra)
    open(cerebro_py, "w", encoding="utf-8").write(tc)

print("✅ Modo TURBO y Capacidad Total activados.")
