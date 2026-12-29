import sys, os
sys.path.insert(0, "/data/data/com.termux/files/home/agente")
from habilidades import buscar_web

q = " ".join(sys.argv[1:]) or "clima Riberalta Bolivia"
print(buscar_web(q))
