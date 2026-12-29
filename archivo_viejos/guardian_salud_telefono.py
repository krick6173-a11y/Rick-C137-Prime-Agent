import os
import time
while True:
    temp = os.popen("termux-sensor -s temperature -n 1").read()
    if float(temp) > 40:
        os.system("termux-toast ¡Alerta de temperatura!")
    time.sleep(60)
