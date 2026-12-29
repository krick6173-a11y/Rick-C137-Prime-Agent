#!/data/data/com.termux/files/usr/bin/bash
adb devices | grep -w "device" >/dev/null && exit 0

# Intentar conectar por localhost (funciona incluso en Modo Avión si el puerto está activo)
for host in 127.0.0.1 192.168.1.4; do
    adb connect "$host:5555" >/dev/null 2>&1 && exit 0
    for p in $(ss -tlpn 2>/dev/null | grep -oE ':[3-4][0-9]{4}' | tr -d ':'); do
        adb connect "$host:$p" >/dev/null 2>&1 && exit 0
    done
done
