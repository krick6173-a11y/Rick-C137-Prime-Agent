from pathlib import Path
Path('README.md').write_text('# Rick-C137-Prime-Agent\n\nSistema automatico videos US/UK alto RPM: YouTube TikTok Instagram Facebook.\nNiches: Insurance Legal SaaS Finance Credit Mortgage.\nCobro: USDT Binance P2P USD/KWD.\n\nScripts: pipeline_viral.py uploader_multipost.py platform_uploaders.py monetization_tracker.py dashboard.py master_system.py audit_final.py\nSalida: proyectos/output_pack/videos metadata dashboard.html content_calendar_30d.csv gumroad_pack.zip\nUso: python3 proyectos/master_system.py && python3 proyectos/dashboard.py && python3 proyectos/audit_final.py\nTokens reales en .env, nunca en GitHub.\n')
Path('.env.example').write_text('YOUTUBE_ACCESS_TOKEN=\nTIKTOK_ACCESS_TOKEN=\nINSTAGRAM_ACCESS_TOKEN=\nFACEBOOK_ACCESS_TOKEN=\nBINANCE_P2P_NOTE=USDT_USD_KWD\n')
Path('.github/workflows').mkdir(parents=True,exist_ok=True)
Path('.github/workflows/daily.yml').write_text('name: daily-rpm-system\non:\n  schedule:\n    - cron: "0 9 * * *"\n  workflow_dispatch:\njobs:\n  run:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-python@v5\n        with:\n          python-version: "3.11"\n      - run: python3 proyectos/master_system.py && python3 proyectos/dashboard.py && python3 proyectos/audit_final.py\n')
for f in ['README.md','.env.example','.github/workflows/daily.yml']:
 assert Path(f).exists(), f
print('PASO25_OK README env workflow')
