import json,csv
from pathlib import Path
def ok(p): return Path(p).exists()
checks={'scheduler_health':ok('proyectos/output_pack/scheduler_health.json'),'scheduler_daemon':ok('proyectos/scheduler_daemon.sh'),'run_daily':ok('proyectos/run_daily.sh'),'workflow':ok('.github/workflows/daily.yml'),'gumroad_zip':ok('proyectos/output_pack/gumroad_pack.zip'),'dashboard':ok('proyectos/output_pack/dashboard.html'),'landing':ok('proyectos/output_pack/landing_ventas.html')}
videos=len(list(Path('proyectos/output_pack/videos').glob('*.mp4')))
queue=len(list(csv.DictReader(open('proyectos/output_pack/upload_queue.csv')))) if ok('proyectos/output_pack/upload_queue.csv') else 0
listing=Path('proyectos/output_pack/gumroad_listing.md').read_text() if ok('proyectos/output_pack/gumroad_listing.md') else ''
checks['videos_ge12']=videos>=12
checks['queue_120']=queue==120
checks['usdt_binance']=('USDT' in listing and 'Binance' in listing)
report={'paso':30,'checks':checks,'videos':videos,'queue':queue,'payment':'USDT_Binance_P2P_USD_KWD','status':'OK' if all(checks.values()) else 'REVIEW'}
Path('proyectos/output_pack/paso30_report.json').write_text(json.dumps(report,indent=2))
Path('proyectos/output_pack/paso30_report.md').write_text('# Paso30\n'+json.dumps(report,indent=2)+'\n')
print('PASO30_OK',report)
assert all(checks.values()),checks
