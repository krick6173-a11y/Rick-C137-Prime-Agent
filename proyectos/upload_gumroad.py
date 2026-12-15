import os,json,zipfile
from pathlib import Path
zp=Path('proyectos/output_pack/gumroad_pack.zip')
out=Path('proyectos/output_pack/gumroad_upload.json')
if not zp.exists():
 with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
  [z.write(p,p.relative_to('proyectos/output_pack')) for p in Path('proyectos/output_pack').rglob('*') if p.is_file() and p!=zp]
key=os.getenv('GUMROAD_ACCESS_TOKEN')
if not key:
 d={'status':'dry_run_missing_token','zip':str(zp),'size':zp.stat().st_size,'payment':'USDT_Binance_P2P_USD_KWD','price_usd':199,'next':'set GUMROAD_ACCESS_TOKEN secret'}
 out.write_text(json.dumps(d,indent=2));print('PASO32_OK',d);raise SystemExit(0)
import requests
r=requests.post('https://api.gumroad.com/v2/products',data={'access_token':key,'name':'US/UK RPM Video Pack','price_cents':19900,'description':'12 videos high RPM USDT Binance P2P'},files={'file':open(zp,'rb')})
print(r.status_code,r.text[:400]);out.write_text(r.text)
