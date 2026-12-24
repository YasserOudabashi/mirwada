"""Il contrabbandiere con la balestra (nemico_base, aspetto contrabbandiere_balestra), a griglia: berretto di lana
verde scuro, cicatrice sulla guancia, barba nera corta, sciarpa color sabbia, giaccone di cuoio scuro con la
bandoliera dei dardi, pantaloni grigi, stivali; la balestra di legno con l'arco di ferro. La tiene
a due mani, mira in ginocchio, il dardo parte e il rinculo gliela alza. Pose sue (_mosse.py)."""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=10.5, busto=12.2, spalle=6.4, fianchi=2.8, braccio=5.4, avambraccio=5.0, coscia=5.2, stinco=5.4, piede=2.4, collo=0.4)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "giaccone": Rampa("ink", "brown_dd", "brown_d"),
     "pantaloni": Rampa("slate_d", "slate", "grey"), "stivali": Rampa("ink", "brown_dd", "brown_d"),
     "sciarpa": Rampa("brown", "tan", "cream"), "legno": Rampa("brown_d", "brown", "tan"),
     "ferro": Rampa("slate", "grey", "grey_l", riflesso="white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("red_d", "red_d", "red"),
     "luce": Rampa("blue", "cyan", "white")}
M = {"B": colore("green_d"), "b": colore("teal_d"), "S": colore("skin_m"), "d": colore("brown"), "K": colore("ink"), "r": colore("pink"), "E": colore("ink"), "w": colore("white"), "n": colore("ink")}
TESTA = {
    "down": ["...BBBBBBBB...", "..BbBBBBBBBB..", "..BBBBBBBBBB..", "..bbbbbbbbbb..", "..SKKSSSSKKS..", "..SwESSSSEwr..", "..SSSSddSSrS..", "..nnSSSSSSnn..", "...nnnnnnnn...", "....nnnnnn...."],
    "up": ["...BBBBBBBB...", "..BbBBBBBBBB..", "..BBBBBBBBBB..", "..bbbbbbbbbb..", "..nnnnnnnnnn..", "..nnnnnnnnnn..", "...nnnnnnnn...", "....dddddd...."],
    "left": ["....BBBBBBB...", "...BbBBBBBBB..", "...BBBBBBBBB..", "...bbbbbbbbb..", "..KKSSSSnnnn..", "..wESSSrnnnn..", ".SSSSSrSnnn...", "..nnSSSSnn....", "..nnnnnnn.....", "...nnnnn......"],
}
S = dict(P.S, falde=3.0, sciarpa=True, fiale=False, busto="giaccone", braccio="giaccone", avambraccio="giaccone", gamba="pantaloni", piede="stivali", camicia=None, larghezza=(5.6, 6.6),
         arma=dict(manico=3.0, guardia=0, lama=11.0, spessa=(1.5, 1.1), punta=0, rampa="legno", elsa="legno", metallo="legno"))


def _arco(tela, v, g, posa):
    """L'arco di ferro in cima al fusto, la corda (`corda` 1: tesa, 0: scoccata) e il dardo (`dardo`: 0 niente, fino a
    1 pronto sul fusto, poi quanto e' volato in avanti)."""
    d, pomo = g["arma_d"], g["arma_pomo"]
    lato = np.cross(d, np.array([0, 0, 1.0]))
    lato = lato / max(np.linalg.norm(lato), 1e-6)
    lato = lato * 0.75 if posa.get("arma_a_terra") else lato + np.array([0, 0, 0.4])   # inclinata: si vede di profilo
    testa = pomo + d * 10.0
    tesa = posa.get("corda") or 0
    punte = [testa + lato * s * 5.4 - d * (3.2 if tesa else 1.4) for s in (1, -1)]
    dardo = posa.get("dardo") or 0

    def f():
        nocca = pomo + d * (4.0 if tesa else 8.4)
        for p in punte:
            segmento(tela, v.xy(p), v.xy(nocca), 0.45, 0.45, None, "corda", separa=False, colore_fisso=colore("cream"))
        for p in punte:
            segmento(tela, v.xy(testa), v.xy(p), 1.1, 0.8, R["ferro"], "arco", uniti=("arma", "corda"))
        if 0 < dardo <= 1:
            segmento(tela, v.xy(pomo + d * 5 + np.array([0, 0, 1.0])), v.xy(pomo + d * 13 + np.array([0, 0, 1.0])), 0.6, 0.6,
                     R["ferro"], "dardo", separa=False)
    return (v.prof(testa) + 0.3, 2.6, f)


def _dardo(tela, v, g, posa):
    """Il dardo in volo, dritto davanti, e lo sbuffo di quando scocca."""
    dardo = posa.get("dardo") or 0
    c = np.array([0.0, 9.0 + dardo, g["spalla_r"][2] - 1.5])

    def f():
        if dardo <= 1:
            return
        a, b = v.xy(c), v.xy(c + np.array([0, 5.5, 0]))
        segmento(tela, a, b, 0.7, 0.7, R["legno"], "volo")
        segmento(tela, v.xy(c + np.array([0, 4.5, 0])), v.xy(c + np.array([0, 6.5, 0])), 1.2, 0.5, R["ferro"], "volo",
                 uniti=("volo",))
        segmento(tela, v.xy(c - np.array([0, 1.0, 0])), a, 1.2, 0.8, R["sangue"], "volo", uniti=("volo",))    # le penne
        if posa.get("scoppio"):
            for s in (-1, 1):
                q = v.xy(c + np.array([s * 3.0, -2.5, 1.5 * s]))
                segmento(tela, q, q, 1.2, 1.2, R["sciarpa"], "sbuffo", separa=False)
    return (v.prof(c) + 1.0, 5, f)


EXTRA = (_arco, _dardo)

ANIM = _mosse.BALESTRA


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
