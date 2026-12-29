#!/data/data/com.termux/files/usr/bin/bash

echo "🧹 1. Eliminando notificación fantasma de Termux:API..."
# Intentar borrar por ADB si está activo, o forzando reinicio limpio de la notificación
adb shell am force-stop com.termux.api 2>/dev/null
sleep 1

# Volver a lanzar ÚNICAMENTE la notificación oficial de Rick
bash ~/agente/actualizar_panel.sh "Listo y Protegido (Español)"

echo ""
echo "=================================================="
echo "🔍 RADIOGRAFÍA ACTUAL DE RICK (QUÉ TIENE Y QUÉ FALTA)"
echo "=================================================="

echo "1️⃣ CLAVES API EN ~/agente/.env:"
if [ -f ~/agente/.env ]; then
    grep -E "KEY|TOKEN|API" ~/agente/.env | sed 's/=.*/=***CONFIGURADA***/'
else
    echo "   ❌ No existe ~/agente/.env"
fi

echo ""
echo "2️⃣ ESTADO DE CONEXIÓN ADB (Control de Pantalla):"
bash ~/agente/auto_adb.sh
adb devices

echo ""
echo "3️⃣ PRUEBA DE VOZ Y MICRÓFONO:"
which termux-tts-speak termux-microphone-record termux-speech-to-text

echo ""
echo "4️⃣ ARCHIVOS Y HABILIDADES EN ~/agente:"
ls -lh ~/agente/*.py ~/agente/*.sh 2>/dev/null

echo ""
echo "5️⃣ ÚLTIMO REGISTRO DE ACTIVIDAD (rick.log):"
tail -n 10 ~/agente/rick.log 2>/dev/null
echo "=================================================="
