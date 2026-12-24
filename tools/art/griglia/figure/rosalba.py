"""Rosalba Muschi (personaggio, aspetto erborista), a griglia: e' nata nelle mani di Ilda, e ogni luna le lascia una coperta ai
piedi del bosco. Tonda e robusta, la treccia castana lunga con le foglie infilate, una corona di margherite, il vestito verde
muschio, il grembiule di lino e un cesto dove le piante crescono un po' troppo in fretta. Va scalza. Da ferma accarezza un
germoglio, che si alza verso di lei; cammina dondolando, col cesto al braccio."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=10.5, busto=11.0, spalle=5.6, fianchi=3.0, braccio=5.0, avambraccio=4.8, coscia=5.2, stinco=5.2, piede=2.2, collo=0.7)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "veste": Rampa("teal_d", "green_d", "green_m"), "lino": Rampa("tan", "cream", "white"), "cesto": Rampa("brown_d", "brown", "tan"), "foglia": Rampa("green_d", "green_m", "green"), "capelli": Rampa("brown_dd", "brown_d", "brown"), "coperta": Rampa("red_d", "red", "pink"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "fiore": Rampa("grey_l", "white", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"H": colore("brown_d"), "h": colore("brown"), "d": colore("brown_dd"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "w": colore("white"), "y": colore("yellow"), "g": colore("green_m"), "p": colore("pink"), "m": colore("red_d")}
TESTA = {
    "down": ["....w..w......", "...wywwyw.w...", "..gwHgwHgwyw..", "..HhHHHHHHwg..", ".HhHHHHHHHHHH.", ".HHHSSHSSSHHH.", ".HHSSSSSSSSHH.", ".HSKKSSSSKKSH.", ".HSKSSssSSKSH.", "..SpSSSSSSpS..", "...SSmmmSSS...", "....SSSSSS...."],
    "up": ["....w..w......", "...wywwyw.w...", "..gwHgwHgwyw..", "..HhHHHHHHwg..", ".HhHHHHHHHHHH.", ".HHHHHHHHHHHH.", ".HHHHHHHHHHHH.", ".HHHHddddHHHH.", "..HHHHhHHHHH..", "...HHdhdHHH...", "....sHhHss....", ".....dHd......"],
    "left": ["....w..w......", "...wywwyw.w...", "..gwHgwHgwyw..", "..HHhHHHHHwg..", "..HHHHHHHHHHH.", "..SSSHHHHHHHH.", "..SSSSHHHHHHH.", "..KKSSSHHHHHH.", ".SKSSSSsHHHH..", "..SSSpSsHHH...", "...mSSSSdH....", "....SSSS......"],
}
S = dict(P.S, profilo=0.85, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="pelle", gamba="pelle", piede="pelle", camicia=None, larghezza=(5.6, 5.6), spessore=0.96,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _treccia(tela, v, g, posa):
    s = L.lato(v)
    o = posa.get("gonna") or 0

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 0.5 - np.array([0, 4.0, 0]))
        if v.dir == "down":                            # sulla spalla, davanti
            x, y = v.xy(g["spalle_c"] - g["destra"] * 4.4 + np.array([0, 4.0, 1.0]))
        for i in range(5):
            q = (x + o * i * 0.3 + (0.6 if i % 2 else -0.6), y + i * 3.0)
            L.punto(tela, q[0], q[1], 2.1 - 0.16 * i, R["capelli"], f"treccia{i}")
            if i in (1, 3):
                L.riga(tela, (q[0] + 1.4, q[1]), (q[0] + 2.6, q[1] - 0.8), 0.7, "green", f"fogliolina{i}")
    return (v.prof(g["spalle_c"]) + (4.6 if v.dir != "left" and v.dir != "right" else -2.0), 2.8 if v.dir != "down" else 1.9, f)


def _cesto(tela, v, g, posa):
    """Il cesto col germoglio (`cresce` 0..1) e la coperta ripiegata."""
    c = g["mano_l"] + np.array([0, 1.2, -2.0])
    k = posa.get("cresce") or 0

    def f():
        x, y = v.xy(c)
        x = A.dentro(tela, (x, y), 8)[0]
        h = 7 + 9 * k
        for i, (dx, l) in enumerate(((-3, 0.6), (0.4, 1.0), (3, 0.5))):
            z = (x + dx * 1.4 + 1.6 * k * np.sin(i + 2), y - 1 - h * l)
            segmento(tela, (x + dx, y), z, 0.7, 0.6, R["foglia"], f"gambo{i}")
            for e in (-1, 1):
                segmento(tela, z, (z[0] + e * 2.4, z[1] - 1.2), 1.2, 0.6, R["foglia"], f"gambo{i}", uniti=(f"gambo{i}",))
            if i == 1 and k > 0.6:
                L.punto(tela, z[0], z[1] - 1.6, 1.7, R["fiore"], "margherita")
                L.riga(tela, (z[0], z[1] - 1.6), (z[0], z[1] - 1.6), 0.6, "yellow", "margherita")
        L.pezza(tela, [(x - 6, y - 1), (x + 6, y - 1), (x + 4.8, y + 5), (x - 4.8, y + 5)], R["cesto"], "cesto")
        L.riga(tela, (x - 5, y + 2), (x + 5, y + 2), 0.5, "brown_dd", "cesto")
        segmento(tela, (x - 4.6, y - 1), (x + 0.6, y - 1.4), 1.6, 1.6, R["coperta"], "coperta")
        L.riga(tela, (x - 3, y - 1.2), (x - 3, y - 0.2), 0.5, "cream", "coperta")
        L.punto(tela, *v.xy(g["mano_l"] + np.array([0, 0, 0.4])), 1.7, R["pelle"], "presa")
    return (v.prof(c) + 3.0 + (2.6 if v.lato_visibile() == "l" else 0), 2.5, f)


EXTRA = (A.gonna(R, "veste", 9.5, 8.4, orlo="foglia"), A.grembiule(R, "lino", 7.0, 4.8, 5.0, ((-0.4, 3, "green_m"), (0.5, 5, "brown"))), _treccia, _cesto)
_B = dict(piega=3, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(40, 24, 56), braccio_r=(6, 18, 16), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(cresce=0.1), dict(cresce=0.2, braccio_r=(50, -16, 60), respiro=0.4, testa_off=(-0.6, 0.4, -0.4)), dict(cresce=0.5, braccio_r=(66, -20, 64), respiro=0.7, testa_off=(-0.8, 0.5, -0.6)), dict(cresce=0.9, braccio_r=(72, -20, 60), respiro=0.7, testa_off=(-0.8, 0.5, -0.4)), dict(cresce=1.0, braccio_r=(56, -10, 50), respiro=0.4), dict(cresce=0.5, braccio_r=(24, 10, 24))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 0, 0.5, 4), [dict(piega=5, inclina=3 * np.sin(i * np.pi / 4), braccio_r=(26 * np.cos(i * np.pi / 4), 14, 14), gonna=1.8 * np.sin(i * np.pi / 4), cresce=0.3 + 0.12 * np.sin(i * np.pi / 2)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
