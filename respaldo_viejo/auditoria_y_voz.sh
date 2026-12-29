#!/data/data/com.termux/files/usr/bin/bash

echo "=== 1. LIMPIANDO PROCESOS DUPLICADOS ==="
# Mostrar qué procesos de Rick o de voz están corriendo antes de limpiar
ps -ef | grep -E "python|cerebro|hablar|tts|espeak|mpv|play" | grep -v grep

# Matar procesos duplicados de audio y instancias viejas de cerebro.py
pkill -f "termux-tts-speak" 2>/dev/null
pkill -f "espeak" 2>/dev/null
pkill -f "mpv" 2>/dev/null
pkill -f "cerebro.py" 2>/dev/null
sleep 1

echo -e "\n=== 2. BUSCANDO POR QUÉ HABÍA DOS VOCES ==="
# Revisar en todos los scripts dónde se llama a funciones de voz o TTS
grep -rnE "tts|speak|espeak|mpv|say|voz|hablar" ~/agente/ ~/.shortcuts/ 2>/dev/null

echo -e "\n=== 3. REVISANDO ESTADO REAL Y LÍMITES DEL SISTEMA ==="
echo "--- ADB ---"
adb devices 2>/dev/null || echo "ADB no disponible"

echo "--- HABILIDADES INSTALADAS ---"
ls -la ~/agente/habilidades/ 2>/dev/null || echo "Sin carpeta habilidades"

echo "--- APIS Y CLAVES CONFIGURADAS (solo nombres de variables) ---"
grep -rnE "API_KEY|GROQ|OPENROUTER|NVIDIA|TOKEN" ~/agente/ 2>/dev/null | sed 's/=.*/=***OCULTO***/'

echo "--- ARCHIVOS EN ~/agente ---"
ls -la ~/agente/

echo -e "\n=== 4. PROBANDO UNA SOLA VOZ ==="
termux-tts-speak "Prueba de voz única. Procesos duplicados eliminados."
