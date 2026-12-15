import json,csv,zipfile
from pathlib import Path
b=Path('proyectos/output_pack')
zp=b/'gumroad_pack.zip'
files=['gumroad_listing.md','landing_ventas.html','dashboard.html','payment_config.json','payment_binance_p2p.md','upload_queue.csv','scheduler_health.json','gumroad_upload.json','paso35_report.json']
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for n in files:
  p=b/n
  if p.exists(): z.write(p,n)
 for p in sorted((b/'videos').glob('*.mp4'))[:12]: z.write(p,'videos/'+p.name)
names=zipfile.ZipFile(zp).namelist()
videos=len(list((b/'videos').glob('*.mp4')))
queue=len(list(csv.DictReader(open(b/'upload_queue.csv')))) if (b/'upload_queue.csv').exists() else 0
pay=json.loads((b/'payment_config.json').read_text()) if (b/'payment_config.json').exists() else {}
checks={'zip':len(names)>=15,'videos_ge12':videos>=12,'queue_120':queue==120,'usdt_binance':pay.get('asset')=='USDT' and 'Binance' in pay.get('method',''),'landing':(b/'landing_ventas.html').exists(),'dashboard':(b/'dashboard.html').exists(),'scheduler':(b/'scheduler_health.json').exists(),'workflow':Path('.github/workflows/daily.yml').exists(),'uploader':any(Path(p).exists() for p in ['proyectos/uploader_multipost.py','uploader_multipost.py']),'master':any(Path(p).exists() for p in ['proyectos/master_system.py','master_system.py']),'gumroad_upload':(b/'gumroad_upload.json').exists()}
rep={'paso':36,'checks':checks,'videos':videos,'queue':queue,'zip_entries':len(names),'payment':pay,'status':'OK' if all(checks.values()) else 'REVIEW'}
(b/'paso36_report.json').write_text(json.dumps(rep,indent=2))
(b/'paso36_report.md').write_text('# Paso36\n'+json.dumps(rep,indent=2)+'\n')
print('PASO36_OK',rep)
assert all(checks.values()),checks
