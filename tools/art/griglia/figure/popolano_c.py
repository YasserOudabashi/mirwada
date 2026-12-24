"""Un vecchio marinaio in pensione (personaggio, aspetto popolano_c), a griglia: pelato coi ciuffi bianchi sulle orecchie, la
barba corta, la maglia blu, una gamba di legno, il bastone e la pipa. Da fermo tira dalla pipa e soffia un anello di fumo a
forma di barca; cammina zoppicando, il bastone prima del legno."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=10.5, busto=11.5, spalle=5.8, fianchi=3.0, braccio=5.4, avambraccio=5.0, coscia=5.4, stinco=5.2, piede=2.6, collo=0.3)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "maglia": Rampa("navy", "blue_d", "blue"), "braghe": Rampa("brown", "tan", "cream"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "legno": Rampa("brown_d", "brown", "tan"), "fumo": Rampa("grey", "grey_l", "white"), "brace": Rampa("orange", "yellow", "white"), "bianco": Rampa("grey_l", "white", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"S": colore("skin_l"), "l": colore("cream"), "s": colore("skin_m"), "K": colore("ink"), "B": colore("white"), "b": colore("grey_l"), "r": colore("rust")}
TESTA = {
    "down": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", ".BSSSSSSSSSSB.", ".BBSSSSSSSSBB.", ".BSBBSSSSBBSB.", "..SSKSSSSKSS..", "..SsSrrrrSsS..", "..BBBBBBBBBB..", "..BBBKKKBBBB..", "...BBBBBBBB...", "....bBBBBb...."],
    "up": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", ".BSSSSSSSSSSB.", ".BBSSSSSSSSBB.", ".BBBBBBBBBBBB.", "..BBBBBBBBBB..", "..bBBBBBBBBb..", "...ssssssss...", "....ssssss....", "..............", ".............."],
    "left": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", "..SSSSSSBSSS..", "..SSSSSBBBBS..", "..BBSSSBBBBB..", "..SKSSSsBBBB..", ".rrSSSSsBBB...", "..BBBBBBBBb...", "..KKBBBBB.....", "..BBBBBB......", "...bBBb......."],
}
S = dict(P.S, profilo=0.84, falde=0.0, sciarpa=False, fiale=False, busto="maglia", braccio="maglia", avambraccio="maglia", gamba="braghe", piede="cuoio", camicia=None, larghezza=(5.8, 5.8), testa_su=4.2, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _legno(tela, v, g, posa):
    def f():
        k, c = v.xy(g["ginocchio_l"]), v.xy(g["caviglia_l"])
        t = v.xy(g["punta_l"])
        tela_giu = min(c[1] + 1.6, v.piedi)
        segmento(tela, k, (k[0] * 0.6 + c[0] * 0.4, k[1] * 0.6 + c[1] * 0.4), 2.3, 2.2, R["braghe"], "gamba_l", uniti=("gamba_l",))
        segmento(tela, (k[0] * 0.55 + c[0] * 0.45, k[1] * 0.55 + c[1] * 0.45), (c[0], tela_giu), 1.8, 1.3, R["legno"], "gambalegno", uniti=())
    return (v.prof(g["ginocchio_l"]) + 1.0, 0.4, f)


def _bastone(tela, v, g, posa):
    s = L.lato(v)

    def f():
        x, y = v.xy(g["mano_r"])
        segmento(tela, (x, y), (x + s * 2 + (posa.get("bast") or 0) * s, v.piedi), 0.9, 0.8, R["legno"], "bastone")
        segmento(tela, (x - 1.4, y - 1), (x + 1.8, y - 1), 1.0, 1.0, R["legno"], "bastone", uniti=("bastone",))
        L.punto(tela, x, y, 1.6, R["pelle"], "pugno")
    return (v.prof(g["mano_r"]) + 2.4 + (2.6 if v.lato_visibile() == "r" else 0), 2.5, f)


def _pipa(tela, v, g, posa):
    k = posa.get("fumo") or 0

    def f():
        if v.dir == "up":
            return
        s = L.lato(v) or 1
        x, y = v.xy(g["testa"] + g["su"] * 1.6 + np.array([0, 4.6, 0]))
        x += s * (2.6 if v.dir == "down" else 1)
        a, b = (x, y), (x + s * 4, y + 1.6)
        segmento(tela, a, b, 0.7, 0.7, R["cuoio"], "cannello")
        segmento(tela, b, (b[0] + s * 0.4, b[1] - 2), 1.4, 1.5, R["cuoio"], "fornello")
        if posa.get("tira"):
            L.punto(tela, b[0] + s * 0.4, b[1] - 2.4, 0.9, R["brace"], "fornello", separa=False)
        if k:                                          # il fumo a forma di barca
            q = A.dentro(tela, (b[0] + s * (2 + 4 * k), b[1] - 6 - 7 * k), 8)
            L.pezza(tela, [(q[0] - 5, q[1]), (q[0] + 5, q[1]), (q[0] + 3, q[1] + 3), (q[0] - 3, q[1] + 3)], R["fumo"], "fumo")
            if k > 0.5:
                L.pezza(tela, [(q[0], q[1] - 6), (q[0] + 3.6, q[1] - 1), (q[0], q[1] - 1)], R["fumo"], "vela")
    return (v.prof(g["testa"]) + 3.4, 3.6, f)


def _bottoni(tela, v, g, posa):
    def f():
        if v.dir != "down":
            return
        for i in range(3):
            for e in (-1, 1):
                q = v.xy(g["collo"] - g["su"] * (3 + 3 * i) + g["destra"] * e * 2 + np.array([0, 5.0, 0]))
                L.riga(tela, q, q, 0.6, "yellow", "bottoni")
    return (v.prof(g["bacino"]) + 3.2, 1.6, f)


EXTRA = (_legno, _bottoni, _bastone, _pipa)
_B = dict(piega=6, gamba_l=(3, 6, 2), gamba_r=(-3, 6, 4), braccio_l=(8, 16, 20), braccio_r=(26, 12, 26), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_l=(62, -6, 98), tira=1, respiro=0.5), dict(braccio_l=(62, -6, 98), tira=1, respiro=0.9), dict(braccio_l=(40, 6, 60), fumo=0.35, respiro=0.5), dict(fumo=0.7, testa_off=(0, 0, 0.5), respiro=0.2), dict(fumo=1.0, testa_off=(0, 0, 0.7))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.65, 0, 0.5, 5), [dict(piega=11, inclina=5 * np.sin(i * np.pi / 4), bob=-1.2 * (i in (4, 5)), braccio_r=(26 + 22 * np.sin(i * np.pi / 4), 12, 22), bast=3 * np.sin(i * np.pi / 4), braccio_l=(-14 * np.cos(i * np.pi / 4), 16, 24)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
