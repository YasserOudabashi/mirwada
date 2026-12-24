"""Greta Soma (personaggio, aspetto mercante_b), a griglia: compra quello che i soldati caduti perdono, e una volta al mese lo
riporta dove l'ha trovato. Minuta sotto uno zaino piu' alto di lei: elmi impilati, spade legate a fascio, una padella, una
bandiera piegata e una lanterna; la treccia bionda, il fazzoletto arancione in testa, gli scarponi troppo grandi. Da ferma tira
fuori una piastrina, la strofina, legge il nome e la bacia; cammina piegata in avanti, e tutto lo zaino suona."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=10.0, busto=10.0, spalle=4.8, fianchi=2.6, braccio=4.8, avambraccio=4.6, coscia=5.0, stinco=5.0, piede=3.0, collo=0.8)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "tunica": Rampa("orange_d", "amber", "yellow"), "braghe": Rampa("slate_d", "slate", "grey"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "zaino": Rampa("brown_d", "brown", "tan"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "ferro2": Rampa("slate", "grey", "white"), "bandiera": Rampa("red_d", "red", "pink"), "capelli": Rampa("orange_d", "amber", "yellow"), "luce": Rampa("orange", "yellow", "white"), "rame": Rampa("brown_d", "orange_d", "orange"), "sangue": Rampa("red_d", "red", "red")}
M = {"F": colore("orange"), "f": colore("amber"), "r": colore("rust"), "H": colore("amber"), "h": colore("yellow"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "p": colore("pink"), "m": colore("red_d"), "w": colore("white")}
TESTA = {
    "down": ["....FFFFFF....", "...FfFFFFFF...", "..FfFFwFFwFF..", "..FFwFFFFFFF..", "..rrrrrrrrrr..", "..HhSSSSSSHH..", "..HSSSSSSSSH..", "..SKKSSSSKKS..", "..SSKSssSKSS..", "..SpSSSSSSpS..", "...SSSmmSSS...", "....SSSSSS...."],
    "up": ["....FFFFFF....", "...FfFFFFFF...", "..FfFFwFFwFF..", "..FFwFFFFFFF..", "..rrrrrrrrrr..", "..HFFFFFFFFH..", "..HHFFFFFFHH..", "...HHFrrFHH...", "...sHHrrHHs...", "....sHHHHs....", "....ssssss....", ".............."],
    "left": ["....FFFFFF....", "...FfFFFFFF...", "..FfFFwFFwFF..", "..FFwFFFFFFFF.", "..rrrrrrrrrrr.", "..SSSHHFFFFrr.", "..SSSSHHFFF.r.", "..KKSSSHHH....", ".SSKSSSsHH....", "..SSpSSsH.....", "...mSSSS......", "....SSSS......"],
}
S = dict(P.S, profilo=0.8, testa_su=5.4, falde=4.0, sciarpa=False, fiale=False, busto="tunica", braccio="tunica", avambraccio="pelle", gamba="braghe", piede="cuoio", camicia=None, larghezza=(4.6, 4.8), spessore=0.92,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ferro"))


def _zaino(tela, v, g, posa):
    s = L.lato(v)
    o = posa.get("suona") or 0
    c = g["spalle_c"] - np.array([0, 5.5, 0]) - g["su"] * 2

    def f():
        x, y = v.xy(c)
        k = 0.72 if s else 1.0
        for i, dx in enumerate((-7, -5, 7)):           # le spade a fascio
            segmento(tela, (x + dx * k, y + 5), (x + dx * k * 1.15 + o * 0.5, y - 19 + i), 1.0, 0.8, R["ferro2"], f"spada{i}")
            segmento(tela, (x + dx * k * 1.13 - 1.6 + o * 0.5, y - 14 + i), (x + dx * k * 1.13 + 1.6 + o * 0.5, y - 14 + i), 0.7, 0.7, R["rame"], f"else{i}")
        L.pezza(tela, [(x - 7.5 * k, y - 5), (x + 7.5 * k, y - 5), (x + 8.5 * k, y + 8), (x - 8.5 * k, y + 8)], R["zaino"], "zaino")
        segmento(tela, (x - 7 * k, y - 6), (x + 7 * k, y - 6), 2.0, 2.0, R["bandiera"], "bandiera")
        L.riga(tela, (x - 3 * k, y - 7), (x - 3 * k, y - 5), 0.6, "cream", "bandiera")
        for i in range(3):                             # gli elmi impilati
            e = (x + o * (0.3 + 0.3 * i), y - 10 - i * 4.2)
            segmento(tela, (e[0] - 1.6 * k, e[1]), (e[0] + 1.6 * k, e[1]), 4.0 - 0.3 * i, 4.0 - 0.3 * i, R["ferro"] if i != 1 else R["rame"], f"elmo{i}")
            segmento(tela, (e[0] - (5.4 - 0.4 * i) * k, e[1] + 2), (e[0] + (5.4 - 0.4 * i) * k, e[1] + 2), 0.8, 0.8, R["ferro"] if i != 1 else R["rame"], f"elmo{i}", uniti=(f"elmo{i}",))
        q = (x + (8 if not s else -s * 6.5) + o, y + 3)
        L.punto(tela, q[0], q[1] + 2, 3.0, R["rame"], "padella")      # la padella
        L.riga(tela, (q[0], q[1] - 3), (q[0], q[1]), 0.8, "ink", "padella")
        q = (x - (8 if not s else -s * 4) - o, y + 5)
        L.punto(tela, q[0], q[1], 1.9, R["luce"], "lanterna")
    return (v.prof(c) - (2.0 if v.dir != "up" else -3.0), 0.6, f)


def _cinghie(tela, v, g, posa):
    def f():
        if v.dir == "down":
            for e in (-1, 1):
                a, b = v.xy(g["spalle_c"] + g["destra"] * e * 3.4 + np.array([0, 3.0, 0])), v.xy(g["bacino"] + g["destra"] * e * 3.6 + g["su"] * 3 + np.array([0, 3.0, 0]))
                segmento(tela, a, b, 0.9, 0.9, R["cuoio"], f"cinghia{e}")
        t = v.xy(g["spalle_c"] - g["destra"] * 3.6 + np.array([0, 4.0, 0]))
        if v.dir != "up":
            for i in range(3):
                L.punto(tela, t[0] - (0.4 if i % 2 else 0), t[1] + 2.4 * i, 1.4 - 0.2 * i, R["capelli"], f"treccia{i}")
    return (v.prof(g["bacino"]) + 3.4, 1.7, f)


def _piastrina(tela, v, g, posa):
    k = posa.get("piastrina") or 0

    def f():
        if not k or v.dir == "up":
            return
        x, y = v.xy(g["mano_r"])
        L.riga(tela, (x, y), (x, y + 3), 0.4, "grey_l", "catenina")
        segmento(tela, (x, y + 3.4), (x, y + 4.6), 1.5, 1.5, R["ferro2"], "piastrina")
        if k > 1:
            for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
                L.riga(tela, (x, y + 4), (x + dx, y + 4 + dy), 0.4, "white", "brillio")
    return (v.prof(g["mano_r"]) + 3.0 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


EXTRA = (_zaino, _cinghie, _piastrina)
_B = dict(piega=10, gamba_l=(5, 5, 8), gamba_r=(-4, 5, 8), braccio_l=(30, 6, 76), braccio_r=(10, 14, 16), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(44, 2, 70), piastrina=1, suona=0.4, respiro=0.4, testa_off=(0, 0.4, -0.5)), dict(braccio_r=(52, 0, 74), piastrina=2, respiro=0.7, testa_off=(0, 0.5, -0.7)), dict(braccio_r=(52, 0, 74), piastrina=1, respiro=0.7, testa_off=(0, 0.5, -0.7)), dict(braccio_r=(72, -2, 98), piastrina=1, respiro=0.4, testa_off=(0, 0.7, -0.9), suona=-0.4), dict(braccio_r=(30, 8, 40))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 6, 0.6, 4), [dict(piega=20, braccio_l=(40, 0, 86), braccio_r=(40, 0, 86), suona=1.5 * np.sin(i * np.pi / 2), bob=-0.8 * (i % 4 == 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
