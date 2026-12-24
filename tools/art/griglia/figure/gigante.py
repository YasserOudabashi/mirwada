"""Enel gigante (aspetto `gigante`, data/forms.json), a griglia: una volta e mezza Enel, spalle larghe e testa
piccola. Il cappotto non gli sta piu' (le maniche sono saltate, le falde gli arrivano appena al fianco), le bende si sono
strappate e sulla pelle, color pietra al tramonto, si aprono crepe di luce arancione. Cammina pesante."""
import sys

import numpy as np

from . import personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True
CELLA = 128                                            # lo spadone alzato ci sta tutto
CORPO = Umano(anca=20.5, busto=22.0, spalle=13.0, fianchi=5.4, braccio=10.6, avambraccio=10.0, coscia=10.6, stinco=10.4, piede=4.4, collo=1.4)
R = {**P.R, "pelle": Rampa("brown", "orange_d", "tan"), "bende": Rampa("brown", "orange_d", "tan"), "cuoio": Rampa("brown_dd", "brown_d", "brown")}
M, TESTA, DOLORE = P.M, P.TESTA, P.DOLORE
S = {**P.S, "falde": 5.0, "braccio": "pelle", "avambraccio": "pelle", "spessore": 1.8, "larghezza": (9.4, 12.6), "profilo": 0.74, "testa_su": 5.0,
     "arma": {**P.S["arma"], "manico": 8.0, "guardia": 5.0, "lama": 30.5, "spessa": (2.7, 2.2), "punta": 3.6, "presa": 4.0}}


def _pesante(anim):
    """Le stesse mosse di Enel con piu' peso: il corpo scende di piu' a ogni passo."""
    return {**anim, "chiavi": [(t, {**p, "bob": p.get("bob", 0) * 1.8}) for t, p in anim["chiavi"]]}


def _su(anim, k):
    """A terra lo spadone sulla schiena uscirebbe dalla cella: di profilo il corpo sta `k` pixel piu' su."""
    out = []
    for t, p in anim["chiavi"]:
        pv = {d: dict(p.get("per_vista", {}).get(d, {})) for d in ("down", "up", "left", "right")}
        for d in ("left", "right"):
            pv[d]["bob"] = pv[d].get("bob", p.get("bob", 0)) + (k if t > 0.6 else 0)
        out.append((t, {**p, "per_vista": pv}))
    return {**anim, "chiavi": out}


ANIM = {**P.ANIM, "walk": _pesante(P.ANIM["walk"]), "death": _su(P.ANIM["death"], 8)}


def _maniche(tela, v, g, posa):
    """Quello che resta delle maniche, e le crepe di luce sulle braccia."""
    vis = v.lato_visibile()

    def f(lato):
        def g2():
            s, e, m = (np.array(v.xy(g[f"{n}_{lato}"])) for n in ("spalla", "gomito", "mano"))
            segmento(tela, tuple(s), tuple(s + (e - s) * 0.4), 4.7, 4.9, R["cappotto"], f"manica_{lato}", uniti=(f"braccio_{lato}",))
            for a, b, t0, t1 in ((s, e, 0.55, 0.9), (e, m, 0.15, 0.6)):
                p, q = a + (b - a) * t0, a + (b - a) * t1
                n = np.array((-(b - a)[1], (b - a)[0])) / max(np.linalg.norm(b - a), 0.5)
                c = (p + q) / 2 + n * 1.3
                segmento(tela, tuple(p), tuple(c), 0.7, 0.6, None, f"braccio_{lato}", separa=False, colore_fisso=colore("orange"))
                segmento(tela, tuple(c), tuple(q - n * 0.6), 0.6, 0.5, None, f"braccio_{lato}", separa=False, colore_fisso=colore("yellow"))
        return g2
    out = []
    for lato in "lr":
        dp = v.prof(g[f"gomito_{lato}"]) * 0.5 + v.prof(g[f"mano_{lato}"]) * 0.5
        out.append((dp + (2.6 if vis == lato else 0) + 0.21, 2.1, f(lato)))
    return out


EXTRA = (lambda *a: _maniche(*a)[0], lambda *a: _maniche(*a)[1])


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, sys.modules[__name__])
