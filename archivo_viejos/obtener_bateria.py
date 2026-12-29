import os
battery = os.popen("termux-battery-status").read()
print(battery)
