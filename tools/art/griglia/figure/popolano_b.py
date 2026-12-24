"""Una lavandaia di Mirwada (personaggio, aspetto popolano_b), a griglia: pelle scura, il fazzoletto bianco annodato, la gonna rossa
rimboccata, le braccia forti e un cesto di panni in fianco da cui pende una manica. Da ferma sistema il cesto, si asciuga la
fronte, e la manica saluta da sola; cammina ancheggiando col cesto."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=11.0, busto=11.0, spalle=5.4, fianchi=3.0, braccio=5.4, avambraccio=5.0, coscia=5.6, stinco=5.4, piede=2.4, collo=0.9)
R = {"pelle": Rampa("brown_d", "brown", "tan"), "corpetto": Rampa("tan", "cream", "white"), "gonna": Rampa("brown_dd", "red_d", "red"), "cesto": Rampa("orange_d", "tan", "cream"), "panni": Rampa("grey_l", "white", "white"), "azzurro": Rampa("blue_d", "blue", "cyan"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "lino": Rampa("grey", "grey_l", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"F": colore("white"), "f": colore("grey_l"), "H": colore("ink"), "S": colore("brown"), "s": colore("brown_d"), "l": colore("tan"), "K": colore("ink"), "w": colore("white"), "m": colore("red_d"), "o": colore("amber")}
TESTA = {
    "down": ["....FFFFFF....", "...FFFFFFFF...", "..FFFFFFFFFf..", "..FFFFFFFFFf..", "..fHHFFFFHHf..", "..HSSSSSSSSH..", "..SSSSSSSSSS..", "..SKwSSSSwKS..", ".oSSSSssSSSSo.", "..SSSmmmmSSS..", "...SSSSSSSS...", "....ssssss...."],
    "up": ["....FFFFFF....", "...FFFFFFFF...", "..FFFFFFFFFf..", "..FFFFFFFFFf..", "..FFFFFFFFFf..", "..fFFFFFFFff..", "...fFFFFff....", "..HHffFfHHH...", "...HHfFfHH....", "....sf.fs.....", "....ssssss....", ".............."],
    "left": ["....FFFFFF....", "...FFFFFFFF...", "..FFFFFFFFFf..", "..FFFFFFFFFff.", "..fHHFFFFFffff", "..SSSHHFFf..f.", "..SSSSHHHH....", "..KwSSSHHH....", ".SSSSSoHH.....", "..mmSSSs......", "..SSSSs.......", "...SSS........"],
}
S = dict(P.S, profilo=0.76, falde=0.0, sciarpa=False, fiale=False, busto="corpetto", braccio="corpetto", avambraccio="pelle", gamba="pelle", piede="cuoio", camicia=None, larghezza=(4.8, 5.4), arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _cesto(tela, v, g, posa):
    o = posa.get("manica") or 0
    c = g["bacino"] - g["destra"] * 8 + np.array([0, 2.5, 3.0])

    def f():
        x, y = v.xy(c)
        x, y = A.dentro(tela, (x, y), 9)
        for i, r in enumerate(("panni", "azzurro", "panni")):
            L.punto(tela, x - 3 + i * 3, y - 3 - (i == 1), 2.8, R[r], f"panno{i}")
        z = (x + 6 + 1.5 * o, y + 5 - 3 * max(o, 0))
        L.pezza(tela, [(x - 6.5, y - 2), (x + 6.5, y - 2), (x + 5, y + 4), (x - 5, y + 4)], R["cesto"], "cesto")
        for i in range(3):
            L.riga(tela, (x - 4 + i * 4, y - 1), (x - 3.4 + i * 3.4, y + 3.4), 0.4, "orange_d", "cesto")
        segmento(tela, (x + 5, y - 2.4), z, 1.6, 1.4, R["azzurro"], "manica")
        q = v.xy(g["mano_l"])
        L.punto(tela, q[0], q[1], 1.8, R["pelle"], "presa")
    return (v.prof(c) + 4.5, 2.5, f)


EXTRA = (A.gonna(R, "gonna", 9.0, 8.0, orlo="lino", balza="brown_dd"), _cesto)
_B = dict(piega=3, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(20, 40, 50), braccio_r=(6, 16, 14), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(50, -30, 40), respiro=0.4, manica=0.3), dict(braccio_r=(56, -34, 40), respiro=0.7, manica=1.0, bob=0.4), dict(braccio_r=(110, 20, 96), respiro=0.7, manica=-0.4, testa_off=(0, -0.3, 0.3)), dict(braccio_r=(112, 14, 100), respiro=0.4, manica=0.8, testa_off=(0, -0.3, 0.3)), dict(braccio_r=(40, 20, 40), manica=0.2)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.75, 0, 0.5, 3), [dict(piega=4, inclina=4 * np.sin(i * np.pi / 4), gonna=2 * np.sin(i * np.pi / 4), braccio_r=(26 * np.cos(i * np.pi / 4), 14, 14), manica=np.sin(i * np.pi / 2)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
