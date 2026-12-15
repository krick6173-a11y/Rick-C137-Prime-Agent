import json,csv
from pathlib import Path
RPM={'insurance':38,'legal':32,'saas':26,'finance':22,'credit':28,'mortgage':30}
def rpm(t):
 t=t.lower()
 for k,v in RPM.items():
  if k in t: return v
 return 18
rows=[]
for f in sorted(Path('proyectos/output_pack/metadata').glob('*.json')):
 d=json.loads(f.read_text()); r=rpm(d.get('title','')+' '+d.get('niche',''))
 rows.append({'file':d.get('file',''),'platform':d.get('platform',''),'title':d.get('title',''),'rpm_usd':r,'usd_per_100k_views':r*100,'usdt_binance_p2p':'USDT'})
out=Path('proyectos/output_pack/monetization_report.csv')
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w',newline='') as fh:
 w=csv.DictWriter(fh,fieldnames=list(rows[0].keys()) if rows else ['file']); w.writeheader(); w.writerows(rows)
lines=[]
for x in rows: lines.append('- '+x['platform']+' RPM '+str(x['rpm_usd'])+' '+x['title'])
Path('proyectos/output_pack/monetization_report.md').write_text('# Monetization'+chr(10)+chr(10)+chr(10).join(lines)+chr(10)+'Cobro USDT Binance P2P USD/KWD'+chr(10))
print('TRACKER_OK',len(rows))
print(out.read_text()[:800])
