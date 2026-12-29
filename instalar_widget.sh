#!/data/data/com.termux/files/usr/bin/bash
# Arregla permisos, el botón del widget y el arranque de Rick.
# Uso: bash ~/agente/instalar_widget.sh
D="/data/data/com.termux/files/home/agente"
S="$HOME/.shortcuts"
B="$HOME/.termux/boot"

# 1. Permisos de ejecución (GitHub no los guarda, git pull los borra).
chmod +x "$D"/*.sh "$D"/habilidades/*.sh 2>/dev/null

# 2. Detener procesos viejos que se reactivan solos (watchdog, ojo continuo, etc.).
pkill -9 -f "watchdog.sh" 2>/dev/null
pkill -9 -f "ojo_continuo.sh" 2>/dev/null
pkill -9 -f "guardian_autonomo.sh" 2>/dev/null
pkill -9 -f "conversar.sh" 2>/dev/null
pkill -9 -f "escuchar_3s.py" 2>/dev/null
pkill -9 -f "cerebro.py" 2>/dev/null
termux-microphone-record -q 2>/dev/null
rm -f "$D/trabajo/parar.flag" "$D/trabajo/parar_sesion.flag" "$D/trabajo/orden_voz.txt" "$D/bloqueo.lock"

# 3. Widget: un solo atajo, archivo real (no symlink).
mkdir -p "$S" "$B"
rm -f "$S/Hablar_con_Rick" "$S/Rick" "$S/Rick Hablar"
cat > "$S/Hablar_con_Rick" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
bash /data/data/com.termux/files/home/agente/hablar_ahora.sh
EOF
chmod +x "$S/Hablar_con_Rick"

# 4. Arranque: un solo script y borrar los viejos que lanzaban bucles.
for f in "$B"/*.sh; do
    [ -f "$f" ] || continue
    [ "$(basename "$f")" = "rick_boot.sh" ] && continue
    if grep -qiE "cerebro|escuchar|hablar_ahora|conversar|watchdog|ojo_continuo|rick" "$f" 2>/dev/null; then
        rm -f "$f"
    fi
done
rm -f "$B/iniciar_rick.sh"
cat > "$B/rick_boot.sh" <<'EOF'
#!/data/data/com.termux/files/usr/bin/bash
termux-wake-lock
bash /data/data/com.termux/files/home/agente/actualizar_panel.sh "✅ Rick listo"
EOF
chmod +x "$B/rick_boot.sh"

# 5. Refrescar notificación.
bash "$D/actualizar_panel.sh" "✅ Listo"

echo "Permisos, widget y arranque listos."
echo "--- ~/.shortcuts ---"
ls -la "$S"
echo "--- ~/.termux/boot ---"
ls -la "$B"
