"""Ottavia Pergami (personaggio, aspetto archivista), a griglia: custode delle carte dell'Ordine Minore. Alta e dritta, il vestito
viola accollato coi bottoni d'oro, lo chignon nero trapassato da una penna, gli occhiali tondi e il registro dei nomi legato
alla vita con una catena, perche' nessuno torni a prenderselo. Da ferma scrive un nome, alza gli occhi sopra le lenti, e lo
rilegge a bassa voce. Cammina col registro stretto al petto."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.0, busto=12.0, spalle=4.8, fianchi=2.4, braccio=5.6, avambraccio=5.4, coscia=6.4, stinco=6.4, piede=2.2, collo=1.5)
R = {"pelle": Rampa("tan", "cream", "white"), "veste": Rampa("navy", "purple_d", "purple"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "pagine": Rampa("tan", "cream", "white"), "penna": Rampa("grey", "grey_l", "white"), "pizzo": Rampa("grey_l", "white", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"H": colore("navy"), "h": colore("slate_d"), "k": colore("ink"), "S": colore("cream"), "s": colore("tan"), "K": colore("ink"), "O": colore("amber"), "o": colore("cyan"), "w": colore("white"), "W": colore("grey_l"), "m": colore("red_d")}
TESTA = {
    "down": ["......HHH..w..", ".....HhHHHwW..", ".....HHHHwH...", "....HHHHHH....", "...HhHHHHHH...", "..HhHHSSHHHH..", "..HHSSSSSSHH..", "..HOOOSSOOOH..", "..SOoOOOOoOS..", "..SOOOSSOOOS..", "...SSSssSSS...", "....SSmmSS....", ".....SSSS....."],
    "up": ["......HHH..w..", ".....HhHHHwW..", ".....HHHHwH...", "....hHHHHh....", "...HhHHHHHH...", "..HhHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "...HHHHHHHH...", "....HHHHHH....", ".....ssss.....", ".....ssss....."],
    "left": [".......HHH.w..", "......HhHHwW..", "......HHHwH...", ".....HHHHHH...", "....HHHHHHHH..", "...SHHHHHHHH..", "...SSSHHHHHH..", "..OOOSSHHHHH..", "..OoOOOOHHH...", ".SOOOSSsHHH...", "..SSSSSsH.....", "...mSSSS......", "....SSS......."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="veste", gamba="cuoio", piede="cuoio", camicia=None, larghezza=(4.4, 5.0), spessore=0.9, testa_su=4.8,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="oro"))


def _registro(tela, v, g, posa):
    """Il registro (`aperto` 0..1), la catena fino alla vita, la penna nella destra mentre scrive."""
    k = posa.get("aperto") or 0
    s = L.lato(v)
    avanti = np.cross(g["su"], g["destra"])
    c = (g["mano_l"] + avanti * 1.0) if k > 0.3 else (g["mano_l"] * 0.7 + (g["spalle_c"] - g["su"] * 5 + avanti * 5) * 0.3)

    def f():
        x, y = v.xy(c)
        b = v.xy(g["bacino"] + g["su"] * 2 - g["destra"] * 3)
        for i in range(5):                             # la catena
            t = i / 4
            q = (b[0] + (x - b[0]) * t, b[1] + (y - b[1]) * t + 3 * np.sin(t * np.pi))
            L.riga(tela, q, q, 0.6, "amber", "catena")
        if v.dir == "up":
            return
        if k > 0.3:
            w = 5.6 if not s else 3.6
            L.pezza(tela, [(x - w, y - 1), (x, y + 1), (x + w, y - 1), (x + w - 0.6, y + 4.6), (x, y + 6), (x - w + 0.6, y + 4.6)], R["cuoio"], "registro")
            L.pezza(tela, [(x - w + 0.8, y - 2), (x, y), (x + w - 0.8, y - 2), (x + w - 1.2, y + 2), (x, y + 3.4), (x - w + 1.2, y + 2)], R["pagine"], "pagine", uniti=("registro",))
            L.riga(tela, (x, y), (x, y + 3), 0.35, "brown", "pagine")
            if posa.get("scrive") is not None:
                m = v.xy(g["mano_r"])
                p = (x + 1.6 + 1.6 * posa["scrive"], y + 0.6)
                segmento(tela, p, (p[0] + 3, p[1] - 7), 0.5, 1.2, R["penna"], "penna")
        else:
            w = 3.6 if not s else 2.0
            L.pezza(tela, [(x - w, y - 5), (x + w, y - 5), (x + w, y + 5), (x - w, y + 5)], R["cuoio"], "registro")
            L.riga(tela, (x + w - 0.8, y - 4), (x + w - 0.8, y + 4), 0.6, "cream", "registro")
            L.punto(tela, x - 0.6, y, 1.2, R["oro"], "borchia", separa=False)
    return (v.prof(c) + 3.0, 2.3, f)


def _colletto(tela, v, g, posa):
    def f():
        a = v.xy(g["collo"] + g["su"] * 0.2)
        segmento(tela, (a[0] - 2.4, a[1]), (a[0] + 2.4, a[1]), 1.4, 1.4, R["pizzo"], "colletto")
        if v.dir == "down":
            for i in range(4):
                q = v.xy(g["collo"] - g["su"] * (3 + 2.6 * i) + np.array([0, 4.0, 0]))
                L.riga(tela, q, q, 0.6, "yellow", "bottoni")
    return (v.prof(g["collo"]) + 0.8, 1.6, f)


EXTRA = (A.gonna(R, "veste", 13.5, 7.6, orlo="oro", balza="navy"), _colletto, _registro)
_B = dict(piega=1, gamba_l=(2, 3, 2), gamba_r=(-2, 3, 2), braccio_l=(44, 8, 76), braccio_r=(50, -4, 74), arma=(60, 0), aperto=1)
ANIM = {
    "idle": _mosse.serie(_B, [dict(scrive=0.0, testa_off=(0, 0.6, -0.8)), dict(scrive=0.6, testa_off=(0, 0.6, -0.8), respiro=0.3), dict(scrive=1.0, testa_off=(0, 0.6, -0.8), respiro=0.6), dict(scrive=1.0, testa_off=(0, 0, 0.6), respiro=0.6, braccio_r=(64, 4, 90)), dict(scrive=0.9, testa_off=(0, 0, 0.6), respiro=0.4, braccio_r=(64, 4, 90)), dict(scrive=0.4, testa_off=(0, 0.4, -0.4))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.55, 0, 0.4, 2), [dict(aperto=0, piega=4, braccio_l=(48, -4, 96), braccio_r=(16 * np.cos(i * np.pi / 4), 8, 10), gonna=1.3 * np.sin(i * np.pi / 4)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
