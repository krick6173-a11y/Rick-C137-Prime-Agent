import os, sys, requests
from concurrent.futures import ThreadPoolExecutor

GROQ_U = "https://api.groq.com/openai/v1"
OR_U = "https://openrouter.ai/api/v1"
GROQ_H = {"Authorization": "Bearer " + os.environ.get("GROQ_API_KEY", "")}
OR_H = {"Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", "")}

MODELOS = [
    (GROQ_U, GROQ_H, "openai/gpt-oss-120b"),
    (GROQ_U, GROQ_H, "openai/gpt-oss-20b"),
    (GROQ_U, GROQ_H, "qwen/qwen3.8-27b"),
    (OR_U, OR_H, "google/gemma-4-31b-it:free"),
    (OR_U, OR_H, "google/gemma-4-26b-a4b-it:free"),
    (OR_U, OR_H, "nvidia/nemotron-3-ultra-550b-a55b:free"),
    (OR_U, OR_H, "openrouter/free"),
]

SYS = ("Eres el abuelo Rick. Habla corto y claro, en español. "
       "Piensa paso a paso, revisa tu respuesta y busca la mejor opción, no solo la pedida. Sé ambicioso.")

def chat(u, h, m, msgs):
    try:
        r = requests.post(u + "/chat/completions", headers=h, timeout=60,
                          json={"model": m, "messages": msgs, "temperature": 0.3})
        if r.status_code != 200:
            print("ERROR", m, r.status_code, r.text[:200])
            return None
        return r.json()["choices"][0]["message"]["content"]
    except Exception as e:
        print("ERROR", m, str(e)[:200])
        return None

def cerebro(p):
    msgs = [{"role": "system", "content": SYS}, {"role": "user", "content": p}]
    with ThreadPoolExecutor(6) as ex:
        rs = list(ex.map(lambda x: chat(x[0], x[1], x[2], msgs), MODELOS))
    ok = [(m[2], r) for m, r in zip(MODELOS, rs) if r]
    print("Cerebros que respondieron:", len(ok), "de", len(MODELOS))
    if not ok:
        return "Ningún cerebro respondió, mira los ERROR de arriba."
    txt = "\n\n".join("[%s]\n%s" % (m, r) for m, r in ok)
    return chat(GROQ_U, GROQ_H, "openai/gpt-oss-120b", [
        {"role": "system", "content": SYS + " Eres el juez: compara las respuestas, corrige errores y da UNA respuesta final, corta y mejor."},
        {"role": "user", "content": "Pregunta: " + p + "\n\nRespuestas:\n" + txt}])

if __name__ == "__main__":
    print(cerebro(" ".join(sys.argv[1:])))
