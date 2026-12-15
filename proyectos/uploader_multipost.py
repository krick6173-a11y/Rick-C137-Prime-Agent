import json, csv, subprocess, shutil, re
from pathlib import Path
from datetime import datetime, timezone
base=Path('proyectos/output_pack')
videos=base/'videos'
meta=base/'metadata'
videos.mkdir(parents=True, exist_ok=True)
meta.mkdir(parents=True, exist_ok=True)
for f in list(videos.glob('*.mp4'))+list(meta.glob('*.json')):
    f.unlink()
def collect(obj,out):
    if isinstance(obj,dict):
        if any(k in obj for k in ('title','hook','topic','script','headline')):
            out.append(obj)
        for v in obj.values():
            collect(v,out)
    elif isinstance(obj,list):
        for v in obj:
            collect(v,out)
posts=[]
for name in ('content_pack.json','upload_queue.json'):
    p=base/name
    if p.exists():
        try:
            collect(json.loads(p.read_text()),posts)
        except Exception as e:
            print('parse_err',name,e)
if (base/'schedule.csv').exists():
    with open(base/'schedule.csv') as fh:
        for r in csv.DictReader(fh):
            t=r.get('title') or r.get('hook') or r.get('topic') or ''
            if t and t!='Untitled':
                posts.append({'title':t,'platform':r.get('platform','YouTube Shorts'),'niche':r.get('niche','finance')})
plats=['YouTube Shorts','TikTok','Instagram Reels','Facebook Reels']
curated_raw=[
 ('Insurance Mistake Costing Americans 400 Dollars Monthly','insurance','$15-40'),
 ('3 Legal Mistakes That Can Wipe Out Your Savings','legal','$15-40'),
 ('The SaaS Subscription You Forgot You Are Paying For','saas','$12-35'),
 ('Credit Card Minimum Payment Trap Explained','finance','$15-38'),
 ('Why Your Car Insurance Premium Suddenly Doubled','insurance','$15-40'),
 ('Small Business Legal Contract Mistake To Avoid','legal','$15-40'),
 ('Stop Paying For Software Nobody Uses','saas','$12-35'),
 ('401k Mistake Many Americans Make At 40','finance','$15-38'),
 ('Health Insurance Deductible Mistake Explained','insurance','$15-40'),
 ('Freelancer Legal Mistake That Costs Thousands','legal','$15-40'),
 ('AI Tool Subscription Audit Saves You Money','saas','$12-35'),
 ('Emergency Fund Mistake Before The Next Recession','finance','$15-38'),
]
curated=[]
for i,(t,n,rpm) in enumerate(curated_raw):
    curated.append({'title':t,'niche':n,'rpm':rpm,'platform':plats[i%4],'hook':'Stop scrolling. This mistake costs Americans thousands every year.','cta':'Follow Money Mistakes to Avoid for daily US and UK money tips.'})
good=[p for p in posts if (p.get('title') or p.get('hook') or p.get('topic')) and (p.get('title') or p.get('hook') or p.get('topic'))!='Untitled']
if len(good)<6:
    posts=curated
else:
    posts=good[:12]
    for i,p in enumerate(posts):
        c=curated[i%len(curated)]
        if not p.get('title') or p.get('title')=='Untitled':
            p['title']=c['title']
        p.setdefault('platform',c['platform'])
        p.setdefault('niche',c['niche'])
        p.setdefault('rpm',c['rpm'])
        p.setdefault('hook',c['hook'])
        p.setdefault('cta',c['cta'])
colors={'insurance':'0x0B2C4A','legal':'0x3A0B2C','saas':'0x0B3A2C','finance':'0x2C2C0B'}
ffmpeg=shutil.which('ffmpeg')
rows=[]
for i,p in enumerate(posts):
    title=str(p.get('title') or p.get('hook') or p.get('topic') or curated[i%len(curated)]['title'])
    platform=str(p.get('platform') or plats[i%4])
    niche=str(p.get('niche') or 'finance')
    rpm=str(p.get('rpm') or '$15-40')
    hook=str(p.get('hook') or curated[i%len(curated)]['hook'])
    cta=str(p.get('cta') or curated[i%len(curated)]['cta'])
    safe=re.sub('[^A-Za-z0-9]+','_',title)[:48].strip('_')
    vid=videos/(str(i+1).zfill(2)+'_'+platform.replace(' ','_')+'_'+safe+'.mp4')
    color=colors.get(niche,'0x111111')
    if ffmpeg:
        subprocess.run([ffmpeg,'-y','-f','lavfi','-i','color=c='+color+':s=1080x1920:d=5','-c:v','libx264','-pix_fmt','yuv420p',str(vid)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    story=vid.with_suffix('.storyboard.txt')
    story.write_text(chr(10).join([title,platform+' | '+niche+' | RPM '+rpm,'Hook: '+hook,'CTA: '+cta,'Hashtags: #money #finance #insurance #usa #uk #kuwait','Monetization: AdSense RPM USD/KWD, Gumroad, Binance USDT P2P Bolivia']))
    md={'id':i+1,'title':title,'platform':platform,'niche':niche,'rpm':rpm,'file':str(vid),'storyboard':str(story),'hook':hook,'cta':cta,'status':'DRY_RUN','needs':['YOUTUBE_ACCESS_TOKEN','TIKTOK_ACCESS_TOKEN','META_ACCESS_TOKEN'],'description':title+' #money #finance #insurance #usa #uk #kuwait','monetization':'USD/KWD via Binance USDT P2P, Gumroad, AdSense'}
    (meta/(str(i+1).zfill(2)+'_'+platform.replace(' ','_')+'.json')).write_text(json.dumps(md,indent=2))
    rows.append([i+1,platform,niche,title,rpm,str(vid),'DRY_RUN',datetime.now(timezone.utc).isoformat()])
with open(base/'upload_log.csv','w',newline='') as fh:
    w=csv.writer(fh)
    w.writerow(['id','platform','niche','title','rpm','file','status','ts'])
    w.writerows(rows)
print('OK posts',len(rows),'ffmpeg',bool(ffmpeg))
for r in rows:
    print(r[0],r[1],r[3])
