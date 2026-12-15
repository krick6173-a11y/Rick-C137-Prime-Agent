import os,json,csv,datetime,argparse
NICHOS={
 'insurance':{'rpm':'$15-40','audience':'US/UK','temas':['Car insurance mistakes costing US drivers','Home insurance claim denied: 5 real reasons','Life insurance scams to avoid in 2025'],'kw':'car insurance US,home insurance claim,life insurance tips'},
 'legal':{'rpm':'$20-45','audience':'US/UK','temas':['Small claims court mistakes that lose your case','Tenant rights US landlords hope you ignore','Contract clauses that quietly cost you thousands'],'kw':'small claims court,tenant rights US,contract law basics'},
 'saas':{'rpm':'$12-35','audience':'US/UK','temas':['AI tools that replace expensive SaaS subscriptions','Best SaaS stack for freelancers in 2025','Software subscriptions silently wasting your money'],'kw':'best SaaS 2025,AI tools,software reviews'},
 'finance':{'rpm':'$15-38','audience':'US/UK/Kuwait','temas':['Credit card mistakes costing Americans thousands','Retirement savings errors after 40 to fix now','Bank fees you can legally avoid today'],'kw':'personal finance US,credit card mistakes,retirement savings'}
}
def pack(n,d):
 items=[]
 for t in d['temas']:
  items.append({'niche':n,'rpm':d['rpm'],'audience':d['audience'],'title_yt':t+' | Money Mistakes to Avoid','desc_yt':t+'. Practical guide for US/UK audience. Not financial or legal advice.','tags':d['kw'].split(','),'tiktok_hook':'Stop! '+t,'tiktok_script':'Hook 3s: '+t+'. Point 1, point 2, point 3. CTA: follow for money tips.','ig_caption':t+' Save this. #money #finance','fb_post':t+' - full breakdown in comments.','cta':'Follow for daily US/UK money guides.'})
 return items
def main():
 ap=argparse.ArgumentParser(); ap.add_argument('--out',default='proyectos/output_pack'); ap.add_argument('--web',default='proyectos/web_aps'); a=ap.parse_args()
 os.makedirs(a.out,exist_ok=True); os.makedirs(a.web,exist_ok=True)
 allp=[]
 for n,d in NICHOS.items(): allp+=pack(n,d)
 data={'generated':datetime.datetime.now(datetime.timezone.utc).isoformat()+'Z','niches':NICHOS,'posts':allp,'platforms':['YouTube','TikTok','Instagram','Facebook'],'monetization':['AdSense/APS','Affiliate SaaS/Insurance','Digital products Gumroad']}
 json.dump(data,open(os.path.join(a.out,'content_pack.json'),'w'),indent=2)
 with open(os.path.join(a.out,'schedule.csv'),'w',newline='') as f:
  w=csv.writer(f); w.writerow(['day','date','niche','platform','title','rpm'])
  day=datetime.date.today()
  for i,p in enumerate(allp*2):
   w.writerow([i+1,(day+datetime.timedelta(days=i)).isoformat(),p['niche'],['YouTube','TikTok','Instagram','Facebook'][i%4],p['title_yt'],p['rpm']])
 cards=''.join(['<article><h2>'+p['title_yt']+'</h2><p>'+p['desc_yt']+'</p><span>'+p['niche'].upper()+' RPM '+p['rpm']+'</span></article>' for p in allp])
 html='<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content=width=device-width,initial-scale=1><title>Money Guides US/UK - Insurance Legal Finance SaaS</title><meta name=description content=High-value English guides on insurance, legal rights, finance and SaaS for US/UK readers.><script async src=https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXX></script></head><body><header><h1>Money Guides US/UK</h1><p>Insurance, Legal, Finance and SaaS explained simply.</p></header><ins class=adsbygoogle style=display:block data-ad-client=ca-pub-XXXX data-ad-slot=1111111111 data-ad-format=auto></ins><main>'+cards+'</main><footer><p>Educational content only. Not financial, legal or insurance advice. Privacy: we use cookies for ads/analytics.</p></footer><script>(adsbygoogle=window.adsbygoogle||[]).push({})</script></body></html>'
 open(os.path.join(a.web,'index.html'),'w').write(html)
 open(os.path.join(a.web,'robots.txt'),'w').write('User-agent: * Allow: /')
 open(os.path.join(a.web,'sitemap.xml'),'w').write('<?xml version=1.0 encoding=UTF-8?><urlset xmlns=http://www.sitemaps.org/schemas/sitemap/0.9><url><loc>https://example.com/</loc></url></urlset>')
 wf={'name':'UK High RPM Viral Pipeline','nodes':[{'parameters':{'rule':{'interval':[{'field':'days','daysInterval':1}]}},'name':'Schedule Daily','type':'n8n-nodes-base.scheduleTrigger','typeVersion':1,'position':[240,300]},{'parameters':{'command':'cd ~/agente && python3 proyectos/pipeline_viral.py'},'name':'Generate Content Pack','type':'n8n-nodes-base.executeCommand','typeVersion':1,'position':[460,300]},{'parameters':{'url':'https://example.com/webhook-upload','method':'POST','body':'={{ JSON.stringify($json) }}'},'name':'Upload Queue Webhook','type':'n8n-nodes-base.httpRequest','typeVersion':4,'position':[680,300]},{'parameters':{'chatId':'=REPLACE_WITH_CHAT_ID','text':'UK pipeline pack generated: check output_pack/content_pack.json'},'name':'Notify Telegram','type':'n8n-nodes-base.telegram','typeVersion':1,'position':[900,300]}],'connections':{'Schedule Daily':{'main':[[{'node':'Generate Content Pack','type':'main','index':0}]]},'Generate Content Pack':{'main':[[{'node':'Upload Queue Webhook','type':'main','index':0}]]},'Upload Queue Webhook':{'main':[[{'node':'Notify Telegram','type':'main','index':0}]]}},'settings':{'timezone':'Europe/London'},'active':False}
 json.dump(wf,open('proyectos/workflow_uk_monetization.json','w'),indent=2)
 print('OK posts',len(allp),'out',a.out,'web',a.web)
if __name__=='__main__': main()
