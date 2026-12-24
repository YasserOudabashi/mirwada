"""L'orso bruno (fauna, specie `orso`), a griglia: grosso e pesante, gobba sulle spalle, orecchie tonde, muso chiaro
col naso nero, zampe larghe. Si drizza in piedi e fiuta l'aria di qua e di la'; in fuga trotta goffo e dondolante."""
import sys

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore

CORPO = Quadrupede(lungo=12.0, largo=3.8, zampa=(5.0, 4.8), collo=2.5, piedi_pari=True)
R = {"manto": Rampa("brown_dd", "brown_d", "brown"), "manto_scuro": Rampa("ink", "brown_dd", "brown_d"),
     "piede": Rampa("ink", "brown_dd", "brown_d"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"b": colore("brown_d"), "B": colore("brown_dd"), "t": colore("tan"), "E": colore("ink"), "K": colore("ink")}
TESTA = {
    "down": [".bb......bb.", "bBBb....bBBb", "bBbbbbbbbbBb", ".bbbbbbbbbb.", "bbEbbbbbbEbb", "bbbbttttbbbb",
             "bbbttKKttbbb", ".bbttttttbb.", "..bbttttbb..", "....bbbb...."],
    "up": [".bb......bb.", "bBBb....bBBb", "bBbbbbbbbbBb", ".bbbbbbbbbb.", "bbbbbbbbbbbb", "bbbbbbbbbbbb",
           ".bbbbbbbbbb.", "..bbbbbbbb..", "....bbbb...."],
    "left": [".....bb.....", "....bBBb....", "...bbbbbbb..", "..bEbbbbbbB.", ".tbbbbbbbbB.", "ttttbbbbbBB.",
             "Kttttbbbbb..", ".ttttbbbb...", "..bbbbbb...."],
}
B = dict(zampa=(3.0, 3.4, 1.5), corpo=(5.4, 6.6), coda="corta", muso=3, testa_dy=1)
SU = dict(_bestia.ritto(-74, zampe=(30, 20, -26), post=(8, 10, 14)), coda=(0, 0), testa_off=(0, 3.0, 6.5))
ANIM = _bestia.fauna(
    # si drizza in piedi e fiuta l'aria di qua e di la', le zampe che penzolano
    idle=[dict(SU, testa=(-10, -26)), dict(SU, testa=(-24, 0), piega=-76, ant_l=(46, 20, -20)),
          dict(SU, testa=(-10, 26), piega=-72), dict(SU, testa=(4, 0), piega=-68, ant_r=(46, 20, -20))],
    fuga=_bestia.andatura("trotto", ampia=34, alza=60, alto=1.4, becco=12, coda=(20, 0), testa=12, dondola=26))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
