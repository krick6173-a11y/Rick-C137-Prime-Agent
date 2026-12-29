import os, subprocess, datetime
def log(m):
    t=datetime.datetime.now().isoformat()
    l=f"{t} {m}"
    print(l)
    open('log_acciones.txt','a').write(l+'\n')
log('control_telefono iniciado PASO26')
try:
    log('GIT '+subprocess.run(['git','-C','publicacion_github','log','--oneline','-1'],capture_output=True,text=True).stdout.strip())
except Exception as e:
    log('GIT ERR '+str(e))
log('HABILIDADES '+','.join(sorted(os.listdir('habilidades'))))
log('PROYECTOS '+','.join(sorted(os.listdir('proyectos'))))
try:
    log('ADB '+subprocess.run(['adb','devices'],capture_output=True,text=True).stdout.replace(chr(10),' | '))
except Exception as e:
    log('ADB ERR '+str(e))
