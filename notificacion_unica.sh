#!/data/data/com.termux/files/usr/bin/bash
termux-notification \
  --id "rick_unico" \
  --title "🧪 Rick C-137 + Prime" \
  --content "Toca HABLAR para dar una orden." \
  --ongoing \
  --priority high \
  --button1 "🎙️ HABLAR" \
  --button1-action "bash $HOME/agente/hablar_ahora.sh"
