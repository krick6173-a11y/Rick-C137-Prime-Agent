#!/data/data/com.termux/files/usr/bin/bash
# Arregla permisos, el botón del widget y el arranque de Rick.
# Uso: bash ~/agente/instalar_widget.sh
D="/data/data/com.termux/files/home/agente"
S="$HOME/.shortcuts"
B="$HOME/.termux/boot"

# 1. Permisos de ejecución (GitHub no los guarda, git pull los borra).
chmod +x "$D"/*.sh "$D"/habilidades/*.sh 2>/dev/null

# 2. Widget: un solo atajo, archivo real (no symlink).
mkdir -p "$S" "$B"
rm -f "$S/Hablar_con_Rick" "$S/Rick" "$S/Rick Hablar"
cat > "$S/Hablar_con_Rick" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
bash /data/data/com.termux/files/home/agente/hablar_ahora.sh
EOF
chmod +x "$S/Hablar_con_Rick"

# 3. Arranque: un solo script.
rm -f "$B/iniciar_rick.sh"
cat > "$B/rick_boot.sh" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
bash /data/data/com.termux/files/home/agente/actualizar_panel.sh "✅ Rick listo"
EOF
chmod +x "$B/rick_boot.sh"

# 4. Refrescar notificación.
bash "$D/actualizar_panel.sh" "✅ Listo"

echo "Permisos, widget y arranque listos."
echo "--- ~/.shortcuts ---"
ls -la "$S"
echo "--- ~/.termux/boot ---"
ls -la "$B"
