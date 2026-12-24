"""Fenwick Tizzo (personaggio, aspetto fabbro_b), a griglia: il fratello minore di Bram; se n'e' andato dalle mura dopo i colossi e
adesso fa solo falci e zoccoli, dice, e poi ti mostra le spade. Magro e lentigginoso, i capelli rossi dritti come una fiamma,
il grembiule corto, le maniche rimboccate e le mani nere. Da fermo lancia in aria un ferro di cavallo e lo riprende; al terzo
lancio, da dietro la schiena spunta l'elsa di una spada e lui la ricaccia giu'. Cammina svelto con la falce in spalla."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.5, busto=11.5, spalle=5.2, fianchi=2.4, braccio=5.8, avambraccio=5.6, coscia=6.2, stinco=6.2, piede=2.4, collo=1.1)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "camicia": Rampa("grey_l", "cream", "white"), "grembiule": Rampa("brown_d", "brown", "tan"), "braghe": Rampa("blue_d", "slate", "grey"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "legno": Rampa("brown_d", "brown", "tan"), "nero": Rampa("ink", "brown_dd", "brown_d"), "oro": Rampa("orange_d", "amber", "yellow"), "sangue": Rampa("red_d", "red", "red")}
M = {"H": colore("orange"), "h": colore("amber"), "d": colore("rust"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "l": colore("rust"), "w": colore("white"), "n": colore("brown_dd")}
TESTA = {
    "down": ["......h.......", "...H..hH.H....", "..HH.hHH.HH...", "..HHhHHHHHH.H.", "...HhHHHHHHHH.", "..HHHHHHHHHH..", "..HSHSSHSSHH..", "..HSSSSSSSSH..", "..SKSSSSSKSS..", "..SKSlssSKSS..", "...lSSSSSlS...", "...SSwwwSS....", "....SSSSS....."],
    "up": ["......h.......", "...H..hH.H....", "..HH.hHH.HH...", "..HHhHHHHHH.H.", "...HhHHHHHHHH.", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..dHHHHHHHHd..", "...dHHHHHHd...", "....ssssss....", "....ssssss....", ".............."],
    "left": [".......h......", "....H..hH.H...", "...HH.hHH.HH..", "...HHhHHHHHH..", "..HHhHHHHHHHH.", "..HHHHHHHHHH..", "..SSHSHHHHHH..", "..SSSSSHHHHH..", "..KSSSsHHHH...", ".SKSlSsHHH....", "..SSlSSdd.....", "..wwSSS.......", "...SSSS......."],
}
S = dict(P.S, profilo=0.74, falde=0.0, sciarpa=False, fiale=False, busto="camicia", braccio="camicia", avambraccio="pelle", gamba="braghe", piede="cuoio", camicia=None, larghezza=(4.4, 5.0), spessore=0.92,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ferro"))


def _ferro(tela, v, g, posa):
    """Il ferro di cavallo che vola (`lancio` = altezza sulla mano, `gira` del ferro)."""
    k = posa.get("lancio")

    def f():
        if k is None or posa.get("falce"):
            return
        x, y = v.xy(g["mano_r"])
        y -= 3 + k
        a0 = (posa.get("volta") or 0) * 2 * np.pi
        for i in range(7):
            a = a0 + np.radians(-220 + i * 43)
            L.punto(tela, x + np.cos(a) * 3.2, y + np.sin(a) * 3.4, 1.2, R["ferro"], "ferro", uniti=("ferro",))
    return (v.prof(g["mano_r"]) + 3.0 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


def _falce(tela, v, g, posa):
    def f():
        if not posa.get("falce"):
            return
        d = A.verso(-50, -6)
        m = g["mano_r"]
        a, b = v.xy(m - d * 7), A.dentro(tela, v.xy(m + d * 17), 8)
        segmento(tela, a, b, 1.0, 1.0, R["legno"], "asta")
        s = L.lato(v) or -1
        L.pezza(tela, [(b[0], b[1] - 1), (b[0] - s * 5, b[1] + 1), (b[0] - s * 7, b[1] + 6), (b[0] - s * 6.6, b[1] + 12), (b[0] - s * 4.4, b[1] + 7), (b[0] - s * 2, b[1] + 3.6)], R["ferro"], "falce", luce=0.45)
        L.punto(tela, *v.xy(m), 1.8, R["pelle"], "presa")
    dietro = v.dir == "down"
    return (v.prof(g["mano_r"]) + (2.5 if not dietro else -9.0) + (2.6 if v.lato_visibile() == "r" else 0), 2.5, f)


def _spada(tela, v, g, posa):
    """L'elsa della spada nascosta che spunta dalla schiena (`spunta` 0..1)."""
    k = posa.get("spunta") or 0

    def f():
        x, y = v.xy(g["spalle_c"] - np.array([4.0, 3.5, 0]))
        y -= 5 * k - 2
        segmento(tela, (x, y + 9), (x - 2, y - 3), 1.2, 1.0, R["ferro"], "lama")
        segmento(tela, (x - 4.4, y - 2), (x + 0.6, y - 4), 0.9, 0.9, R["oro"], "guardia")
        segmento(tela, (x - 2.2, y - 3.6), (x - 3.4, y - 7.4), 1.0, 1.0, R["cuoio"], "elsa")
        L.punto(tela, x - 3.6, y - 8.2, 1.2, R["oro"], "pomo")
    return (v.prof(g["spalle_c"]) - (4.0 if v.dir != "up" else -4.0), 1.0, f)


def _mani(tela, v, g, posa):
    def f():
        for l in "lr":
            q = v.xy(g[f"mano_{l}"])
            L.punto(tela, q[0], q[1], 1.6, R["nero"], f"nera{l}")
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 0.9, 2.2, f)


EXTRA = (A.grembiule(R, "grembiule", 4.5, 4.2, 6.0, ((-0.4, 1, "ink"), (0.4, 3, "brown_dd"))), _spada, _mani, _falce, _ferro)
_B = dict(piega=3, gamba_l=(4, 4, 4), gamba_r=(-4, 4, 8), braccio_l=(4, 20, 30), braccio_r=(44, 12, 60), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(lancio=0, volta=0), dict(lancio=8, volta=0.3, braccio_r=(60, 12, 60), testa_off=(0, 0, 0.6), respiro=0.4), dict(lancio=14, volta=0.6, braccio_r=(62, 12, 56), testa_off=(0, 0, 0.8), respiro=0.7), dict(lancio=8, volta=0.85, braccio_r=(50, 12, 60), testa_off=(0, 0, 0.5), respiro=0.7), dict(lancio=0, volta=1.0, spunta=1.0, respiro=0.4, braccio_l=(4, 26, 40)), dict(lancio=0, volta=1.0, spunta=0.3, braccio_l=(140, 40, 110), testa_off=(0.8, 0, 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.95, 0, 0.9, 3), [dict(piega=8, falce=1, braccio_r=(60, 8, 112), braccio_l=(-34 * np.cos(i * np.pi / 4), 14, 22), bob=0.8 * abs(np.sin(i * np.pi / 4))) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
