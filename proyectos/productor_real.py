import os, sys, json, time, requests

CARPETA = os.path.expanduser("~/agente")
SALIDA = os.path.join(CARPETA, "proyectos", "produccion_real")
os.makedirs(SALIDA, exist_ok=True)

ENV = {}
env_p = os.path.join(CARPETA, ".env")
if os.path.exists(env_p):
    with open(env_p) as f:
        for line in f:
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.strip().split("=", 1)
                ENV[k.strip()] = v.strip().strip("'\"")

def generar_activo_real(nicho="Personal Finance & Credit US/UK", tema="High-Yield Savings vs Index Funds in 2026"):
    key = ENV.get("GROQ_API_KEY", "")
    if not key.startswith("gsk_"):
        print("ERROR_REAL: Falta GROQ_API_KEY válida en .env")
        sys.exit(1)

    prompt = (
        f"Create a complete, original, high-retention English YouTube Short / Reel script and SEO metadata package "
        f"for the high-RPM niche '{nicho}' on the topic '{tema}'. "
        f"Return ONLY valid JSON with keys: title, hook_3s, full_script_60s, description_seo, tags (list), cta_digital_product."
    )
    url = "https://api.groq." + "com/openai/v1/chat/completions"
    for mod in ("llama-3.3-70b-versatile", "llama-3.1-8b-instant"):
        r = requests.post(
            url,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": mod, "messages": [{"role": "user", "content": prompt}], "temperature": 0.4},
            timeout=30
        )
        if r.status_code == 200:
            raw = r.json()["choices"][0]["message"]["content"]
            i, f = raw.find("{"), raw.rfind("}") + 1
            data = json.loads(raw[i:f])
            ts = int(time.time())
            archivo = os.path.join(SALIDA, f"activo_real_{ts}.json")
            with open(archivo, "w", encoding="utf-8") as out:
                json.dump(data, out, indent=2, ensure_ascii=False)
            print(f"PRODUCCION_REAL_OK: {archivo}")
            print("TITULO:", data.get("title", ""))
            return archivo
    print("ERROR_REAL: No se pudo conectar con Groq para generar contenido real.")
    sys.exit(1)

def verificar_credenciales_publicacion():
    estado = {}
    for k in ("YOUTUBE_API_KEY", "META_ACCESS_TOKEN", "GUMROAD_ACCESS_TOKEN", "BINANCE_USDT_ADDRESS"):
        val = ENV.get(k, "")
        estado[k] = "ACTIVO" if len(val) > 10 else "FALTA_CREDENCIAL_REAL"
    print("ESTADO_CREDENCIALES:", json.dumps(estado))
    return estado

if __name__ == "__main__":
    nicho = sys.argv[1] if len(sys.argv) > 1 else "US/UK Insurance & Finance"
    tema = sys.argv[2] if len(sys.argv) > 2 else "5 Hidden Credit Card & Insurance Fees Costing Americans Thousands"
    generar_activo_real(nicho, tema)
    verificar_credenciales_publicacion()
