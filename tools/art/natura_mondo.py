#!/usr/bin/env python3
"""US-8C19: alberi, rocce, scogli, ossa e il trono nel nuovo stile, al posto dei disegni del generatore.

    python tools/art/natura_mondo.py              # tutto (~1 minuto) -> assets/world/<tema>/oggetti/, mondo.json "sprite"
    python tools/art/natura_mondo.py tree_oak     # solo le chiavi che cominciano cosi'

Le chiavi e i posti sono quelli di mondo.json: la mappa approvata non cambia, cambia solo il disegno (griglia/natura.py). Lo
chiama anche esporta_mondo.py quando rifa' il mondo intero.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edifici_mondo import OUT, cupo, salva  # noqa: E402
from griglia import natura  # noqa: E402


def _uno(chiave):
    """I due disegni (luminoso e cupo) sulla stessa tela, cosi' l'ancora e' una sola."""
    due = {t: natura.disegna(chiave, t == "cupo") for t in ("luminoso", "cupo")}
    ax, ay = (int(max(d[i] for d in due.values())) for i in (1, 2))
    w = int(max(im.width - x for im, x, _ in due.values())) + ax
    h = int(max(im.height - y for im, _, y in due.values())) + ay
    for t, (im, x, y) in due.items():
        tela = Image.new("RGBA", (w, h))
        tela.paste(cupo(im) if t == "cupo" else im, (ax - int(x), ay - int(y)))
        salva(tela, os.path.join(OUT, t, "oggetti", chiave + ".png"))
    return chiave, {"ax": ax, "ay": ay, "scala": 0.5}


def posa(inizio=""):
    path = os.path.join(OUT, "mondo.json")
    dati = json.load(open(path))
    chiavi = [k for k in dati["sprite"] if natura.leggi(k) and k.startswith(inizio)]
    with ProcessPoolExecutor() as p:
        dati["sprite"].update(p.map(_uno, chiavi, chunksize=4))
    json.dump(dati, open(path, "w"), separators=(",", ":"))
    print(f"  natura: {len(chiavi)} disegni per tema")


if __name__ == "__main__":
    posa(*sys.argv[1:2])
