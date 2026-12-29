#!/data/data/com.termux/files/usr/bin/bash
DEST="$HOME/agente/trabajo/vista_viva.txt"
DEV="192.168.1.3:5555"

while true; do
    if adb devices | grep -q "$DEV.*device"; then
        adb -s "$DEV" exec-out uiautomator dump /dev/tty 2>/dev/null | \
        python3 -c '
import sys, re, xml.etree.ElementTree as ET
raw = sys.stdin.read()
i = raw.find("<hierarchy")
if i != -1:
    try:
        root = ET.fromstring(raw[i:raw.rfind(">")+1])
        out = []
        for n in root.iter("node"):
            txt = (n.attrib.get("text") or n.attrib.get("content-desc") or "").strip()
            b = n.attrib.get("bounds","")
            if txt and b:
                nums = list(map(int, re.findall(r"\d+", b)))
                if len(nums)==4:
                    cx, cy = (nums[0]+nums[2])//2, (nums[1]+nums[3])//2
                    out.append(f"[{cx},{cy}] {txt}")
        print("\n".join(out[:45]))
    except Exception:
        pass
' > "${DEST}.tmp" && mv "${DEST}.tmp" "$DEST"
    fi
    sleep 0.8
done
