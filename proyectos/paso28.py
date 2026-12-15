import shutil,json
from pathlib import Path
cron=shutil.which('crontab') or shutil.which('cron')
job=shutil.which('termux-job-scheduler')
Path('proyectos/scheduler_daemon.sh').write_text('#!/data/data/com.termux/files/usr/bin/bash\ncd /data/data/com.termux/files/home/agente/publicacion_github\nwhile true; do python3 proyectos/master_system.py; python3 proyectos/dashboard.py; python3 proyectos/audit_final.py; sleep 86400; done\n')
p=Path('proyectos/scheduler_daemon.sh');p.chmod(0o755)
health={'crontab':cron,'termux_job_scheduler':job,'primary':'github_actions_daily_9UTC','fallback':'proyectos/scheduler_daemon.sh','payment':'USDT_Binance_P2P_USD_KWD','total_queue':120}
Path('proyectos/output_pack/scheduler_health.json').write_text(json.dumps(health,indent=2))
print('PASO28_OK',health)
