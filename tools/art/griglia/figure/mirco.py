"""Mirco Lanterna (personaggio, aspetto amico), a griglia: accendeva i lampioni della piazza. Un omone buono coi capelli e la
barba grigi, il berretto verde coi galloni d'ottone, la giacca verde da lampionaio con le toppe ai gomiti, la scala a pioli in
spalla e la pertica con lo stoppino acceso in cima. Alla cintura una lanterna, e al polso la cuffietta del figlio. Da fermo
alza la pertica verso un lampione che non c'e', aspetta che prenda, e la riabbassa."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=11.0, busto=12.0, spalle=6.2, fianchi=3.0, braccio=5.6, avambraccio=5.2, coscia=5.6, stinco=5.4, piede=2.6, collo=0.6)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "giacca": Rampa("teal_d", "green_d", "green_m"), "braghe": Rampa("slate_d", "slate", "grey"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "legno": Rampa("brown_d", "brown", "tan"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "luce": Rampa("orange", "yellow", "white"), "cuffia": Rampa("blue", "cyan", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"G": colore("green_d"), "g": colore("green_m"), "n": colore("teal_d"), "y": colore("yellow"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "B": colore("grey_l"), "b": colore("grey"), "r": colore("rust")}
TESTA = {
    "down": ["....GGGGGG....", "...GgGGGGGG...", "..GgGGGGGGGG..", "..yyyyyyyyyy..", ".nnnnnnnnnnnn.", "..bSSSSSSSSb..", "..bKKSSSSKKb..", "..SSKSssSKSS..", "..BSSrssrSSB..", "..BBBBBBBBBB..", "..BBBBKKBBBB..", "...BBbBBbBB...", "....BBBBBB...."],
    "up": ["....GGGGGG....", "...GgGGGGGG...", "..GgGGGGGGGG..", "..yyyyyyyyyy..", "..GGGGGGGGGG..", "..bbbbbbbbbb..", "..bbbbbbbbbb..", "..bbbbbbbbbb..", "..sbbbbbbbbs..", "...ssssssss...", "....ssssss....", "..............", ".............."],
    "left": ["....GGGGGG....", "...GgGGGGGG...", "..GgGGGGGGGG..", "..yyyyyyyyyy..", ".nnnnnGGGGGG..", "...SSSSbbbbb..", "..KKSSSSbbbb..", "..SKSSSsbbbb..", ".SSSSSSBbbb...", "..BBBBBBBb....", ".BKBBBBBB.....", "..BBBbBB......", "...BBBB......."],
}
S = dict(P.S, profilo=0.85, falde=3.0, sciarpa=False, fiale=False, busto="giacca", braccio="giacca", avambraccio="giacca", gamba="braghe", piede="cuoio", camicia=None, larghezza=(6.2, 6.2),
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ottone"))


def _scala(tela, v, g, posa):
    s = L.lato(v)
    c = g["spalle_c"] - np.array([0, 5.0, 0]) - g["su"] * 3

    def f():
        x, y = v.xy(c)
        k = 1.0 if not s else 0.45
        for e in (-1, 1):
            segmento(tela, (x + e * 4.2 * k + 3, y - 15), (x + e * 4.2 * k - 3, y + 11), 0.9, 0.9, R["legno"], f"montante{e}")
        for i in range(5):
            t = i / 4
            q = (x + 2.6 - 5.2 * t, y - 12 + 21 * t)
            segmento(tela, (q[0] - 4 * k, q[1]), (q[0] + 4 * k, q[1]), 0.7, 0.7, R["legno"], "pioli", uniti=("montante-1", "montante1"))
    return (v.prof(c) - (1.0 if v.dir != "up" else -4.0), 0.5, f)


def _pertica(tela, v, g, posa):
    av, la = posa.get("palo") or (0, 0)

    def f():
        d = A.verso(av, la)
        m = g["mano_r"]
        a, b = v.xy(m - d * 11), A.dentro(tela, v.xy(m + d * 21), 8)
        segmento(tela, (a[0], min(a[1], v.piedi)), b, 0.9, 0.8, R["legno"], "pertica")
        L.punto(tela, b[0], b[1], 1.3, R["ottone"], "stoppino")
        k = posa.get("fiamma") or 1.0
        segmento(tela, (b[0], b[1] - 1.8), (b[0] + 0.4, b[1] - 2.6 - 1.4 * k), 1.6 * k, 0.5, R["luce"], "fiamma")
        q = v.xy(m)
        segmento(tela, q, q, 1.9, 1.9, R["pelle"], "pugno")
    return (v.prof(g["mano_r"]) + 2.2, 2.6, f)


def _cintura(tela, v, g, posa):
    """La lanterna al fianco che dondola, i galloni, la cuffietta azzurra al polso."""
    o = posa.get("dondola") or 0

    def f():
        b = v.xy(g["bacino"] - g["destra"] * 4.6 + np.array([0, 2.4, 0]))
        q = (b[0] + o, b[1] + 4.4)
        L.riga(tela, b, (q[0], q[1] - 2), 0.4, "brown_d", "gancio")
        segmento(tela, (q[0], q[1] - 0.6), (q[0], q[1] + 1), 1.9, 1.9, R["luce"], "lanterna")
        segmento(tela, (q[0] - 1.6, q[1] - 2.4), (q[0] + 1.6, q[1] - 2.4), 0.6, 0.6, R["ottone"], "tappo")
        if v.dir == "down":
            for i in range(3):
                p = v.xy(g["bacino"] + g["su"] * (3 + 3 * i) + np.array([0, 5.0, 0]))
                L.riga(tela, p, p, 0.7, "yellow", "bottoni")
    return (v.prof(g["bacino"]) + 3.2, 1.6, f)


def _cuffia(tela, v, g, posa):
    def f():
        p = v.xy(g["mano_l"] * 0.75 + g["gomito_l"] * 0.25)
        segmento(tela, (p[0] - 0.6, p[1]), (p[0] + 0.6, p[1]), 2.0, 2.0, R["cuffia"], "cuffietta")
    return (v.prof(g["mano_l"]) + 0.9 + (2.6 if v.lato_visibile() == "l" else 0), 2.4, f)


EXTRA = (_scala, _pertica, _cintura, _cuffia)
_B = dict(piega=3, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(6, 14, 14), braccio_r=(26, 14, 60), arma=(60, 0), fiamma=1.0)
ANIM = {
    "idle": _mosse.serie(_B, [dict(palo=(0, 6), fiamma=0.9), dict(palo=(-4, 4), braccio_r=(50, 14, 70), respiro=0.4, fiamma=1.1, dondola=0.4), dict(palo=(-6, 0), braccio_r=(84, 12, 50), respiro=0.5, testa_off=(0, 0, 0.8), piega=-1, fiamma=0.8, dondola=0.6),
        dict(palo=(-6, 0), braccio_r=(82, 12, 52), respiro=0.5, testa_off=(0, 0, 0.8), piega=-1, fiamma=1.1), dict(palo=(-4, 2), braccio_r=(60, 14, 64), respiro=0.4, fiamma=1.1, dondola=-0.5), dict(palo=(0, 6), fiamma=1.0, dondola=-0.3)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.8, 0, 0.7, 4), [dict(piega=5, palo=(-8 + 3 * np.sin(i * np.pi / 4), 5), braccio_r=(30 + 8 * np.sin(i * np.pi / 4), 14, 62), braccio_l=(-22 * np.cos(i * np.pi / 4), 12, 14), dondola=1.4 * np.sin(i * np.pi / 4), fiamma=0.8 + 0.3 * (i % 2)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
