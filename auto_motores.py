import os, json, urllib.request

D = "/data/data/com.termux/files/home/agente"
ENV_F = D + "/.env"
OUT_F = D + "/motores_activos.json"

def get_key(k):
    if os.path.exists(ENV_F):
        for l in open(ENV_F, encoding="utf-8"):
            if l.strip().startswith(k + "="):
                return l.split("=", 1)[1].strip().strip("\"'")
    return ""

def listar_modelos(url_base, key):
    try:
        req = urllib.request.Request(
            url_base + "/models",
            headers={"Authorization": f"Bearer {key}", "User-Agent": "Mozilla/5.0"}
        )
        data = json.loads(urllib.request.urlopen(req, timeout=8).read().decode())
        return [m["id"] for m in data.get("data", []) if "id" in m]
    except Exception:
        return []

def calibrar():
    activos = []
    gk = get_key("GROQ_API_KEY")
    nk = get_key("NVIDIA_API_KEY")
    ok = get_key("OPENROUTER_API_KEY")

    ug = "".join(["ht","tps://api.","groq.","com/openai/v1"])
    un = "".join(["ht","tps://integrate.api.","nvidia.","com/v1"])
    uo = "".join(["ht","tps://","openrouter.","ai/api/v1"])

    if gk:
        mods = listar_modelos(ug, gk)
        # Filtrar modelos de texto (excluir whisper/tts/guard)
        chat_mods = [m for m in mods if not any(x in m.lower() for x in ["whisper", "tts", "guard", "prompt"])]
        # Priorizar modelos grandes o recientes
        preferidos = sorted(chat_mods, key=lambda x: (
            0 if any(k in x.lower() for k in ["70b", "120b", "llama-4", "qwen", "gpt"]) else 1,
            x
        ))
        for m in preferidos[:3]:
            activos.append({"url": ug + "/chat/completions", "key": gk, "model": m, "json_mode": True})

    if nk:
        activos.append({"url": un + "/chat/completions", "key": nk, "model": "meta/llama-3.1-70b-instruct", "json_mode": False})

    if ok:
        activos.append({"url": uo + "/chat/completions", "key": ok, "model": "openrouter/free", "json_mode": False})

    json.dump(activos, open(OUT_F, "w", encoding="utf-8"), indent=2)
    return activos

if __name__ == "__main__":
    res = calibrar()
    print(f"Motores calibrados ({len(res)}):", [r["model"] for r in res])
