#!/data/data/com.termux/files/usr/bin/bash
cd /data/data/com.termux/files/home/agente/publicacion_github
while true; do python3 proyectos/master_system.py; python3 proyectos/dashboard.py; python3 proyectos/audit_final.py; sleep 86400; done
