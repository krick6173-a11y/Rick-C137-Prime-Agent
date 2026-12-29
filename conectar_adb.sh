#!/data/data/com.termux/files/usr/bin/bash
# Conecta ADB inalambrico al telefono para dar control total a Rick.
# Uso: bash ~/agente/conectar_adb.sh
D="/data/data/com.termux/files/home/agente"

echo "=== Conectar ADB inalambrico (control total) ==="

if adb devices 2>/dev/null | grep -qE "^[^[:space:]]+[[:space:]]+device$"; then
    adb devices
    echo "ADB ya conectado."
    exit 0
fi

if bash "$D/auto_adb.sh"; then
    adb devices
    echo "ADB conectado automaticamente."
    exit 0
fi

echo
echo "No conecto solo. Sigue esto en el telefono:"
echo "1. Ajustes -> Opciones de desarrollador -> Depuracion inalambrica (activar)."
echo "2. Toca 'Vincular dispositivo con codigo'."
echo "   Anota la IP:PUERTO y el codigo de 6 digitos."
echo
read -r -p "IP:PUERTO de vinculacion (ej 192.168.1.5:37881): " PAR
read -r -p "Codigo de 6 digitos: " COD
if [ -n "$PAR" ] && [ -n "$COD" ]; then
    adb pair "$PAR" "$COD"
fi

echo
echo "3. Vuelve a la pantalla de Depuracion inalambrica."
echo "   Abajo aparece 'IP:PUERTO' (otro puerto distinto al de vinculacion)."
echo
read -r -p "IP:PUERTO de conexion (ej 192.168.1.5:41235): " CON
if [ -n "$CON" ]; then
    adb connect "$CON"
    if adb devices 2>/dev/null | grep -qE "^[^[:space:]]+[[:space:]]+device$"; then
        mkdir -p "$D/trabajo"
        echo "$CON" > "$D/trabajo/adb_addr.txt"
        echo "ADB conectado y guardado: $CON"
        adb devices
        exit 0
    fi
fi

echo "No se pudo conectar. Revisa que la IP y el puerto sean los de la pantalla."
echo "Si el telefono se reinicia, activa otra vez la Depuracion inalambrica."
exit 1
