import os, time, subprocess

D = os.path.expanduser("~/agente")
T = os.path.join(D, "trabajo")
print("=== INICIANDO PRUEBA CONJUNTA ===")

# 1. Probar ojos en vivo
v = os.path.join(T, "vista_viva.txt")
print("1. Ojos:", os.path.exists(v), os.path.getsize(v) if os.path.exists(v) else 0, "bytes")

# 2. Probar cerebro enviando orden directa sin esperar boton
f_ord = os.path.join(T, "orden_lista.txt")
open(f_ord, "w").write("Hola Rick, responde en una frase corta si me escuchas y ves mi pantalla")
print("2. Orden enviada a cerebro.py...")

time.sleep(5)
log = open(os.path.join(D, "rick.log")).readlines()[-6:]
print("3. Respuesta en log:")
print("".join(log))
