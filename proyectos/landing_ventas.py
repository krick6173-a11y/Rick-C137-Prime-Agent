import zipfile
from pathlib import Path
vids=list(Path('proyectos/output_pack/videos').glob('*.mp4'))
html='<html><head><title>US UK RPM Video System</title></head><body><h1>US/UK High RPM Video System</h1><p>Videos ready: '+str(len(vids))+'</p><p>Niches Insurance Legal SaaS Finance Credit Mortgage RPM 18-38 USD</p><p>Price USDT Binance P2P USD/KWD</p><p>Platforms YouTube TikTok Instagram Facebook</p><p>Includes pipeline uploader tracker dashboard calendar 30d</p></body></html>'
Path('proyectos/output_pack/landing_ventas.html').write_text(html)
Path('proyectos/landing_ventas.html').write_text(html)
z=Path('proyectos/output_pack/gumroad_pack.zip')
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as zz:
 for p in ['proyectos/pipeline_viral.py','proyectos/uploader_multipost.py','proyectos/monetization_tracker.py','proyectos/platform_uploaders.py','proyectos/dashboard.py','proyectos/master_system.py','proyectos/output_pack/content_calendar_30d.csv','proyectos/output_pack/monetization_report.csv','proyectos/output_pack/dashboard.html','proyectos/output_pack/landing_ventas.html']:
  if Path(p).exists(): zz.write(p)
print('LANDING_OK',len(vids),z.stat().st_size)
