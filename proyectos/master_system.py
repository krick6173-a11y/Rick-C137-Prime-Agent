import csv
from pathlib import Path
niches=['insurance','legal','saas','finance','credit','mortgage']
plats=['YouTube','TikTok','Instagram','Facebook']
rows=[]
for d in range(1,31):
 for i,p in enumerate(plats):
  n=niches[(d+i)%len(niches)]
  rows.append({'day':d,'platform':p,'niche':n,'title':n.title()+' US UK tip '+str(d)+' '+p,'status':'scheduled'})
out=Path('proyectos/output_pack/content_calendar_30d.csv')
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
checks=[Path(x).exists() for x in ['proyectos/pipeline_viral.py','proyectos/uploader_multipost.py','proyectos/monetization_tracker.py','proyectos/platform_uploaders.py','proyectos/dashboard.py']]
print('MASTER_OK calendar',len(rows),'checks',checks)
assert all(checks) and len(rows)==120
