import csv
from pathlib import Path
v=list(Path('proyectos/output_pack/videos').glob('*.mp4'))
m=list(Path('proyectos/output_pack/metadata').glob('*.json'))
cal=list(csv.DictReader(open('proyectos/output_pack/content_calendar_30d.csv')))
req=['proyectos/pipeline_viral.py','proyectos/uploader_multipost.py','proyectos/platform_uploaders.py','proyectos/monetization_tracker.py','proyectos/dashboard.py','proyectos/master_system.py','proyectos/run_daily.sh','proyectos/output_pack/gumroad_pack.zip','proyectos/output_pack/dashboard.html','proyectos/output_pack/landing_ventas.html','proyectos/output_pack/gumroad_listing.md','proyectos/output_pack/monetization_report.csv']
missing=[x for x in req if not Path(x).exists()]
listing=Path('proyectos/output_pack/gumroad_listing.md').read_text()
print('AUDIT videos',len(v),'meta',len(m),'cal',len(cal),'missing',missing)
print('USDT','USDT' in listing,'Binance','Binance' in listing)
assert len(v)>=12 and len(m)>=12 and len(cal)==120 and not missing and 'USDT' in listing
print('AUDIT_OK Paso24')
