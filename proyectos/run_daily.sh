#!/data/data/com.termux/files/usr/bin/bash
cd /data/data/com.termux/files/home/agente/publicacion_github
python3 proyectos/pipeline_viral.py
python3 proyectos/uploader_multipost.py
python3 proyectos/monetization_tracker.py
python3 proyectos/platform_uploaders.py
