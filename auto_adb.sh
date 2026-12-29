#!/data/data/com.termux/files/usr/bin/bash
# Intenta conectar ADB inalambrico al propio telefono.
D="/data/data/com.termux/files/home/agente"
adb disconnect emulator-5554 >/dev/null 2>&1

serial_real() {
    adb devices 2>/dev/null | awk 'NR>1 && $2=="device" && $1 !~ /^emulator-/ {print $1; exit}'
}

conectado() {
    local s
    s=$(serial_real)
    [ -z "$s" ] && return 1
    timeout 6 adb -s "$s" shell echo ok 2>/dev/null | tr -d '\r' | grep -q "^ok$"
}

probar() {
    local host="$1"
    [ -z "$host" ] && return 1
    timeout 5 adb connect "$host" >/dev/null 2>&1
    conectado
}

conectado && exit 0

# 1. Direccion guardada (de conectar_adb.sh o de .env).
for f in "$D/trabajo/adb_addr.txt" "$D/.env"; do
    [ -f "$f" ] || continue
    if [ "$f" = "$D/.env" ]; then
        host=$(grep -E "^ADB=" "$D/.env" 2>/dev/null | tail -1 | cut -d= -f2- | tr -d "\"' ")
    else
        host=$(head -1 "$f" 2>/dev/null | tr -d "\"' ")
    fi
    probar "$host" && exit 0
done

# 2. Descubrir por mDNS (Depuracion inalambrica activa, mismo WiFi).
for host in $(adb mdns services 2>/dev/null | awk '/_adb-tls-connect/ {print $3}'); do
    probar "$host" && exit 0
done

# 3. Puertos tipicos en local y en la IP local.
IP=$(ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src"){print $(i+1); exit}}')
for host in "$IP" "127.0.0.1" "localhost"; do
    [ -z "$host" ] && continue
    for p in 5555 5556 5557 5554; do
        probar "${host}:${p}" && exit 0
    done
done
exit 1
