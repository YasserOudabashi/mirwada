"""Un facchino di Mirwada (personaggio, aspetto popolano_a), a griglia: camicia a righe con le maniche rimboccate, bretelle,
cappello floscio, il gancio alla cintura e una mela. Da fermo lancia la mela, la riprende e la morde; cammina con le mani in
tasca."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=11.5, busto=11.5, spalle=5.8, fianchi=2.8, braccio=5.6, avambraccio=5.2, coscia=5.8, stinco=5.8, piede=2.6, collo=0.6)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "camicia": Rampa("tan", "cream", "white"), "braghe": Rampa("navy", "slate_d", "slate"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "mela": Rampa("red_d", "red", "pink"), "ferro": Rampa("slate_d", "slate", "grey_l"), "sangue": Rampa("red_d", "red", "red")}
M = {"C": colore("brown_d"), "c": colore("brown"), "n": colore("brown_dd"), "S": colore("skin_m"), "l": colore("skin_l"), "K": colore("ink"), "H": colore("brown_dd"), "s": colore("brown"), "w": colore("white")}
TESTA = {
    "down": ["....CCCCCC....", "..CCcCCCCCCC..", ".CcCCCCCCCCCC.", ".nnnnnnnnnnnn.", "..HSSSSSSSSH..", "..HSSSSSSSSH..", "..SHHSSSSHHS..", "..SwKSSSSKwS..", "..SSSSssSSSS..", "..sSSSSSSSSs..", "...sSKKKSSs...", "....ssssss...."],
    "up": ["....CCCCCC....", "..CCcCCCCCCC..", ".CcCCCCCCCCCC.", ".nnnnnnnnnnnn.", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..SHHHHHHHHS..", "...HHHHHHHH...", "....SSSSSS....", "....ssssss....", ".............."],
    "left": ["....CCCCCC....", "..CCcCCCCCCC..", ".CcCCCCCCCCCC.", ".nnnnnnnnnnn..", "...SSSSHHHHH..", "...SSSSSHHHH..", "..HHSSSsHHHH..", "..wKSSSsHHHH..", ".SSSSSSSHHH...", "..SSSSSssH....", "..KKSSSs......", "...ssss......."],
}
S = dict(P.S, profilo=0.8, falde=0.0, sciarpa=False, fiale=False, busto="camicia", braccio="camicia", avambraccio="pelle", gamba="braghe", piede="cuoio", camicia=None, larghezza=(5.2, 5.8), arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _addosso(tela, v, g, posa):
    s = L.lato(v)

    def f():
        a, b = v.xy(g["collo"]), v.xy(g["bacino"])
        w = 4.4 if not s else 2.6
        for i in range(4):
            y = a[1] + 2 + i * (b[1] - a[1] - 2) / 4
            L.riga(tela, (a[0] - w, y), (a[0] + w, y), 0.4, "slate", "busto")
        for e in ((-1, 1) if not s else (0,)):
            segmento(tela, (a[0] + e * 3, a[1] + 0.6), (b[0] + e * 3, b[1]), 0.8, 0.8, R["cuoio"], f"bretella{e}")
        q = v.xy(g["bacino"] + g["destra"] * 4.6 + np.array([0, 2.0, 0]))
        segmento(tela, q, (q[0], q[1] + 4), 0.7, 0.7, R["ferro"], "gancio")
        L.riga(tela, (q[0], q[1] + 4.6), (q[0] - 1.8, q[1] + 3.6), 0.6, "grey_l", "gancio")
    return (v.prof(g["bacino"]) + 3.0, 1.6, f)


def _mela(tela, v, g, posa):
    k = posa.get("mela")

    def f():
        if k is None or k < 0:
            return
        x, y = v.xy(g["mano_r"])
        L.punto(tela, x, y - 2.4 - k, 2.1, R["mela"], "mela")
        L.riga(tela, (x + 0.4, y - 4.8 - k), (x + 1, y - 5.4 - k), 0.5, "green_m", "mela")
        if posa.get("morso"):
            L.punto(tela, x + 1.4, y - 2.6, 1.1, None, "mela", "cream", separa=False)
    return (v.prof(g["mano_r"]) + 3.0 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


EXTRA = (_addosso, _mela)
_B = dict(piega=3, gamba_l=(4, 5, 4), gamba_r=(-4, 5, 6), braccio_l=(-8, 14, 40), braccio_r=(40, 12, 56), arma=(60, 0), mela=0)
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(mela=8, braccio_r=(52, 12, 56), testa_off=(0, 0, 0.6), respiro=0.4), dict(mela=11, braccio_r=(54, 12, 54), testa_off=(0, 0, 0.8), respiro=0.6), dict(mela=2, braccio_r=(44, 12, 58), respiro=0.6), dict(braccio_r=(70, -2, 102), morso=1, respiro=0.4), dict(braccio_r=(56, 6, 80), morso=1)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.85, 0, 0.7, 4), [dict(mela=-1, piega=5, inclina=2.5 * np.sin(i * np.pi / 4), braccio_l=(-14, 18, 44), braccio_r=(-14, 18, 44)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
