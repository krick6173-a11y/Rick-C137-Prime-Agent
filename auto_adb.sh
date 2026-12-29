#!/data/data/com.termux/files/usr/bin/bash
if adb devices | grep -qE "192\.168\..*:5555[[:space:]]+device"; then
    exit 0
fi
IP=$(ip route get 1.1.1.1 2>/dev/null | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')
if [ -n "$IP" ]; then
    adb connect "${IP}:5555" >/dev/null 2>&1
fi
