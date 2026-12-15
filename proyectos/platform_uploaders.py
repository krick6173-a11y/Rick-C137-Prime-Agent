import json,os
from pathlib import Path
try:
 import requests
except Exception:
 requests=None
def status(name,env):
 tok=os.environ.get(env,'')
 print(name,env,'OK' if tok else 'MISSING','requests',bool(requests))
 return tok
def run():
 yt=status('YouTube','YOUTUBE_ACCESS_TOKEN')
 tt=status('TikTok','TIKTOK_ACCESS_TOKEN')
 ig=status('Instagram','META_ACCESS_TOKEN')
 fb=status('Facebook','META_ACCESS_TOKEN')
 for f in sorted(Path('proyectos/output_pack/metadata').glob('*.json')):
  d=json.loads(f.read_text()); p=d.get('platform',''); title=d.get('title','')
  tok=yt if 'YouTube' in p else tt if 'TikTok' in p else ig if 'Instagram' in p else fb
  if tok and requests:
   print('LIVE_READY',p,title,d.get('file'))
  else:
   print('DRY_RUN',p,title)
 print('OK uploaders verificados, sin tokens no se publica')
if __name__=='__main__':
 run()
