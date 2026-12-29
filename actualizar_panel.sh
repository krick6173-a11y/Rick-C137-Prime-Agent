#!/data/data/com.termux/files/usr/bin/bash
ESTADO=${1:-"Listo y Protegido"}
BTN_HABLAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/hablar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"
BTN_ENFRIAR="am startservice --user 0 -n com.termux/com.termux.app.RunCommandService -a com.termux.RUN_COMMAND --es com.termux.RUN_COMMAND_PATH '/data/data/com.termux/files/home/agente/enfriar_ahora.sh' --ez com.termux.RUN_COMMAND_BACKGROUND true"

termux-notification \
  --id "rick_unico_oficial" \
  --title "🧪 Rick C-137 Prime" \
  --content "$ESTADO" \
  --ongoing \
  --priority high \
  --alert-once \
  --button1 "🎙️ HABLAR" \
  --button1-action "$BTN_HABLAR" \
  --button2 "❄️ ENFRIAR" \
  --button2-action "$BTN_ENFRIAR"
