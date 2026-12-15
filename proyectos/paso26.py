from pathlib import Path
import csv,os,stat,json
cal=list(csv.DictReader(open('proyectos/output_pack/content_calendar_30d.csv')))
rows=[{'day':r['day'],'platform':r['platform'],'niche':r['niche'],'title':r['title'],'status':'pending_dry_run','payment':'USDT_Binance_P2P_USD_KWD'} for r in cal]
out=Path('proyectos/output_pack/upload_queue.csv')
with out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
keys=['YOUTUBE_ACCESS_TOKEN','TIKTOK_ACCESS_TOKEN','INSTAGRAM_ACCESS_TOKEN','FACEBOOK_ACCESS_TOKEN']
health={k:bool(os.environ.get(k)) for k in keys}
Path('proyectos/output_pack/token_health.json').write_text(json.dumps(health,indent=2))
Path('proyectos/run_daily.sh').write_text('#!/data/data/com.termux/files/usr/bin/bash\ncd /data/data/com.termux/files/home/agente/publicacion_github\npython3 proyectos/master_system.py\npython3 proyectos/dashboard.py\npython3 proyectos/audit_final.py\n')
p=Path('proyectos/run_daily.sh');p.chmod(p.stat().st_mode|stat.S_IEXEC)
print('PASO26_OK queue',len(rows),'health',health)
assert len(rows)==120
