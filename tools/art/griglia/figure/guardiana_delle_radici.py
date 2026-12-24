"""La guardiana delle radici (nemico_base, aspetto guardiana_delle_radici), a griglia: una delle ragazze che la levatrice aiuto'
a nascere, tornata ad aiutare lei. Veste lunga verde muschio col grembiule di lino, le trecce di paglia intrecciate di edera,
una maschera di corteccia col sorriso, i piedi scalzi che mettono radici quando sta ferma; tiene un bastone vivo con un
bocciolo in cima. Da ferma annaffia la terra con le dita; per colpire fa sbocciare il fiore e ne soffia fuori le schegge.
Quando cade, le radici la avvolgono e la riportano sotto, come un seme."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=12.5, busto=11.5, spalle=5.0, fianchi=2.8, braccio=5.4, avambraccio=5.2, coscia=6.2, stinco=6.2, piede=2.2, collo=0.9)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "veste": Rampa("teal_d", "green_d", "green_m"), "lino": Rampa("tan", "cream", "white"), "treccia": Rampa("orange_d", "amber", "yellow"),
     "edera": Rampa("green_d", "green_m", "green"), "corteccia": Rampa("brown_d", "brown", "tan"), "legno": Rampa("brown_dd", "brown_d", "brown"), "petalo": Rampa("purple", "pink", "white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("green_d", "green_m", "green"), "luce": Rampa("orange", "yellow", "white")}
M = {"T": colore("amber"), "t": colore("orange_d"), "G": colore("green_m"), "g": colore("green"), "B": colore("brown"), "b": colore("brown_d"), "C": colore("tan"), "E": colore("green"), "K": colore("ink"), "S": colore("skin_l")}
TESTA = {
    "down": ["....gGgg......", "...TTTTTTgG...", "..TTTTTTTTTT..", ".gTTTTTTTTTTG.", ".TTtBBBBBBtTT.", ".TtCCBCCBCCtT.", ".TtCKKCCKKCtT.", ".TtCEKCCKECtT.", ".TtBCCCCCCBtT.", "..tCKCCCCKCt..", "...CCKKKKCC...", "....bBBBBb...."],
    "up": ["....gGgg......", "...TTTTTTgG...", "..TTTTTTTTTT..", ".gTTTTTTTTTTG.", ".TTTTTtTTTTTT.", ".TTTTTtTTTTTT.", ".TTTTtTtTTTTT.", ".TTTTtTtTTTTT.", ".TTTtTTTtTTTT.", "..TTtTTTtTTT..", "..tTTTTTTTTt..", "...tt....tt..."],
    "left": [".....gGgg.....", "....TTTTTTg...", "...TTTTTTTTT..", "..TTTTTTTTTTG.", "..BBBBtTTTTTT.", ".CCCBCtTTTTTT.", ".CKKCCtTTtTTT.", ".CEKCCBTtTTTT.", "CCCCCCBtTTTT..", ".KCCCCBtTTT...", "..KKCCb.tT....", "...bBb..t....."],
}
S = dict(P.S, falde=12.0, sciarpa=False, fiale=False, busto="veste", braccio="lino", avambraccio="pelle", gamba="veste", piede="pelle", camicia="lino", larghezza=(4.0, 5.6),
         arma=dict(presa=8.0, manico=5.0, guardia=0, lama=15.0, spessa=(1.1, 0.9), punta=2.0, rampa="legno", elsa="legno", metallo="legno"))


def _fiore(tela, v, g, posa):
    """Il bocciolo in cima al bastone (`sboccia` 0..1) e le schegge di legno che soffia (`schegge`)."""
    d, k = g["arma_d"], posa.get("sboccia") or 0
    c = g["arma_pomo"] + d * 21

    def f():
        x, y = v.xy(c)
        for i in range(6):
            a = i * np.pi / 3 + 0.3
            segmento(tela, (x, y), (x + np.cos(a) * (2 + 4.6 * k), y + np.sin(a) * (2 + 4.0 * k)), 1.9, 1.3, R["petalo"], f"petalo{i}", uniti=tuple(f"petalo{j}" for j in range(6)) if k < 0.3 else ())
        L.punto(tela, x, y, 1.6 + 0.8 * k, R["luce"], "cuore")
        for s in (-1, 1):
            z = v.xy(c - d * 6)
            segmento(tela, z, (z[0] + s * 5, z[1] - 2), 1.6, 0.5, R["edera"], f"fogliolina{s}")
        t = posa.get("schegge") or 0
        if t:
            u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
            for i in range(5):
                n = (i - 2) * 2.6
                o = (min(max(x + u[0] * (4 + 13 * t) - u[1] * n, 4), tela.w - 5), min(max(y + u[1] * (4 + 13 * t) + u[0] * n, 4), tela.h - 5))
                segmento(tela, o, (o[0] - u[0] * 4, o[1] - u[1] * 4), 0.4, 1.1, R["corteccia"], f"scheggia{i}")
    return (v.prof(c) + 1.0, 2.6, f)


def _piedi(tela, v, g, posa):
    """Le radici che le escono dai piedi (`radici` 0..1); con `avvolta` salgono e la coprono tutta."""
    k, w = posa.get("radici") or 0, posa.get("avvolta") or 0

    def f():
        for i in range(7 if k else 0):
            a = (i - 3) * 0.45
            segmento(tela, (v.cx + np.sin(a) * 4, v.piedi - 1), (v.cx + np.sin(a) * (6 + 11 * k), v.piedi + 1 + (i % 2)), 1.6, 0.5, R["legno"], f"rad{i}")
        if w:
            h = 40 * w
            for i in range(7):
                x = v.cx + (i - 3) * 3.4
                segmento(tela, (x * 1.0, v.piedi), (v.cx + (i - 3) * 2.4 + np.sin(i * 2) * 2, v.piedi - h * (0.8 + 0.2 * np.cos(i))), 2.7, 1.4, R["legno"] if i % 2 else R["corteccia"], f"cop{i}")
            for i in range(4):
                segmento(tela, (v.cx - 8 + i * 5, v.piedi - h * (0.3 + 0.17 * i)), (v.cx - 5 + i * 5, v.piedi - 3 - h * (0.3 + 0.17 * i)), 1.9, 0.6, R["edera"], f"ed{i}")
    return (70 if w else v.prof(g["bacino"]) - 5, 5 if w else 0, f)


def _grembiule(tela, v, g, posa):
    avanti = np.cross(g["su"], g["destra"])

    def f():
        if v.dir != "up":
            a, b = v.xy(g["bacino"] + g["su"] * 2 + avanti * 3.6), v.xy(g["bacino"] - g["su"] * 8 + avanti * 4)
            segmento(tela, a, b, 2.4, 3.2 if not L.lato(v) else 2.0, R["lino"], "grembiule", tappi=False)
        for s in (-1, 1):                              # le trecce lunghe
            q = g["testa"] + g["destra"] * s * 4.6 - avanti * 1.5
            o = posa.get("trecce") or 0
            a, b = v.xy(q), v.xy(q - g["su"] * 11)
            segmento(tela, a, (b[0] + o * 2, b[1]), 1.5, 1.2, R["treccia"], f"treccia{s}")
            L.punto(tela, b[0] + o * 2, b[1] + 1, 1.3, R["edera"], f"treccia{s}f")
    return (v.prof(g["bacino"]) + (2.6 if v.dir != "up" else 3.0), 1.6, f)


EXTRA = (_grembiule, _fiore, _piedi)
_B = dict(piega=2, gamba_l=(3, 4, 3), gamba_r=(-3, 4, 3), braccio_l=(20, 20, 40), braccio_r=(30, 26, 50), arma=(82, 20))
_SOFFIO = dict(piega=16, avanti=0, presa=11.0, braccio_r=(80, 6, 10), braccio_l=(84, -6, 14), arma=(20, 0), gamba_l=(26, 5, 28), gamba_r=(-20, 5, 10))
ANIM = {
    "idle": _mosse.serie(_B, [dict(radici=k, braccio_l=(b, 24, 30), respiro=r, trecce=t, inclina=i) for k, b, r, t, i in ((0.6, 20, 0, 0, 0), (0.8, 46, 0.4, 0.6, 3), (1.0, 66, 0.8, 0.8, 5), (1.0, 60, 0.8, 0.2, 5), (0.8, 40, 0.4, -0.5, 2), (0.6, 24, 0, -0.6, 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 0, 0.6, 3), [dict(piega=5, trecce=np.sin(i * np.pi / 4), arma=(82 + 4 * np.sin(i * np.pi / 4), 14), braccio_l=(20 - 22 * np.sin(i * np.pi / 4), 14, 20)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(sboccia=0.2, radici=0.6, braccio_r=(60, 20, 40), arma=(70, 0), lampo=True), dict(sboccia=0.5, radici=1, piega=-4, presa=11.0, braccio_r=(90, 20, 40), braccio_l=(80, 10, 50), arma=(70, 170), lampo=True), dict(sboccia=0.8, radici=1, piega=-8, presa=12.0, braccio_r=(100, 20, 44), braccio_l=(92, 6, 50), arma=(56, 176), lampo=True, trecce=-1), dict(sboccia=1.0, radici=1, piega=-9, presa=12.0, braccio_r=(104, 20, 44), braccio_l=(96, 6, 50), arma=(54, 176), lampo=True, trecce=-1)], False),
    "attack": _mosse.serie(_B, [dict(_SOFFIO, piega=6, sboccia=1.0, arma=(50, 0), trecce=1), dict(_SOFFIO, sboccia=1.0, schegge=0.3, trecce=1), dict(_SOFFIO, sboccia=0.8, schegge=0.75), dict(_SOFFIO, piega=12, sboccia=0.4, avanti=1), dict(piega=6, sboccia=0.1, arma=(60, 0)), dict(radici=0.3)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, inclina=-8, braccio_l=(60, 40, 20), sangue=0.9, trecce=-1.2), dict(piega=16, avanti=-3, gamba_l=(18, 5, 36), gamba_r=(0, 5, 30), sangue=1.4, braccio_l=(40, 10, 60), arma=(86, 0)), dict(piega=14, avanti=-2.5, gamba_l=(18, 5, 36), gamba_r=(0, 5, 30), arma=(86, 0)), dict(piega=6, avanti=-1)], False),
    "death": _mosse.serie(_B, [dict(piega=-8, sangue=1.2, braccio_l=(60, 40, 20), trecce=-1), dict(piega=14, sangue=1.4, gamba_l=(26, 5, 50), gamba_r=(8, 5, 46)), dict(piega=20, gamba_l=(50, 6, 96), gamba_r=(8, 6, 96), arma=(84, 0), radici=0.5), dict(piega=24, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), arma=(80, 20), radici=1, braccio_l=(60, -10, 70)),
        dict(piega=26, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(60, -10, 80), braccio_r=(56, -6, 80), arma=(60, 60), radici=1, avvolta=0.3), dict(piega=28, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(60, -10, 80), braccio_r=(56, -6, 80), arma=(60, 60), radici=1, avvolta=0.6),
        dict(sotto=0.0), dict(sotto=0.4), dict(sotto=0.8), dict(sotto=1.0)], False),
}
for _i in (6, 7, 8, 9):
    ANIM["death"]["chiavi"][_i][1]["sotto"] = (1.0, 1.35, 1.75, 2.0)[_i - 6]


def disegna(tela, v, g, posa):
    k = (posa.get("sotto") or 0) - 1
    if k >= 0:                                         # le radici chiuse a bozzolo scendono nella terra, resta un germoglio
        h = 27 * (1 - k)
        for i in range(8):
            a = i * 0.785
            segmento(tela, (v.cx + np.cos(a) * 9, v.piedi + np.sin(a) * 3), (v.cx + np.cos(a) * 14, v.piedi + np.sin(a) * 4), 2.4, 1.2, R["legno"], f"zolla{i}")
        for i in range(7 if h > 3 else 0):
            x = v.cx + (i - 3) * 3.2
            segmento(tela, (x, v.piedi), (v.cx + (i - 3) * 1.4, v.piedi - h * (0.86 + 0.14 * np.cos(i))), 2.8, 1.4, R["legno"] if i % 2 else R["corteccia"], f"boz{i}")
        if k > 0.6:
            segmento(tela, (v.cx, v.piedi), (v.cx, v.piedi - 7), 0.9, 0.8, R["edera"], "stelo")
            for s in (-1, 1):
                segmento(tela, (v.cx, v.piedi - 6), (v.cx + s * 5, v.piedi - 9), 1.8, 0.5, R["edera"], f"stelo{s}")
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
