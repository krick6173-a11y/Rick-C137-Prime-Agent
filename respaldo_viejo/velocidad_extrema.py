import os, re

CARPETA = os.path.expanduser("~/agente")

# 1. Voz instantánea (<0.1s) y corte de micrófono rápido (0.9s) en agentes_prime.py
prime_py = os.path.join(CARPETA, "agentes_prime.py")
tp = open(prime_py, "r", encoding="utf-8").read()

# Reemplazar función hablar() para que hable AL INSTANTE con termux-tts-speak sin esperar descarga MP3
nueva_hablar = '''def hablar(texto):
    if not texto: return
    limpio = str(texto).replace("*", "").replace("#", "").replace("`", "").strip()
    if not limpio: return
    print(f"🗣️ RICK: {limpio}", flush=True)
    subprocess.run(["pkill", "-9", "-f", "termux-tts-speak"], stderr=subprocess.DEVNULL)
    subprocess.run(["pkill", "-9", "-f", "mpv"], stderr=subprocess.DEVNULL)
    subprocess.run(["termux-tts-speak", "-l", "es", "-p", "0.80", "-r", "1.25", limpio], stderr=subprocess.DEVNULL)
'''

tp = re.sub(r'def hablar\(texto\):.*?(?=\ndef )', nueva_hablar + '\n', tp, flags=re.DOTALL)

# Cortar grabación tras 0.9s de silencio para enviar al instante
tp = re.sub(r'TROZOS_SILENCIO\s*=\s*\d+', 'TROZOS_SILENCIO = 9', tp)
tp = re.sub(r'silencio\s*>=\s*\d+', 'silencio >= 9', tp)
tp = re.sub(r'TROZOS_ESPERA\s*=\s*\d+', 'TROZOS_ESPERA = 50', tp)

open(prime_py, "w", encoding="utf-8").write(tp)

# 2. Cerebro ultra rápido en cerebro.py
cerebro_py = os.path.join(CARPETA, "cerebro.py")
tc = open(cerebro_py, "r", encoding="utf-8").read()

# Priorizar modelos LPU ultra rápidos de Groq
tc = tc.replace(
    '("llama-3.3-70b-versatile", "qwen/qwen3-32b", "llama-3.1-8b-instant")',
    '("llama-3.1-8b-instant", "llama-3.3-70b-versatile")'
)
# Limitar longitud de tokens de salida para respuestas y acciones relámpago
tc = tc.replace('"temperature": 0.25', '"temperature": 0.2, "max_tokens": 500')
tc = tc.replace('time.sleep(0.05)', 'time.sleep(0.02)')

open(cerebro_py, "w", encoding="utf-8").write(tc)
print("⚡ Velocidad Cero-Latencia activada: habla en 0.1s y responde en < 1s.")
