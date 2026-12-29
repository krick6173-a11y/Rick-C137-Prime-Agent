#!/data/data/com.termux/files/usr/bin/bash
# Boton FIN: cierra toda la conversacion (no sigue escuchando).
D="/data/data/com.termux/files/home/agente"
mkdir -p "$D/trabajo"
touch "$D/trabajo/parar_sesion.flag"
touch "$D/trabajo/parar.flag"
