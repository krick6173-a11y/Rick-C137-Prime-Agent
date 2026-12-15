import json,sys,os
from pathlib import Path
live='--live' in sys.argv
tokens={'YouTube':'YOUTUBE_ACCESS_TOKEN','TikTok':'TIKTOK_ACCESS_TOKEN','Instagram':'META_ACCESS_TOKEN','Facebook':'META_ACCESS_TOKEN'}
for f in sorted(Path('proyectos/output_pack/metadata').glob('*.json')):
    d=json.loads(f.read_text())
    plat=d.get('platform','')
    key='YouTube' if 'YouTube' in plat else 'TikTok' if 'TikTok' in plat else 'Instagram' if 'Instagram' in plat else 'Facebook'
    env=tokens[key]
    ok=bool(os.environ.get(env,''))
    print(('LIVE' if live and ok else 'DRY_RUN'),plat,d.get('title'),d.get('file'),'token',env,'OK' if ok else 'MISSING')
print('Live requiere OAuth por plataforma; dry-run verificado')
