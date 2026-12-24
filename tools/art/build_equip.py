#!/usr/bin/env python3
"""US-8C08, US-8C33: i fogli di Enel per ogni coppia arma + armatura (figure/_equip.py), come aspetti del personaggio, e i fogli
degli accessori (solo i loro pixel: il gioco li mette sopra la figura, animation_machine.gd indossa).

    python tools/art/build_equip.py                 # assets/placeholder/personaggio_veste_<arma>_<armatura>_<animazione>.png
                                                    # e personaggio_addosso_<accessorio>[_mani]_<animazione>.png
    python tools/art/build_equip.py ascia_cuoio     # una coppia sola

US-8C18: anche le dieci schivate, <...>_dash_<stile>.png per ogni coppia (figure/_schivate.py).

I disegni possibili sono in data/schema/equip_slots.json "disegni" (il primo di arma e armatura = niente addosso); la coppia
"coi_fogli_base" (spadone + cappotto) sono i fogli personaggio_<animazione>.png di sempre. Quale oggetto usa quale disegno lo dice
l'oggetto ("disegno" in data/items/equip.json). Niente caso.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import build_griglia as B  # noqa: E402
from griglia.figure import _equip, _schivate  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SLOT = json.load(open(os.path.join(ROOT, "data", "schema", "equip_slots.json"), encoding="utf-8"))
DISEGNI = SLOT["disegni"]


def foglio(lavoro):
    arma, armatura, acc, nome, a = lavoro
    mod = _equip.modulo(arma, armatura)
    nome, _, stile = nome.partition(":")                 # "dash:balzo": una delle dieci schivate (figure/_schivate.py)
    an, n = {"chiavi": _schivate.SCHIVATE[stile][1]} if stile else mod.ANIM[nome], int(a["frames"])
    fine = _schivate.SCHIVATE[stile][2] if stile else None
    nome += "_" + stile if stile else ""

    def disegna(m, p, d, i):
        im = B.rendi(m, p, d, 64)
        return fine(im, d, i / (n - 1)) if fine else im
    pose = B.frame(an["chiavi"], n, bool(a.get("loop")), {k: v for k, v in an.items() if k not in ("chiavi", "vista")})
    righe = B.DIREZIONI if a.get("direzionale") else (an.get("vista", "down"),)
    out = f"personaggio_{nome}.png" if [arma, armatura] == SLOT["coi_fogli_base"] else f"personaggio_veste_{arma}_{armatura}_{nome}.png"
    if acc is None:
        frame = [[disegna(mod, p, d, i) for i, p in enumerate(pose)] for d in righe]
    else:                                                # i pixel che cambiano mettendo l'accessorio
        con = _equip.modulo(arma, armatura, acc)
        frame = [[solo(disegna(mod, p, d, i), disegna(con, p, d, i)) for i, p in enumerate(pose)] for d in righe]
        out = f"personaggio_addosso_{acc}{'_mani' if arma == 'mani' else ''}_{nome}.png"
    B.foglio(frame, n).save(os.path.join(ROOT, "assets", "placeholder", out), optimize=True)
    return out


def solo(senza, con):
    a, b = np.array(senza), np.array(con)
    b[(a == b).all(-1)] = 0
    return Image.fromarray(b)


def main():
    spec = {k: v for k, v in json.load(open(os.path.join(ROOT, "data", "animations.json"), encoding="utf-8"))["personaggio"].items() if isinstance(v, dict) and "frames" in v}
    coppie = [(a, b) for a in DISEGNI["arma"] for b in DISEGNI["armatura"] if [a, b] != SLOT["coi_fogli_base"]]
    accessori = [("spadone", "cappotto", c, n, s) for c in DISEGNI["accessorio"] for n, s in spec.items()]
    accessori += [("mani", "cappotto", c, n, spec[n]) for c in DISEGNI["accessorio"] for n in _equip.A_MANI_NUDE]
    if len(sys.argv) > 1:
        coppie = [c for c in coppie if "_".join(c) in sys.argv[1:]]
    stili = {f"dash:{s}": spec["dash"] for s in _schivate.SCHIVATE}
    accessori += [("spadone", "cappotto", c, n, s) for c in DISEGNI["accessorio"] for n, s in stili.items()]
    schivate = [(a, b, None, n, s) for a, b in [*coppie, *([SLOT["coi_fogli_base"]] if len(sys.argv) < 2 else [])] for n, s in stili.items()]
    with ProcessPoolExecutor() as p:
        fatti = list(p.map(foglio, [(a, b, None, n, s) for a, b in coppie for n, s in spec.items()] + schivate + (accessori if len(sys.argv) < 2 else [])))
    print(f"  {len(coppie)} coppie, {len(fatti)} fogli")


if __name__ == "__main__":
    main()
