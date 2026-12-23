"""La lontra (fauna, specie `lontra`), a griglia: lunga e bassa, pelo bruno lucido bagnato, muso chiaro coi baffi,
occhietti neri, coda grossa che si assottiglia, zampe palmate. Dritta in piedi si guarda intorno sfregandosi le
zampette; scappa a balzi inarcando la schiena."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=9.0, largo=1.8, zampa=(2.2, 2.2), collo=2.4, piedi_pari=True)
R = {"manto": Rampa("brown_dd", "brown_d", "brown"), "manto_scuro": Rampa("ink", "brown_dd", "brown_d"), "piede": Rampa("ink", "brown_dd", "brown_d"), "pancia": Rampa("brown", "tan", "cream"), "coda": Rampa("brown_dd", "brown_d", "brown"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"b": colore("brown_d"), "t": colore("tan"), "c": colore("cream"), "E": colore("ink"), "K": colore("ink"), "w": colore("white")}
TESTA = {
    "down": [".b...b.", "bbbbbbb", "bEbbbEb", "bttttb.", "wtKKtw.", ".tttt.."],
    "up": [".b...b.", "bbbbbbb", "bbbbbbb", ".bbbbb."],
    "left": ["..bb..", ".bbbb.", "bEbbb.", "ttbb..", "Ktt...", ],
}
B = dict(zampa=(1.0, 1.2, 0.6), corpo=(2.2, 2.4), coda="folta", pancia=True, collo=1.6, muso=2)
EXTRA = ()

SU = dict(_bestia.ritto(-78, zampe=(52, -10, 30), post=(30, 8, 52)), coda=(-14, 0), testa_off=(0, 0.6, 1.6))
ANIM = _bestia.fauna(
    # dritta come un palo, si guarda intorno sfregandosi le zampette
    idle=[dict(SU, testa=(-2, -34)), dict(SU, testa=(4, 0), ant_l=(58, -10, 36)), dict(SU, testa=(-2, 34), piega=-82),
          dict(SU, testa=(4, 0), ant_r=(58, -10, 36))],
    fuga=_bestia.andatura("balzi", ampia=48, dietro=56, alza=60, alto=3.5, becco=16, arco=2.4, coda=(0, 0), testa=6))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
