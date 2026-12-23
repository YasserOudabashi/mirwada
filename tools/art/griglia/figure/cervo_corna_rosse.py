"""Il cervo dalle corna rosse (nemico_base, aspetto cervo_corna_rosse), a griglia: un cervo della Valle impazzito,
manto bruno scuro con le costole che si vedono, corna enormi ramificate rosso sangue con le punte accese, occhi rossi,
schiuma alla bocca. Carica a testa bassa. Pose del lupo della luna (bestie)."""
import sys

import numpy as np

from . import _bestia
from .lupo_della_luna import ANIM
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=15.0, largo=2.6, zampa=(8.0, 7.6), collo=7.5, piedi_pari=True)
R = {"manto": Rampa("brown_dd", "brown_d", "brown"), "manto_scuro": Rampa("ink", "brown_dd", "brown_d"),
     "piede": Rampa("ink", "ink", "brown_dd"), "pancia": Rampa("brown_d", "brown", "tan"),
     "corna": Rampa("red_d", "red", "pink"), "punte": Rampa("red", "pink", "white"),
     "corna_lontane": Rampa("brown_dd", "red_d", "red"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"b": colore("brown_d"), "B": colore("brown_dd"), "t": colore("brown"), "E": colore("red"), "K": colore("ink"),
     "w": colore("white")}
TESTA = {
    "down": [".bb.....bb.", "..bbbbbbb..", ".bbEbbbEbb.", "..bbbbbbb..", "...btttb...", "...ttKtt...", "....www...."],
    "up": [".bb.....bb.", "..bbbbbbb..", ".bbbbbbbbb.", "..bbbbbbb..", "...bBBBb..."],
    "left": ["....bb.....", "...bbbbbB..", "..bEbbbbB..", ".bbbbbbb...", "Kttbbbb....", ".wwtb......"],
}
APERTA = TESTA
B = dict(zampa=(2.2, 2.8, 1.1), corpo=(4.4, 4.8), coda="corta", pancia=True, collo=3.0, muso=2)


def _corna(tela, v, g, posa):
    """Corna rosse enormi, a rami: l'asta esce di lato e curva in su, tre punte per corno, accese in cima. Di profilo
    si vedono tutte e due: quella lontana piu' indietro e piu' scura."""
    def corno(x, y, s, r, gr, k=1.0):
        h = min(1.0, (y - 3.0) / 17.0)               # nel balzo visto da dietro le corna si accorciano: restano nella cella
        asta = [(x, y), (x + s * 5 * k, y - 4 * h), (x + s * 7.5 * k, y - 9 * h), (x + s * 6 * k, y - 15 * h)]
        for i, (a, b) in enumerate(zip(asta, asta[1:])):
            segmento(tela, a, b, 1.3 - i * 0.25, 1.05 - i * 0.25, r, gr, uniti=(gr,), separa=i == 0)
        for (px, py), (dx, dy) in ((asta[1], (s * 5 * k, -1.5)), (asta[2], (s * 5 * k, -4)), (asta[2], (-s * 4 * k, -4))):
            q = (px + dx, py + dy * h)
            segmento(tela, (px, py), q, 0.8, 0.6, r, gr, uniti=(gr,), separa=False)
            segmento(tela, q, q, 0.6, 0.6, R["punte"], gr, uniti=(gr,), separa=False)
        segmento(tela, asta[3], asta[3], 0.6, 0.6, R["punte"], gr, uniti=(gr,), separa=False)

    def f():
        x, y = v.xy(g["testa"])
        if v.dir in ("down", "up"):
            for s in (-1, 1):
                corno(x + s * 1.5, y - 3, s, R["corna"], f"corna{s}")
        else:
            s = 1 if v.dir == "left" else -1          # all'indietro rispetto al muso
            corno(x - s * 0.5, y - 3.5, -s, R["corna_lontane"], "corna_l", 0.7)
            corno(x + s * 1.0, y - 3, s, R["corna"], "corna_v", 0.9)
    return (v.prof(g["testa"]) + (8.5 if v.dir == "up" else 2.5), 3.2, f)


def _costole(tela, v, g, posa):
    def f():
        if v.dir not in ("left", "right"):
            return
        for k in range(4):
            p = g["spalle"] + (g["anche"] - g["spalle"]) * (0.2 + k * 0.12) - g["su"] * 1.0
            x, y = v.xy(p)
            segmento(tela, (x, y - 2), (x, y + 2), 0.4, 0.4, R["manto_scuro"], "costole", separa=False)
    return (v.prof((g["anche"] + g["spalle"]) / 2) + 0.2, 1.4, f)


EXTRA = (_corna, _costole)


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
