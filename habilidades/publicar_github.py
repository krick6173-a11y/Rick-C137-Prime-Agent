import os, shutil, subprocess

CARPETA = os.path.expanduser("~/agente")
DESTINO = os.path.join(CARPETA, "publicacion_github")

def preparar_y_publicar():
    if os.path.exists(DESTINO):
        shutil.rmtree(DESTINO)
    os.makedirs(os.path.join(DESTINO, "habilidades"), exist_ok=True)

    # Copiar solo codigo limpio y seguro (NUNCA .env ni logs)
    archivos = ["cerebro.py", "agentes.py", "puerto.sh", "watchdog.sh", "rick-start.sh", "notificacion_unica.sh", "hablar_ahora.sh", ".env.example"]
    for f in archivos:
        src = os.path.join(CARPETA, f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(DESTINO, f))

    for f in os.listdir(os.path.join(CARPETA, "habilidades")):
        if f.endswith(".py") and not f.startswith("_"):
            shutil.copy2(os.path.join(CARPETA, "habilidades", f), os.path.join(DESTINO, "habilidades", f))

    with open(os.path.join(DESTINO, ".gitignore"), "w", encoding="utf-8") as f:
        f.write(".env\n*.wav\n*.mp3\n*.log\n__pycache__/\nmemoria_rick.txt\nrespaldos/\ntrabajo/\n")

    readme = """# Rick C-137 + Prime (Agente Autónomo Multi-Dispositivo para Android)

Agente autónomo con voz única unificada, oído con corte automático a los 3 segundos de silencio, control visual y táctil en tiempo real (ADB + UIAutomator), guardián térmico/batería y soporte multi-modelo gratuito (Groq, OpenRouter, NVIDIA).

## Llamado a la Comunidad (Mejoras Multi-Dispositivo)
Este código está abierto para que desarrolladores y entusiastas mejoren los detalles y adapten la compatibilidad de resolución, audio y ADB a cualquier teléfono Android. ¡Pull Requests y mejoras son bienvenidas!

## Instalación rápida en cualquier Android
1. Instala **Termux**, **Termux:API** y **Termux:Widget** desde F-Droid.
2. Clona este repositorio en `~/agente`.
3. Renombra `.env.example` a `.env` y agrega tus API keys gratuitas.
4. Conecta Depuración Inalámbrica (`bash puerto.sh`) y arranca con `python3 -u cerebro.py`.
"""
    with open(os.path.join(DESTINO, "README.md"), "w", encoding="utf-8") as f:
        f.write(readme)

    subprocess.run(["git", "init", "-b", "main"], cwd=DESTINO, check=True)
    subprocess.run(["git", "config", "user.email", "krick6173-a11y@users.noreply.github.com"], cwd=DESTINO)
    subprocess.run(["git", "config", "user.name", "Rick C-137 + Prime"], cwd=DESTINO)
    subprocess.run(["git", "add", "."], cwd=DESTINO, check=True)
    subprocess.run(["git", "commit", "-m", "Release inicial: Rick C-137 + Prime autonomo multi-dispositivo"], cwd=DESTINO, check=True)

    res = subprocess.run(
        ["gh", "repo", "create", "Rick-C137-Prime-Agent", "--public", "--description", "Agente autonomo para Android en Termux. Abierto a mejoras multi-dispositivo.", "--source=.", "--remote=origin", "--push"],
        cwd=DESTINO, capture_output=True, text=True
    )
    if res.returncode == 0:
        return f"PUBLICADO_OK: https://github.com"
    return f"ERROR: {res.stderr.strip()}"

if __name__ == "__main__":
    print(preparar_y_publicar())
