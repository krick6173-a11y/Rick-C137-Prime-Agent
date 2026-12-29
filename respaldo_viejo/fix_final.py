import os, py_compile

p = os.path.expanduser("~/agente/agentes_prime.py")
txt = open(p).read()

u1 = "https://api."
u2 = "groq.com"
u3 = "/v1/audio/"
u4 = "transcriptions"
url_ok = u1 + u2 + u3 + u4

i1 = txt.find("def escuchar():")
i2 = txt.find("def ver_pantalla():")

nuevo = f'''def escuchar():
    w = os.path.join(TRABAJO, "voz.wav")
    subprocess.run(["termux-vibrate", "-d", "60"], stderr=subprocess.DEVNULL)
    tam = grabar_audio(w, segundos=5)
    texto = ""
    k = ENV.get("GROQ_API_KEY", "")
    if tam > 3000 and len(k) > 15:
        u = "{url_ok}"
        c = f'curl -s --max-time 9 -X POST "{{u}}" -H "Authorization: Bearer {{k}}" -F "file=@{{w}}" -F "model=whisper-large-v3-turbo" -F "language=es"'
        try:
            texto = json.loads(subprocess.getoutput(c)).get("text", "").strip()
        except Exception:
            pass
    if os.path.exists(w):
        os.remove(w)
    if not texto:
        try:
            texto = subprocess.check_output(["termux-speech-to-text"], timeout=10, text=True, stderr=subprocess.DEVNULL).strip()
        except Exception:
            pass
    if not texto or texto.lower().strip(" .!?,") in ("gracias", "subtítulos", "amén", "suscríbete"):
        return ""
    subprocess.run(["termux-vibrate", "-d", "40"], stderr=subprocess.DEVNULL)
    return texto

'''

open(p, "w").write(txt[:i1] + nuevo + txt[i2:])
py_compile.compile(p, doraise=True)
print("TODO REPARADO OK:", url_ok in open(p).read())
