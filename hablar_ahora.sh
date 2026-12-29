#!/data/data/com.termux/files/usr/bin/bash
# Boton HABLAR: abre la conversacion completa (escuchar -> pensar -> hablar).
# Si ya hay una conversacion activa, conversar.sh lo detecta y no abre otra.
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"
nohup bash "$D/conversar.sh" >>"$D/rick.log" 2>&1 &
exit 0
