#!/data/data/com.termux/files/usr/bin/bash
ESTADO=${1:-"Listo y Protegido"}
BTN_HABLAR="bash /data/data/com.termux/files/home/agente/hablar_ahora.sh"

termux-notification \
  --id "rick_unico" \
  --title "🧪 Rick C-137 Prime" \
  --content "$ESTADO" \
  --ongoing \
  --priority high \
  --alert-once \
  --button1 "🎙️ HABLAR" \
  --button1-action "$BTN_HABLAR" \
  --button2 "⏹ FIN" \
  --button2-action "bash /data/data/com.termux/files/home/agente/parar_sesion.sh"
