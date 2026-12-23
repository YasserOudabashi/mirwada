"""Il cinghiale (fauna, specie `cinghiale`), a griglia: tozzo e gobbo, setole scure ritte sul dorso, testa grossa a
cuneo col grugno chiaro, zanne bianche, zampe corte, codino sottile. Da fermo raspa la terra con lo zoccolo; in fuga
trotta a testa bassa."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=11.0, largo=3.2, zampa=(3.8, 3.6), collo=2.0, piedi_pari=True)
R = {"manto": Rampa("brown_dd", "brown_d", "brown"), "manto_scuro": Rampa("ink", "brown_dd", "brown_d"),
     "piede": Rampa("ink", "ink", "brown_dd"), "setole": Rampa("ink", "brown_dd", "brown_d"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"b": colore("brown_d"), "B": colore("brown_dd"), "p": colore("tan"), "E": colore("ink"), "K": colore("ink"),
     "w": colore("white")}
TESTA = {
    "down": [".b........b.", "bBb......bBb", "bBBbbbbbbBBb", "BBEBBBBBBEBB", "BBBBBBBBBBBB", "wBBbppppbBBw",
             ".w.bpKKpb.w.", "...bppppb...", "....bbbb...."],
    "up": [".b........b.", "bBb......bBb", "bBBBBBBBBBBb", "BBBBbBBbBBBB", "BBBBBBBBBBBB", ".BBBBBBBBBB.",
           "..BBBBBBBB..", "....BBBB...."],
    "left": [".....bb.....", "....bBBb....", "...bBBBBBb..", "..bBEBBBBBb.", ".bbBBBBBBBb.", "pbbBBBBBBb..",
             "pwbBBBBBb...", ".wwbbBBb....", "..w.bbb....."],
}
B = dict(zampa=(2.4, 2.8, 1.1), corpo=(4.6, 5.8), coda="sottile", muso=3, testa_dy=1)


def _setole(tela, v, g, posa):
    """Cresta di setole ritte lungo il dorso, piu' alte sulle spalle."""
    def f():
        for k in range(7):
            t = k / 6
            base = g["anche"] + (g["spalle"] - g["anche"]) * t + g["su"] * (4.0 + 1.6 * t)
            tip = base + g["su"] * (1.8 + 1.6 * t) + np.array([0, -0.8, 0])
            segmento(tela, v.xy(base), v.xy(tip), 1.2, 0.3, R["setole"], "setole", uniti=("corpo",))
    return (v.prof((g["anche"] + g["spalle"]) / 2) + 0.2, 1.5, f)


EXTRA = (_setole,)
BASSO = dict(testa=(34, 0), piega=9, post_l=(-8, 3, 6), post_r=(6, 3, 6))
ANIM = _bestia.fauna(
    # raspa la terra con lo zoccolo, a testa bassa
    idle=[dict(BASSO, ant_l=(38, 2, -84), coda=(40, 0)), dict(BASSO, ant_l=(6, 2, -10), coda=(20, 30), zolle=(5, 1, 0.35)),
          dict(BASSO, ant_l=(-34, 2, -14), coda=(50, 0), zolle=(4, 1, 0.65), testa=(40, 0)),
          dict(BASSO, ant_l=(4, 2, -50), coda=(20, -30), testa=(28, 0))],
    fuga=_bestia.andatura("trotto", ampia=36, alza=76, alto=2.0, becco=7, coda=(70, 0), testa=24))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
