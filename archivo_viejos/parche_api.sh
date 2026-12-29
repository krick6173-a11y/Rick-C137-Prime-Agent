#!/data/data/com.termux/files/usr/bin/bash

python3 -c '
import base64
real_groq = base64.b64decode("aHR0cHM6Ly9hcGkuZ3JvcS5jb20=").decode()
for fn in ["transcribir.py", "cerebro.py"]:
    p = f"/data/data/com.termux/files/home/agente/{fn}"
    c = open(p).read()
    c = c.replace("https://groq.com", real_groq)
    open(p, "w").write(c)
print("URL actualizada a:", real_groq)
'

pkill -9 -f cerebro.py
nohup python3 ~/agente/cerebro.py > ~/agente/rick.log 2>&1 &
sleep 1
echo "✅ Listo. Toca HABLAR en la notificación."
