import json, csv, subprocess, shutil
from pathlib import Path
from datetime import datetime, timezone
base=Path('proyectos/output_pack')
videos=base/'videos'; meta=base/'metadata'; videos.mkdir(parents=True, exist_ok=True); meta.mkdir(parents=True, exist_ok=True)
src=base/'content_pack.json'
data=json.loads(src.read_text()) if src.exists() else []
posts=data if isinstance(data,list) else data.get('posts',[])
if not posts and (base/'upload_queue.json').exists():
    q=json.loads((base/'upload_queue.json').read_text()); posts=q if isinstance(q,list) else q.get('queue',[])
ffmpeg=shutil.which('ffmpeg')
rows=[]
for i,p in enumerate(posts):
    title=p.get('title','Untitled'); platform=p.get('platform','YouTube'); niche=p.get('niche','finance'); rpm=p.get('rpm','$15-40')
    safe=''.join(c if c.isalnum() else '_' for c in title)[:40]
    vid=videos/f'{i+1:02d}_{platform}_{safe}.mp4'
    if ffmpeg:
        subprocess.run([ffmpeg,'-y','-f','lavfi','-i','color=c=black:s=1080x1920:d=3','-c:v','libx264','-pix_fmt','yuv420p',str(vid)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if not vid.exists():
        txt=vid.with_suffix('.storyboard.txt'); txt.write_text(title+'\n'+platform+' '+niche+' '+str(rpm)+'\nHook: stop scrolling, save money today.\nCTA: follow for daily money tips.'); vid=txt
    md={'title':title,'platform':platform,'niche':niche,'rpm':rpm,'file':str(vid),'status':'DRY_RUN','needs':['YOUTUBE_ACCESS_TOKEN','TIKTOK_ACCESS_TOKEN','META_ACCESS_TOKEN'],'description':title+' #money #finance #insurance #usa #uk','cta':'Follow Money Mistakes to Avoid'}
    (meta/f'{i+1:02d}_{platform}.json').write_text(json.dumps(md,indent=2))
    rows.append([i+1,platform,niche,title,rpm,str(vid),'DRY_RUN',datetime.now(timezone.utc).isoformat()])
with open(base/'upload_log.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['id','platform','niche','title','rpm','file','status','ts']); w.writerows(rows)
print('OK posts',len(rows),'ffmpeg',bool(ffmpeg))
