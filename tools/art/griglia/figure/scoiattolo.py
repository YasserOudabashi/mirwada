"""Lo scoiattolo (fauna, specie `scoiattolo`), a griglia: piccolo e rosso fuoco, pancia bianca, orecchie a pennello,
coda enorme e folta piegata in su sopra la schiena. Seduto, rosicchia una ghianda che tiene fra le zampe; scappa a
balzi."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=4.0, largo=1.4, zampa=(2.0, 2.4), collo=1.6, piedi_pari=True)
R = {"manto": Rampa("red_d", "rust", "orange"), "manto_scuro": Rampa("brown_dd", "red_d", "rust"), "piede": Rampa("red_d", "rust", "orange"), "pancia": Rampa("grey_l", "white", "white"), "coda": Rampa("red_d", "rust", "orange"), "punta": Rampa("rust", "orange", "amber"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"o": colore("orange"), "r": colore("rust"), "w": colore("white"), "E": colore("ink"), "K": colore("ink")}
TESTA = {
    "down": ["r...r", "rorro", "oEoEo", "owwwo", ".wKw."],
    "up": ["r...r", "rorro", "ooooo", ".ooo."],
    "left": [".r.r.", ".oro.", "Eooo.", "wwo..", "K...."],
}
B = dict(zampa=(0.8, 1.0, 0.5), corpo=(1.8, 2.0), coda="folta", pancia=True, collo=1.0, muso=1, testa_dy=-1)


def _ghianda(tela, v, g, posa):
    """La ghianda che tiene fra le zampe davanti e rosicchia."""
    c = (g["ant_l_2"] + g["ant_r_2"]) / 2 + np.array([0, 0.8, 0.6])

    def f():
        if not posa.get("ghianda"):
            return
        x, y = v.xy(c)
        segmento(tela, (x, y - 0.4), (x, y + 0.8), 1.3, 1.0, None, "ghianda", colore_fisso=colore("tan"))
        segmento(tela, (x - 0.8, y - 1.2), (x + 0.8, y - 1.2), 0.7, 0.7, None, "ghianda", separa=False,
                 colore_fisso=colore("brown_d"))
    return (v.prof(c) + 0.6, 3.6, f)


EXTRA = (_ghianda,)

SEDUTO = dict(_bestia.seduto(CORPO, post=(80, 10, 124), ant=(-4, 2, 0)), piega=-62, ant_l=(40, -8, 84), ant_r=(40, -8, 84))
ANIM = _bestia.fauna(
    # seduto con la ghianda fra le zampe, rosicchia; la coda freme sopra la schiena
    idle=[dict(SEDUTO, testa=(30, 0), coda=(98, 0), ghianda=1), dict(SEDUTO, testa=(16, 0), coda=(104, 10), ghianda=1),
          dict(SEDUTO, testa=(30, 0), coda=(94, 0), ghianda=1), dict(SEDUTO, testa=(-6, 26), coda=(88, -10), ghianda=1, piega=-68)],
    fuga=_bestia.andatura("balzi", ampia=50, dietro=62, alza=70, alto=6.5, becco=18, arco=1.0, coda=(36, 0), testa=0))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
