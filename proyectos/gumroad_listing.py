from pathlib import Path
vids=list(Path('proyectos/output_pack/videos').glob('*.mp4'))
t='# US/UK High RPM Video System\n\nPrice: 47 USD - USDT Binance P2P, USD/KWD accepted\n\nIncludes: pipeline_viral.py, uploader_multipost.py, platform_uploaders.py, monetization_tracker.py, dashboard.py, master_system.py, calendar 30d, landing ventas\n\nVideos ready: '+str(len(vids))+' vertical 1080x1920\nNiches: Insurance Legal SaaS Finance Credit Mortgage\nPlatforms: YouTube TikTok Instagram Facebook\n\nCobro: USDT Binance P2P USD/KWD\nDisclaimer: no guaranteed income, RPM varies by platform and audience.\n'
Path('proyectos/output_pack/gumroad_listing.md').write_text(t)
Path('proyectos/gumroad_listing.md').write_text(t)
print('LISTING_OK',len(vids),len(t))
assert len(vids)>=12 and Path('proyectos/output_pack/gumroad_pack.zip').exists() and Path('proyectos/output_pack/landing_ventas.html').exists()
