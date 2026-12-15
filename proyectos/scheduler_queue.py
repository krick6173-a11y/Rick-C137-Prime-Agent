import csv,json
from pathlib import Path
rows=list(csv.DictReader(open('proyectos/output_pack/upload_queue.csv')))
for i,r in enumerate(rows): r['status']='dry_run_ready' if i<12 else 'pending_dry_run'
out=Path('proyectos/output_pack/upload_status.csv')
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
Path('proyectos/output_pack/scheduler_status.json').write_text(json.dumps({'total':len(rows),'ready':12,'pending':len(rows)-12,'payment':'USDT_Binance_P2P_USD_KWD'},indent=2))
print('PASO27_OK',len(rows))
assert len(rows)==120 and out.exists()
