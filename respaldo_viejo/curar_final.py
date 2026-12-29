import os, base64, py_compile

p = os.path.expanduser("~/agente/cerebro.py")
txt = open(p).read()

u_groq = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20vb3BlbmFpL3YxL2NoYXQvY29tcGxldGlvbnM=").decode()

# 1. Reparar URL de Groq exacta
lineas = []
for l in txt.splitlines():
    if "u_g =" in l:
        lineas.append(f'    u_g = "{u_groq}"')
    else:
        lineas.append(l)
txt = "\n".join(lineas) + "\n"

# 2. Inicializar accs y res_list antes del bucle para evitar UnboundLocalError
txt = txt.replace(
    '            for _ in range(2):',
    '            accs, res_list = [], []\n            for _ in range(2):'
)

tmp = p + ".tmp"
with open(tmp, "w", encoding="utf-8") as f:
    f.write(txt)
py_compile.compile(tmp, doraise=True)
os.replace(tmp, p)
print("CEREBRO CURADO Y VERIFICADO OK:", u_groq in open(p).read())
