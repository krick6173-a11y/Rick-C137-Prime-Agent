# Tokens necesarios

## YouTube
- Google Cloud Console: proyecto propio, activar YouTube Data API v3
- OAuth2 scope: youtube.upload
- Exportar: export YOUTUBE_ACCESS_TOKEN=...
- Refresh token: guardar solo en Termux, nunca en Git

## TikTok
- developers.tiktok.com: Content Posting API
- export TIKTOK_ACCESS_TOKEN=...

## Meta IG/FB
- developers.facebook.com: Graph API, reels
- export META_ACCESS_TOKEN=...

## Binance P2P (cobro, no publicacion)
- Precio: 47 USD en USDT, aceptar USD/KWD equivalentes
- Confirmar pago antes de entregar acceso

## Seguridad
- Sin tokens el sistema queda en DRY_RUN seguro, nunca publica
- Rotar tokens si se filtran; .env fuera de Git
- Probar primero con DRY_RUN=1
