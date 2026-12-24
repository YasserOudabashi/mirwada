"""Lena (personaggio, aspetto bambina), a griglia: dieci anni, una palla e la filastrocca del Re dei Ratti. Piccola, le due codine
rosse coi fiocchi azzurri, le lentiggini, un dente che manca, il vestito giallo con la tasca piena di gessetti e le calze
spaiate. Da ferma fa rimbalzare la palla contando; cammina saltellando, con la palla che le va dietro."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=7.0, busto=7.5, spalle=3.8, fianchi=2.0, braccio=3.8, avambraccio=3.6, coscia=3.4, stinco=3.4, piede=1.8, collo=0.4)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "veste": Rampa("orange_d", "amber", "yellow"), "calza": Rampa("grey_l", "white", "white"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "palla": Rampa("red_d", "red", "pink"), "fiocco": Rampa("blue", "cyan", "white"), "coda": Rampa("rust", "orange", "amber"), "sangue": Rampa("red_d", "red", "red")}
M = {"H": colore("orange"), "h": colore("amber"), "d": colore("rust"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "w": colore("white"), "l": colore("rust"), "m": colore("red_d"), "g": colore("green_m")}
TESTA = {
    "down": ["....HHHHHH....", "...HhHHHHHH...", "..HhHHHHHHHH..", "..HHHHddHHHH..", "..HHSHSSHSHH..", "..HSSSSSSSSH..", "..SwKSSSSKwS..", "..SgKSSSSKgS..", "..SlSlssSlSS..", "...SSSSSSSS...", "...SSwKwSSS...", "....SSSSSS...."],
    "up": ["....HHHHHH....", "...HhHHHHHH...", "..HhHHHddHHH..", "..HHHHHddHHH..", "..HHHHHddHHH..", "..HHHHHddHHH..", "..HHHHHddHHH..", "..dHHHHddHHd..", "...dHHHddHd...", "....ssssss....", "....ssssss....", ".............."],
    "left": ["....HHHHHH....", "...HhHHHHHH...", "..HhHHHHHHHH..", "..HHHHHHHHHH..", "..SHSHHHHHHH..", "..SSSSHHHHHd..", "..wKSSSHHHHd..", "..gKSSSSHHHd..", ".SSlSlSSHHd...", "..SSSSSSdd....", "..KwSSSS......", "...SSSS......."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="pelle", gamba="calza", piede="cuoio", camicia=None, larghezza=(3.6, 3.8), spessore=0.74, testa_su=4.4,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _codine(tela, v, g, posa):
    s = L.lato(v)
    o = posa.get("codine") or 0

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 4.4)
        for e in ((-1, 1) if not s else (-s,)):
            a = (x + e * (6.2 if not s else 4.5), y - 1.5)
            b = (a[0] + e * (3.2 + 0.6 * o), a[1] + 5.5 - 2.6 * o)
            segmento(tela, a, b, 2.2, 1.0, R["coda"], f"codina{e}")
            segmento(tela, (a[0], a[1] - 1), (a[0], a[1] + 1), 1.2, 1.2, R["fiocco"], f"fiocco{e}")
    return (v.prof(g["testa"]) + (1.6 if v.dir == "up" else 0.8), 3.2, f)


def _palla(tela, v, g, posa):
    s = L.lato(v)
    h = posa.get("palla") or 0                         # quanto e' alta da terra
    u = {"left": (-1, 0), "right": (1, 0), "up": (0.5, -1), "down": (-0.5, 1)}[v.dir]

    def f():
        x = v.cx + (u[0] * 12 if s else -9) + (posa.get("scarto") or 0) * (u[0] if s else 1)
        y = v.piedi - 3.6 - h
        L.punto(tela, x, y, 3.8, R["palla"], "palla")
        a = (posa.get("rotola") or 0) * 2 * np.pi
        L.riga(tela, (x - 3 * np.cos(a), y - 3 * np.sin(a)), (x + 3 * np.cos(a), y + 3 * np.sin(a)), 0.7, "cream", "palla")
    return (12 if v.dir != "up" else -8, 2.6, f)


def _tasca(tela, v, g, posa):
    def f():
        if v.dir != "down":
            return
        p = v.xy(g["bacino"] + g["destra"] * 2 - np.array([0, -4.0, 1.0]))
        for i, c in enumerate(("white", "cyan", "pink")):
            L.riga(tela, (p[0] - 1.6 + i * 1.6, p[1] - 1.6), (p[0] - 1.6 + i * 1.6, p[1] - 0.4), 0.5, c, "gessetti")
        L.riga(tela, (p[0] - 2, p[1] + 0.6), (p[0] + 2, p[1] + 0.6), 0.8, "orange_d", "tasca")
    return (A.davanti(v, g) + 1.4, 1.8, f)


EXTRA = (A.gonna(R, "veste", 5.0, 6.0, balza="orange_d"), _tasca, _codine, _palla)
_B = dict(piega=4, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(6, 16, 14), braccio_r=(40, 24, 30), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(palla=10, braccio_r=(66, 24, 20), rotola=0), dict(palla=5, braccio_r=(44, 24, 16), rotola=0.1, codine=0.2), dict(palla=0, braccio_r=(34, 24, 20), rotola=0.2, codine=0.5, testa_off=(0, 0.3, -0.5)), dict(palla=6, braccio_r=(44, 24, 30), rotola=0.3, codine=0.8), dict(palla=11, braccio_r=(66, 24, 34), rotola=0.4, codine=0.3), dict(palla=13, braccio_r=(76, 24, 24), rotola=0.5, testa_off=(0, 0, 0.5))], True),
    # saltella: due colpi per gamba
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(1.0, 0, 1.0, 3), [dict(piega=6, bob=2.6 * abs(np.sin(i * np.pi / 4)), braccio_l=(50 * np.sin(i * np.pi / 4), 20, 20), braccio_r=(-50 * np.sin(i * np.pi / 4), 20, 20), codine=1.4 * abs(np.sin(i * np.pi / 4)), palla=3.5 * abs(np.cos(i * np.pi / 4)), rotola=i / 8, gonna=np.sin(i * np.pi / 4)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
