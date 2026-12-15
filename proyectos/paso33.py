import json,csv,zipfile
from pathlib import Path
b=Path('proyectos/output_pack')
pay={'method':'Binance P2P','asset':'USDT','fiat':['USD','KWD'],'price_usd':199,'price_kwd_approx':61.69,'delivery':'Gumroad tras confirmacion Binance P2P','security':'Nunca pedir seed ni clave privada'}
(b/'payment_config.json').write_text(json.dumps(pay,indent=2))
(b/'payment_binance_p2p.md').write_text('# Pago Binance P2P USDT\nPrecio: 199 USD (~61.69 KWD referencial)\nActivo: USDT via Binance P2P USD/KWD\nEntrega: descarga Gumroad tras confirmacion.\nNunca pedir seed ni clave privada.\n')
zp=b/'gumroad_pack.zip'
files=['gumroad_listing.md','landing_ventas.html','dashboard.html','payment_config.json','payment_binance_p2p.md','upload_queue.csv','scheduler_health.json','gumroad_upload.json']
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for n in files:
  p=b/n
  if p.exists(): z.write(p,n)
 for p in sorted((b/'videos').glob('*.mp4'))[:12]: z.write(p,'videos/'+p.name)
names=zipfile.ZipFile(zp).namelist()
videos=len(list((b/'videos').glob('*.mp4')))
queue=len(list(csv.DictReader(open(b/'upload_queue.csv')))) if (b/'upload_queue.csv').exists() else 0
rep={'paso':33,'zip_entries':len(names),'has_listing':'gumroad_listing.md' in names,'has_landing':'landing_ventas.html' in names,'videos':videos,'queue':queue,'payment':pay,'gumroad_status':json.loads((b/'gumroad_upload.json').read_text()).get('status') if (b/'gumroad_upload.json').exists() else 'missing'}
(b/'paso33_report.json').write_text(json.dumps(rep,indent=2))
print('PASO33_OK',rep)
assert rep['has_listing'] and videos>=12 and queue==120
