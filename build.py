"""Baut index.html aus template.html und cards.json und prüft dabei jedes Zitat.

Aufruf: python3 build.py <pages.json> <cards_out.json>
pages.json: {gedruckte Seitenzahl: Text} aus dem Original-PDF.
Jede Passage muss (zwischen den […]) wörtlich auf einer Seite stehen, sonst bricht der Bau ab.
cards_out.json geht danach an heft/heft.py.
"""
import json, re, sys

pages = {int(k): v for k, v in json.load(open(sys.argv[1])).items()}
norm = lambda s: re.sub(r"[\s\-–\u00ad]+", "", s)
text = {k: norm(v) for k, v in pages.items() if k >= 8}  # ohne Inhaltsverzeichnis
cards = json.load(open("cards.json"))
errors = []
for n, c in enumerate(cards, 1):
    c["qpage"] = []
    for q in c["quote"]:
        parts = [norm(p) for p in q.split("[…]") if p.strip()]
        hit = [k for k, t in text.items() if re.search(".*?".join(map(re.escape, parts)), t)]
        if not hit:
            errors.append(f"Karte {n}: nicht wörtlich im Programm: {q[:70]}")
        c["qpage"].append(hit[0] if hit else 0)
    for m in c.get("marks", []):
        if not any(m in q for q in c["quote"]):
            errors.append(f"Karte {n}: Markierung fehlt im Zitat: {m}")
    c["page"] = sorted(set(c["qpage"] + c.pop("also", [])))
    c["pdfpage"] = c["qpage"][0] + 1
if errors:
    sys.exit("\n".join(errors))
json.dump(cards, open(sys.argv[2], "w"), ensure_ascii=False)
tpl = open("template.html").read()
assert tpl.count("/*DATA*/") == 1
open("index.html", "w").write(tpl.replace("/*DATA*/", json.dumps(cards, ensure_ascii=False)))
print(len(cards), "Karten,", sum(len(c["quote"]) for c in cards), "Zitate geprüft")
