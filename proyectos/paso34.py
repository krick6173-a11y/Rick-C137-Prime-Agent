import json,csv,zipfile
from pathlib import Path
b=Path('proyectos/output_pack')
zp=b/'gumroad_pack.zip'
names=zipfile.ZipFile(zp).namelist() if zp.exists() else []
videos=len(list((b/'videos').glob('*.mp4')))
queue=len(list(csv.DictReader(open(b/'upload_queue.csv')))) if (b/'upload_queue.csv').exists() else 0
pay=json.loads((b/'payment_config.json').read_text()) if (b/'payment_config.json').exists() else {}
checks={'zip':zp.exists() and len(names)>=15,'videos_ge12':videos>=12,'queue_120':queue==120,'usdt_binance':pay.get('asset')=='USDT' and 'Binance' in pay.get('method',''),'landing':(b/'landing_ventas.html').exists(),'dashboard':(b/'dashboard.html').exists(),'scheduler':(b/'scheduler_health.json').exists(),'listing':'gumroad_listing.md' in names}
rep={'paso':34,'checks':checks,'videos':videos,'queue':queue,'zip_entries':len(names),'payment':pay,'status':'OK' if all(checks.values()) else 'REVIEW'}
(b/'paso34_report.json').write_text(json.dumps(rep,indent=2))
(b/'paso34_report.md').write_text('# Paso34\n'+json.dumps(rep,indent=2)+'\n')
print('PASO34_OK',rep)
assert all(checks.values()),checks
