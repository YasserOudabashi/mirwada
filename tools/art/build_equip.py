#!/usr/bin/env python3
"""US-8C08: i fogli di Enel per ogni coppia arma + armatura (figure/_equip.py), come aspetti del personaggio.

    python tools/art/build_equip.py                 # assets/placeholder/personaggio_veste_<arma>_<armatura>_<animazione>.png
    python tools/art/build_equip.py ascia_cuoio     # una coppia sola

I disegni possibili sono in data/schema/equip_slots.json "disegni" (il primo di ognuno e' quello di sempre: la coppia spadone +
cappotto e' Enel com'e'); quale oggetto usa quale disegno lo dice l'oggetto ("disegno" in data/items/equip.json). Niente caso.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_griglia as B  # noqa: E402
from griglia.figure import _equip  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
DISEGNI = json.load(open(os.path.join(ROOT, "data", "schema", "equip_slots.json"), encoding="utf-8"))["disegni"]


def foglio(lavoro):
    arma, armatura, nome, a = lavoro
    mod = _equip.modulo(arma, armatura)
    an, n = mod.ANIM[nome], int(a["frames"])
    pose = B.frame(an["chiavi"], n, bool(a.get("loop")), {k: v for k, v in an.items() if k not in ("chiavi", "vista")})
    righe = B.DIREZIONI if a.get("direzionale") else (an.get("vista", "down"),)
    out = f"personaggio_veste_{arma}_{armatura}_{nome}.png"
    B.foglio([[B.rendi(mod, p, d, 64) for p in pose] for d in righe], n).save(os.path.join(ROOT, "assets", "placeholder", out), optimize=True)
    return out


def main():
    spec = {k: v for k, v in json.load(open(os.path.join(ROOT, "data", "animations.json"), encoding="utf-8"))["personaggio"].items() if isinstance(v, dict) and "frames" in v}
    coppie = [(a, b) for a in DISEGNI["arma"] for b in DISEGNI["armatura"]][1:]
    if len(sys.argv) > 1:
        coppie = [c for c in coppie if "_".join(c) in sys.argv[1:]]
    with ProcessPoolExecutor() as p:
        fatti = list(p.map(foglio, [(a, b, n, s) for a, b in coppie for n, s in spec.items()]))
    print(f"  {len(coppie)} coppie, {len(fatti)} fogli")


if __name__ == "__main__":
    main()
