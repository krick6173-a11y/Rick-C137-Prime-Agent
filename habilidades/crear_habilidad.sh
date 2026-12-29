#!/data/data/com.termux/files/usr/bin/bash
# Uso: bash crear_habilidad.sh nombre_sin_espacios "contenido_del_script"
NOMBRE="$1"
CODIGO="$2"
if [ -z "$NOMBRE" ] || [ -z "$CODIGO" ]; then
    echo "ERROR: Faltan argumentos (nombre y código)."
    exit 1
fi
ARCHIVO="$HOME/agente/habilidades/${NOMBRE}.sh"
printf "%s\n" "$CODIGO" > "$ARCHIVO"
chmod +x "$ARCHIVO"
echo "✅ Habilidad '$NOMBRE.sh' creada y activada en $ARCHIVO"
