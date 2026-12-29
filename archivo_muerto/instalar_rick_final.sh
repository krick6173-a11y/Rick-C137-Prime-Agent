#!/data/data/com.termux/files/usr/bin/bash

echo "🛑 1. Deteniendo procesos viejos y limpiando notificaciones..."
pkill -f cerebro.py 2>/dev/null
pkill -f vigilante.sh 2>/dev/null
termux-notification-remove rick_prime_id 2>/dev/null

mkdir -p ~/agente/backups
mkdir -p ~/.shortcuts

echo "🛡️ 2. Creando módulo de edición segura (editar_seguro.py)..."
cat << 'PYEOF' > ~/agente/editar_seguro.py
import os, shutil, py_compile, datetime

def guardar_con_proteccion(ruta_destino, nuevo_codigo):
    if os.path.exists(ruta_destino):
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre = os.path.basename(ruta_destino)
        shutil.copy2(ruta_destino, f"{os.path.expanduser('~/agente/backups')}/{nombre}.{ts}.bak")
    
    ruta_temp = ruta_destino + ".tmp"
    with open(ruta_temp, "w", encoding="utf-8") as f:
        f.write(nuevo_codigo)
    
    try:
        py_compile.compile(ruta_temp, doraise=True)
        os.replace(ruta_temp, ruta_destino)
        return True, "Código verificado y guardado con éxito."
    except Exception as e:
        if os.path.exists(ruta_temp):
            os.remove(ruta_temp)
        return False, f"Bloqueado por error de sintaxis: {e}"
PYEOF

echo "🌡️ 3. Creando protector térmico y de salud (sistema_salud.py)..."
cat << 'PYEOF' > ~/agente/sistema_salud.py
import subprocess, json

def verificar_salud():
    try:
        out = subprocess.getoutput("termux-battery-status")
        datos = json.loads(out)
        temp = float(datos.get("temperature", 30.0))
        bat = int(datos.get("percentage", 50))
        if temp >= 38.5:
            return False, f"ALERTA TÉRMICA: {temp}°C. Pausando tareas pesadas."
        if bat <= 12 and datos.get("status") != "CHARGING":
            return False, f"BATERÍA CRÍTICA: {bat}%. Modo ahorro."
        return True, f"Óptimo ({temp}°C | {bat}%)"
    except Exception:
        return True, "Sensor no disponible, operando con precaución."
PYEOF

echo "🎙️ 4. Configurando botón HABLAR y Widget (hablar_ahora.sh)..."
cat << 'SHEOF' > ~/agente/hablar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
ORDEN=$(termux-speech-to-text)
if [ -n "$ORDEN" ]; then
    termux-toast "Rick recibió: $ORDEN"
    python3 ~/agente/cerebro.py --orden "$ORDEN" >> ~/agente/rick.log 2>&1 &
else
    termux-toast "No escuché nada, intenta de nuevo."
fi
SHEOF
chmod +x ~/agente/hablar_ahora.sh

# Limpiar widgets viejos y dejar solo Hablar_con_Rick
rm -f ~/.shortcuts/*
ln -sf ~/agente/hablar_ahora.sh ~/.shortcuts/Hablar_con_Rick
chmod +x ~/.shortcuts/Hablar_con_Rick

echo "❄️ 5. Configurando botón ENFRIANDO (enfriar_ahora.sh)..."
cat << 'SHEOF' > ~/agente/enfriar_ahora.sh
#!/data/data/com.termux/files/usr/bin/bash
pkill -f "cerebro.py --orden" 2>/dev/null
termux-toast "❄️ Rick en modo enfriamiento. Procesos pausados."
bash ~/agente/actualizar_panel.sh "ENFRIANDO (Pausado)"
SHEOF
chmod +x ~/agente/enfriar_ahora.sh

echo "📲 6. Configurando barra de notificación única con botones..."
cat << 'SHEOF' > ~/agente/actualizar_panel.sh
#!/data/data/com.termux/files/usr/bin/bash
ESTADO=${1:-"Activo y Protegido"}
termux-notification \
  --id "rick_prime_id" \
  --title "🧪 Rick C-137 Prime" \
  --content "Estado: $ESTADO" \
  --ongoing \
  --priority high \
  --button1 "🎙️ HABLAR" \
  --button1-action "bash ~/agente/hablar_ahora.sh" \
  --button2 "❄️ ENFRIANDO" \
  --button2-action "bash ~/agente/enfriar_ahora.sh"
SHEOF
chmod +x ~/agente/actualizar_panel.sh

echo "🧠 7. Verificando núcleo cerebro.py..."
if [ ! -f ~/agente/cerebro.py ]; then
cat << 'PYEOF' > ~/agente/cerebro.py
import sys, os, argparse
sys.path.append(os.path.expanduser("~/agente"))
from sistema_salud import verificar_salud
import editar_seguro

parser = argparse.ArgumentParser()
parser.add_argument("--orden", type=str, default="")
args = parser.parse_args()

sano, msg_salud = verificar_salud()
if not sano:
    os.system(f'bash ~/agente/actualizar_panel.sh "{msg_salud}"')
    sys.exit(0)

if args.orden:
    os.system(f'bash ~/agente/actualizar_panel.sh "Ejecutando: {args.orden[:25]}..."')
    # Aquí Rick procesa la orden protegido
    os.system(f'termux-tts-speak "Entendido. Procesando orden con protección activa."')
    os.system(f'bash ~/agente/actualizar_panel.sh "Activo ({msg_salud})"')
PYEOF
fi

bash ~/agente/actualizar_panel.sh "Listo y Protegido"
echo "✅ ¡INSTALACIÓN COMPLETADA! Revisa tu barra de notificaciones."
