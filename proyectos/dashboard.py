import json
from pathlib import Path
vids=list(Path('proyectos/output_pack/videos').glob('*.mp4'))
metas=sorted(Path('proyectos/output_pack/metadata').glob('*.json'))
rows=''
for f in metas:
 d=json.loads(f.read_text())
 rows+='<tr><td>'+d.get('platform','')+'</td><td>'+d.get('title','')+'</td><td>'+d.get('file','')+'</td></tr>'
html='<html><head><title>Rick Agent Dashboard</title></head><body><h1>US/UK RPM Video System</h1><p>Videos: '+str(len(vids))+' Metadata: '+str(len(metas))+'</p><p>Revenue: USD/KWD USDT Binance P2P RPM 15-40</p><p>Platforms: YouTube TikTok Instagram Facebook</p><table border=1><tr><th>Platform</th><th>Title</th><th>File</th></tr>'+rows+'</table></body></html>'
Path('proyectos/output_pack/dashboard.html').write_text(html)
Path('proyectos/dashboard.html').write_text(html)
checks={'pipeline':Path('proyectos/pipeline_viral.py').exists(),'uploader':Path('proyectos/uploader_multipost.py').exists(),'tracker':Path('proyectos/monetization_tracker.py').exists(),'uploaders':Path('proyectos/platform_uploaders.py').exists(),'scheduler':Path('proyectos/run_daily.sh').exists(),'videos12':len(vids)>=12}
print('DASHBOARD_OK',len(vids),len(metas))
print('HEALTH',checks)
assert all(checks.values())
