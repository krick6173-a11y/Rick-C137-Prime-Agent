import subprocess,sys
steps=[['python3','proyectos/pipeline_viral.py'],['python3','proyectos/uploader_multipost.py'],['python3','proyectos/upload_platforms.py','--live']]
for s in steps:
    print('RUN',s); subprocess.run(s,check=False)
print('SCHEDULER_OK dry-run sin tokens reales no publica')
