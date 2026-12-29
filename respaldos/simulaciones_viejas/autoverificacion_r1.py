import subprocess,pathlib
print('RICK C137 PRIME SELFCHECK')
print(subprocess.run(['git','log','--oneline','-3'],capture_output=True,text=True).stdout)
print([p.name for p in pathlib.Path('.').iterdir()][:20])
print('OK')
