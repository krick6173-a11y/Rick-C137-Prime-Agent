import os, subprocess

def crear_y_servir(nombre_proyecto, titulo, nicho, puerto=8080):
    ruta = os.path.expanduser(f"~/agente/proyectos/{nombre_proyecto}")
    os.makedirs(ruta, exist_ok=True)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{titulo} - US & UK Insights</title>
<style>
body{{font-family:system-ui,-apple-system,sans-serif;margin:0;background:#0f172a;color:#f8fafc;line-height:1.6}}
header{{background:#1e293b;padding:1.5rem;text-align:center;border-bottom:2px solid #38bdf8}}
.ad-slot{{background:#1e293b;border:1px dashed #64748b;padding:1rem;margin:1.5rem auto;max-width:728px;text-align:center;color:#94a3b8;font-size:.85rem}}
main{{max-width:850px;margin:2rem auto;padding:0 1rem}}
article{{background:#1e293b;padding:1.5rem;border-radius:12px;margin-bottom:1.5rem}}
h1,h2{{color:#38bdf8}}
</style>
</head>
<body>
<header><h1>{titulo}</h1><p>Premium {nicho} Analysis for US & UK Readers</p></header>
<div class="ad-slot">[ADS / APS LEADERBOARD SLOT 728x90]</div>
<main>
<article><h2>Latest {nicho} Trends & High-Value Strategies</h2>
<p>Welcome to {titulo}. Our automated research engine delivers actionable insights tailored for North American and United Kingdom markets.</p>
<div class="ad-slot">[IN-ARTICLE NATIVE AD SLOT]</div>
<p>Stay ahead with data-driven breakdowns, tools, and market intelligence updated daily.</p></article>
</main>
</body></html>"""
    with open(f"{ruta}/index.html", "w", encoding="utf-8") as f:
        f.write(html)
    subprocess.Popen(["python3", "-m", "http.server", str(puerto), "-d", ruta], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return f"Sitio creado en {ruta}/index.html y activo en http://localhost:{puerto}"

if __name__ == "__main__":
    print(crear_y_servir("portal_usa_uk", "Tech & Finance Pulse", "AI & Wealth", 8080))
