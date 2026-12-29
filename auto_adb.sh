#!/data/data/com.termux/files/usr/bin/bash
# Intenta conectar ADB inalámbrico al propio teléfono.
adb disconnect emulator-5554 >/dev/null 2>&1
if adb devices | grep -qE "^[^[:space:]]+[[:space:]]+device$"; then
    exit 0
fi
IP=$(ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src"){print $(i+1); exit}}')
for host in "$IP" "127.0.0.1"; do
    [ -z "$host" ] && continue
    timeout 4 adb connect "${host}:5555" >/dev/null 2>&1
    if adb devices | grep -qE "^[^[:space:]]+[[:space:]]+device$"; then
        exit 0
    fi
done
exit 1
