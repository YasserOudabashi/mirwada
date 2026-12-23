"""La lepre (fauna, specie `lepre`), a griglia: piccola, orecchie lunghe con la punta scura, manto fulvo, pancia e
muso crema, coda a fiocco bianca. Rosicchia l'erba accucciata, poi si drizza e si guarda intorno; in fuga fa balzi
lunghi."""
import sys

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore

CORPO = Quadrupede(lungo=6.0, largo=1.6, zampa=(3.2, 3.2), collo=2.5, piedi_pari=True)
R = {"manto": Rampa("brown", "tan", "cream"), "manto_scuro": Rampa("brown_d", "brown", "tan"),
     "piede": Rampa("brown", "tan", "cream"), "pancia": Rampa("tan", "cream", "white"),
     "punta": Rampa("grey_l", "white", "white"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"t": colore("tan"), "b": colore("brown"), "c": colore("cream"), "E": colore("ink"), "n": colore("pink")}
TESTA = {
    "down": ["..t...t..", ".tbt.tbt.", ".tbt.tbt.", ".tbt.tbt.", ".ttttttt.", "ttEtttEtt", "ttttttttt", ".tttnttt.",
             "..ccccc..", "...ccc..."],
    "up": ["..t...t..", ".tbt.tbt.", ".tbt.tbt.", ".tbt.tbt.", ".ttttttt.", "tbtttttbt", "ttbbbbbtt", ".ttbbbtt.",
           "..ttttt.."],
    "left": ["....tt...", "....tbt..", "....tbt..", "...ttbt..", "..tttttt.", ".tEttttb.", "tttttttb.", "nctttttb.",
             ".ccctb..."],
}
B = dict(zampa=(1.6, 2.2, 0.8), corpo=(2.6, 2.2), coda="fiocco", pancia=True, collo=1.2, muso=1, testa_dy=-2)
FERMA = dict(post_l=(58, 6, 96), post_r=(58, 6, 96), coda=(30, 0))
SU = dict(_bestia.ritto(-70, zampe=(30, 6, -40), post=(48, 8, 84)), coda=(10, 0))
ANIM = _bestia.fauna(
    # rosicchia accucciata, poi si drizza con le orecchie su e si guarda intorno
    idle=[dict(FERMA, testa=(48, 0), piega=8, bruca=0.35, erba=1), dict(FERMA, testa=(34, 0), piega=6, bruca=0.2, erba=0.5),
          dict(SU, testa=(-6, 0)), dict(SU, testa=(0, 34))],
    fuga=_bestia.andatura("balzi", ampia=46, dietro=66, alza=80, alto=7.5, becco=16, arco=1.6, coda=(70, 0), testa=-4))


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
