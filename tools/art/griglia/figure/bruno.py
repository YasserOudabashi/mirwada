"""Bruno Calafato (personaggio, aspetto contrabbandiere), a griglia: porta fuori di notte quello che di giorno non si puo'. Basso e
largo, il giaccone blu da marinaio col bavero alzato, la sciarpa turchese, il berretto di lana, la barba nera e un orecchino;
sotto il braccio una cassa coperta da un telo, con un'etichetta strappata. Da fermo solleva un angolo del telo, ci guarda
dentro, lo ricopre e si volta a vedere se qualcuno ha visto. Cammina chino con la cassa in spalla."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=9.5, busto=11.5, spalle=6.8, fianchi=3.4, braccio=5.2, avambraccio=5.0, coscia=4.8, stinco=4.8, piede=2.6, collo=0.2)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "giacca": Rampa("ink", "navy", "slate_d"), "bavero": Rampa("navy", "slate_d", "slate"), "sciarpa": Rampa("blue", "cyan", "white"), "braghe": Rampa("brown_dd", "brown_d", "brown"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "cassa": Rampa("brown_d", "brown", "tan"), "telo": Rampa("grey", "tan", "cream"), "oro": Rampa("orange_d", "amber", "yellow"), "ombra": Rampa("ink", "purple_d", "purple"), "sangue": Rampa("red_d", "red", "red")}
M = {"L": colore("rust"), "l": colore("orange"), "n": colore("red_d"), "S": colore("skin_m"), "s": colore("brown"), "K": colore("ink"), "B": colore("ink"), "b": colore("slate_d"), "y": colore("yellow"), "w": colore("white")}
TESTA = {
    "down": [".....LLLL.....", "....LlLLLL....", "...LlLLLLLL...", "..LLLLLLLLLL..", "..nnnnnnnnnn..", "..BSSSSSSSSB..", "..BBBSSSBBBB..", "..SwKSSSwKSS..", ".ySSSSssSSSS..", "..BBSbbbbSBB..", "..BBBBKKBBBB..", "...BBBBBBBB...", "....BBbbBB...."],
    "up": [".....LLLL.....", "....LlLLLL....", "...LlLLLLLL...", "..LLLLLLLLLL..", "..nnnnnnnnnn..", "..BBBBBBBBBB..", "..BBBBBBBBBB..", "..BBBBBBBBBB..", "..sBBBBBBBBs..", "...ssssssss...", "....ssssss....", "..............", ".............."],
    "left": [".....LLLL.....", "....LlLLLL....", "...LlLLLLLL...", "..LLLLLLLLLL..", "..nnnnnnnnnn..", "...SSSSBBBBB..", "..BBBSSSBBBB..", "..wKSSSsBBBB..", ".SSSSSSyBBB...", "..bbbBBBBB....", "..KBBBBBBB....", "..BBBBBBB.....", "...bBBB......."],
}
S = dict(P.S, profilo=0.8, falde=5.0, sciarpa=True, fiale=False, busto="giacca", braccio="giacca", avambraccio="giacca", gamba="braghe", piede="cuoio", camicia=None, larghezza=(6.4, 7.4), spessore=1.1, testa_su=4.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="oro"))


def _cassa(tela, v, g, posa):
    """La cassa col telo (`scopre` 0..1: l'angolo alzato, dentro si vede qualcosa che brilla); `spalla`: portata in spalla."""
    s = L.lato(v)
    k = posa.get("scopre") or 0
    if posa.get("spalla"):
        c = g["spalle_c"] + g["destra"] * 11 + g["su"] * 6.5 - np.array([0, 2.0, 0])
    else:
        c = g["mano_l"] + np.array([-0.5, 1.5, 2.5])

    def f():
        x, y = v.xy(c)
        w, h = (6.2 if not s else 5.2), 4.6
        L.pezza(tela, [(x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h)], R["cassa"], "cassa")
        L.riga(tela, (x - w, y + 1.4), (x + w, y + 1.4), 0.4, "brown_d", "cassa")
        L.riga(tela, (x + w - 3, y + 2.8), (x + w - 1.4, y + 2.8), 0.8, "cream", "cassa")
        L.pezza(tela, [(x - w - 1, y - h - 1.4), (x + w + 1 - 4 * k, y - h - 1.4 - 2 * k), (x + w + 1 - 5 * k, y + 1.6 - 5 * k), (x + w * 0.3, y + 0.2 - 2 * k), (x - w * 0.2, y + 2.4), (x - w - 1, y + 0.8)], R["telo"], "telo")
        L.riga(tela, (x - w * 0.2, y - h - 1), (x - w * 0.2, y + 1.6), 0.45, "brown", "telo")
        if k > 0.4 and v.dir != "up":
            L.riga(tela, (x + w - 2.4, y - h + 0.8), (x + w - 0.8, y - h + 0.8), 0.9, "purple", "dentro")
            L.riga(tela, (x + w - 1.6, y - h + 0.8), (x + w - 1.6, y - h + 0.8), 0.5, "white", "dentro")
        q = v.xy(g["mano_r"] if posa.get("spalla") else g["mano_l"])
        L.punto(tela, q[0], q[1], 1.8, R["pelle"], "presa")
    return (v.prof(c) + (3.0 if v.dir != "up" else -1.0), 2.4, f)


EXTRA = (_cassa,)
_B = dict(piega=8, gamba_l=(6, 6, 10), gamba_r=(-4, 6, 8), braccio_l=(34, 16, 62), braccio_r=(8, 18, 20), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(52, -14, 70), scopre=0.6, testa_off=(-1, 0.6, -0.8), respiro=0.4), dict(braccio_r=(54, -14, 74), scopre=1.0, testa_off=(-1.2, 0.8, -1.2), respiro=0.7), dict(braccio_r=(44, -10, 66), scopre=0.0, respiro=0.6, testa_off=(0, 0, 0)), dict(testa_off=(1.6, 0, 0.4), respiro=0.4, piega=5), dict(testa_off=(-1.6, 0, 0.4), piega=5)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.75, 10, 0.6, 5), [dict(piega=17, spalla=1, braccio_r=(150, 34, 46), inclina=-4, braccio_l=(-20 * np.cos(i * np.pi / 4), 16, 30), testa_off=(0.8 * np.sin(i * np.pi / 4), 0, 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
