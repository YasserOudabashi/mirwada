"""Il tasso (fauna, specie `tasso`), a griglia: basso e largo, pelo grigio argento, testa bianca con le due strisce
nere dal naso alle orecchie, zampe corte nere con gli unghioni. Scava a zampate e la terra vola dietro; in fuga trotta
a testa bassa."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=8.0, largo=2.8, zampa=(2.4, 2.4), collo=1.8, piedi_pari=True)
R = {"manto": Rampa("slate", "grey", "grey_l"), "manto_scuro": Rampa("slate_d", "slate", "grey"), "piede": Rampa("ink", "ink", "slate_d"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"w": colore("white"), "k": colore("ink"), "g": colore("grey"), "E": colore("ink"), "n": colore("ink")}
TESTA = {
    "down": ["g.......g", "gwkkwkkwg", ".wkkwkkw.", ".wkEwEkw.", "..wkwkw..", "...wnw..."],
    "up": ["g.......g", "ggkkgkkgg", ".gkkgkkg.", ".ggggggg.", "..ggggg.."],
    "left": ["...gg...", "..wkkgg.", ".wkEkgg.", "wwkkgg..", "nwwg....", ],
}
B = dict(zampa=(1.8, 2.0, 0.9), corpo=(3.6, 4.0), coda="corta", muso=2)
EXTRA = ()

SCAVA = dict(piega=12, bruca=0.6, bruca_z=4.0, coda=(20, 0), post_l=(-10, 4, 6), post_r=(8, 4, 6))
ANIM = _bestia.fauna(
    # scava a zampate, una e poi l'altra, la terra vola dietro
    idle=[dict(SCAVA, ant_l=(58, 2, -30), ant_r=(-34, 2, 0), zolle=(-6, -1, 0.4)), dict(SCAVA, ant_l=(10, 2, -10), ant_r=(10, 2, -70), zolle=(-7, -1, 0.75), avanti=0.6),
          dict(SCAVA, ant_l=(-34, 2, 0), ant_r=(58, 2, -30), zolle=(-6, -1, 0.4)), dict(SCAVA, ant_l=(10, 2, -70), ant_r=(10, 2, -10), zolle=(-7, -1, 0.75), avanti=0.6)],
    fuga=_bestia.andatura("trotto", ampia=44, alza=80, alto=1.4, becco=8, coda=(10, 0), testa=22, dondola=8))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
