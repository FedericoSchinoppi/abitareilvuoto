"""Cursori personalizzati (freccia, mano, presa) anche fuori dal gioco: index.html, mappa.html, forum.html; inventario.html li prende da build-game.py.
Uso: python3 sorgenti/cursori.py   (si può rilanciare: i file già convertiti non cambiano)"""
import re, pathlib
VARS = ("<style id=\"cursori\">:root{--cur-freccia:url(immagini/gioco/interfaccia/cursore-freccia.svg) 1 1,default;"
        "--cur-mano:url(immagini/gioco/interfaccia/cursore-mano.svg) 6 1,pointer;--cur-presa:url(immagini/gioco/interfaccia/cursore-presa.svg) 9 9,grab}"
        "html,body{cursor:var(--cur-freccia)}:where(a[href],button:not(:disabled),summary,select,[role=button],input[type=checkbox],input[type=radio],label[for]){cursor:var(--cur-mano)}</style>")
def converti(t):
    for a, b in (("pointer", "mano"), ("default", "freccia"), ("auto", "freccia"), ("grabbing", "presa"), ("grab", "presa")):
        t = re.sub(rf"cursor:\s*{a}(?![\w-])", f"cursor:var(--cur-{b})", t)
    t = re.sub(r"(\.style\.cursor\s*=[^;]{0,60}?)'pointer'", r"\1'var(--cur-mano)'", t)
    t = re.sub(r"(\.style\.cursor\s*=[^;]{0,60}?)'pointer'", r"\1'var(--cur-mano)'", t)
    if 'id="cursori"' not in t:
        t = t.replace("</head>", VARS + "\n</head>", 1)
    return t
if __name__ == "__main__":
    root = pathlib.Path(__file__).resolve().parent.parent
    for n in ("index.html", "mappa.html", "forum.html"):
        p = root / n; a = p.read_text(encoding="utf-8"); b = converti(a)
        if a != b: p.write_text(b, encoding="utf-8"); print(n, "aggiornato")
