import re, os
c = open(os.path.expanduser("~/agente.py")).read()
print("LO QUE HACE:")
for p, f, m in re.findall(r'\(r"(.*?)", "(.*?)", "(.*?)"\)', c):
    print("-", f)
print("\nLO QUE FALTA:")
falta = {
    "returncode": "Avisar cuando un comando falla",
    "json": "Decir el porcentaje de batería",
    "http": "Cerebro de IA (entender cualquier cosa)",
    "open(": "Cambiar su propio código",
    "abuelo": "Personalidad del abuelo Rick",
    "difflib": "Entender palabras mal oídas",
}
for k, v in falta.items():
    if k not in c:
        print("-", v)
