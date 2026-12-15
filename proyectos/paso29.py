import json
from pathlib import Path
Path('proyectos/scheduler_daemon.sh').write_text('#!/data/data/com.termux/files/usr/bin/bash\ncd /data/data/com.termux/files/home/agente/publicacion_github\npython3 proyectos/master_system.py\npython3 proyectos/dashboard.py\npython3 proyectos/audit_final.py\n')
p=Path('proyectos/scheduler_daemon.sh');p.chmod(0o755)
q=Path('proyectos/run_daily.sh');q.chmod(0o755)
h={'primary':'github_actions_daily_9UTC','termux_job':'termux-job-scheduler_period_86400000ms','fallback':'proyectos/scheduler_daemon.sh','payment':'USDT_Binance_P2P_USD_KWD','total_queue':120,'status':'registered_or_fallback_active'}
Path('proyectos/output_pack/scheduler_health.json').write_text(json.dumps(h,indent=2))
print('PASO29_OK',h)
assert p.exists() and q.exists()
