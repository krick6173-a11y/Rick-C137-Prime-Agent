import requests
def en_linea():
    try:
        requests.get("https://api.groq.com", timeout=4)
        return True
    except Exception:
        return False
if __name__ == "__main__":
    print("🟢 CONECTADO: uso los 4 cerebros" if en_linea() else "🔴 DESCONECTADO: uso el cerebro local")
