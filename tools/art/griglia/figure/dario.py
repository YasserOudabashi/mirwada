"""Dario Scavi (personaggio, aspetto scavatore), a griglia: vende quello che scava. Una volta ha trovato una porta sotto terra, ha
bussato per scherzo, e qualcuno gli ha risposto; da allora scava altrove. Un uomo asciutto color polvere, il casco di cuoio
con la candela accesa, i baffoni, la camicia a righe, i pantaloni infangati fino al ginocchio, la tracolla piena di cocci e
la pala. Da fermo fa per bussare nell'aria, si ferma con la mano a mezz'aria, ascolta, e si scosta. Cammina con la pala in
spalla e si guarda i piedi."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=11.5, busto=11.0, spalle=5.6, fianchi=2.6, braccio=5.6, avambraccio=5.2, coscia=5.8, stinco=5.8, piede=2.6, collo=0.8)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "camicia": Rampa("tan", "cream", "white"), "braghe": Rampa("brown_d", "brown", "tan"), "fango": Rampa("brown_dd", "brown_d", "brown"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "legno": Rampa("brown_d", "brown", "tan"), "cera": Rampa("tan", "cream", "white"), "luce": Rampa("orange", "yellow", "white"), "coccio": Rampa("rust", "orange", "amber"), "coccio2": Rampa("blue_d", "blue", "cyan"), "sangue": Rampa("red_d", "red", "red")}
M = {"C": colore("slate"), "c": colore("grey_l"), "d": colore("slate_d"), "S": colore("skin_l"), "s": colore("skin_m"), "K": colore("ink"), "B": colore("brown_dd"), "b": colore("brown_d"), "w": colore("white"), "g": colore("grey")}
TESTA = {
    "down": ["....CCCCCC....", "...CcCCCCCC...", "..CcCCCCCCCC..", "..CCCCCCCCCC..", ".dddddddddddd.", "..bSSSSSSSSb..", "..SBBSSSSBBS..", "..SwKSSSSwKS..", "..SSSSssSSSS..", ".BBBBBBBBBBBB.", ".B.SSKKKKSS.B.", "...gSSSSSSg...", "....ggSSgg...."],
    "up": ["....CCCCCC....", "...CcCCCCCC...", "..CcCCCCCCCC..", "..CCCCCCCCCC..", ".dddddddddddd.", "..bbbbbbbbbb..", "..bbbbbbbbbb..", "..sbbbbbbbbs..", "..SSbbbbbbSS..", "...SSSSSSSS...", "....ssssss....", "..............", ".............."],
    "left": ["....CCCCCC....", "...CcCCCCCC...", "..CcCCCCCCCC..", "..CCCCCCCCCC..", ".ddddddddddd..", "...SSSSbbbbb..", "..BBSSSSbbbb..", "..wKSSSsbbbb..", ".SSSSSSssbb...", "BBBBBBSSSb....", "B.KKSSSSg.....", "...gSSSg......", "....ggg......."],
}
S = dict(P.S, profilo=0.7, falde=0.0, sciarpa=False, fiale=False, busto="camicia", braccio="camicia", avambraccio="pelle", gamba="braghe", piede="fango", camicia=None, larghezza=(4.6, 5.4),
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ferro"))


def _candela(tela, v, g, posa):
    k = posa.get("fiamma") or 1.0
    s = L.lato(v)

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 9.5 + np.array([0, 1.5, 0]))
        segmento(tela, (x, y + 1.6), (x, y - 1), 1.3, 1.3, R["cera"], "candela", tappi=False)
        segmento(tela, (x, y - 3), (x + (posa.get("vento_f") or 0) - s * 0.5, y - 4 - 2 * k), 1.4 * k, 0.4, R["luce"], "fiamma")
    return (v.prof(g["testa"]) + 3.0, 3.5, f)


def _vesti(tela, v, g, posa):
    """Le righe della camicia, le bretelle, il fango alle ginocchia, la tracolla coi cocci."""
    s = L.lato(v)
    avanti = np.cross(g["su"], g["destra"])

    def f():
        a, b = v.xy(g["collo"]), v.xy(g["bacino"])
        for i in range(3):
            t = 0.25 + 0.25 * i
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            L.riga(tela, (q[0] - (4 if not s else 2), q[1]), (q[0] + (4 if not s else 2), q[1]), 0.5, "blue", "busto")
        p, q = v.xy(g["spalle_c"] + g["destra"] * 4 + avanti * 2), v.xy(g["bacino"] - g["destra"] * 5 + avanti * 2 - np.array([0, 0, 1.0]))
        segmento(tela, p, q, 0.8, 0.8, R["cuoio"], "tracolla")
        q = (q[0], q[1] + 1.5)
        L.pezza(tela, [(q[0] - 2.6, q[1] - 1), (q[0] - 0.6, q[1] - 5.6), (q[0] + 1.4, q[1] - 1)], R["coccio"], "coccio1")
        L.pezza(tela, [(q[0], q[1] - 1), (q[0] + 3.4, q[1] - 4.4), (q[0] + 3.6, q[1])], R["coccio2"], "coccio2")
        L.pezza(tela, [(q[0] - 4, q[1] - 1.6), (q[0] + 4.4, q[1] - 1.6), (q[0] + 3.8, q[1] + 4.4), (q[0] - 3.4, q[1] + 4.4)], R["cuoio"], "borsa")
    return (v.prof(g["bacino"]) + 3.0, 1.7, f)


def _stivali(tela, v, g, posa):
    def f():
        for l in "lr":
            k, c = np.array(v.xy(g[f"ginocchio_{l}"])), np.array(v.xy(g[f"caviglia_{l}"]))
            segmento(tela, tuple(k * 0.6 + c * 0.4), tuple(c), 2.2, 2.0, R["fango"], f"fango{l}", uniti=(f"gamba_{l}",))
    return (v.prof((g["ginocchio_l"] + g["ginocchio_r"]) / 2) + 0.4, 0.5, f)


def _pala(tela, v, g, posa):
    s = L.lato(v)

    def f():
        m = g["mano_l"]
        if posa.get("spalla"):
            d = A.verso(-52, 8)
            a, b = v.xy(m - d * 6), A.dentro(tela, v.xy(m + d * 16), 7)
        else:                                          # piantata a terra al suo fianco
            x, y = v.xy(m)
            a, b = (x, y - 7), (x + s * 1.5, v.piedi - 5)
        segmento(tela, a, b, 1.0, 1.0, R["legno"], "asta")
        n = np.array(b) - np.array(a)
        n = n / max(np.linalg.norm(n), 1e-6)
        t = np.array([-n[1], n[0]])
        b = np.array(b)
        w = 3.4 if not s or posa.get("spalla") else 2.0
        L.pezza(tela, [tuple(b - t * w - n), tuple(b + t * w - n), tuple(b + t * w * 0.9 + n * 3.4), tuple(b + n * 5.6), tuple(b - t * w * 0.9 + n * 3.4)], R["ferro"], "pala")
        if not posa.get("spalla"):
            segmento(tela, (a[0] - 2, a[1]), (a[0] + 2, a[1]), 0.8, 0.8, R["legno"], "manico")
        L.punto(tela, *v.xy(m), 1.8, R["pelle"], "presa")
    dietro = posa.get("spalla") and v.dir == "down"
    return (v.prof(g["mano_l"]) + (2.5 if not dietro else -9.0) + (2.6 if v.lato_visibile() == "l" else 0), 2.4, f)


def _tocco(tela, v, g, posa):
    k = posa.get("toc") or 0

    def f():
        if not k or v.dir == "up":
            return
        x, y = v.xy(g["mano_r"])
        s = L.lato(v) or -1
        for i in range(2):
            r = 3.4 + 2.4 * i
            for a in (-0.5, 0, 0.5):
                q = (x + s * np.cos(a) * r, y + np.sin(a) * r)
                L.riga(tela, q, q, 0.5, "white", "toc")
    return (v.prof(g["mano_r"]) + 4.0, 3.6, f)


EXTRA = (_stivali, _vesti, _candela, _pala, _tocco)
_B = dict(piega=4, gamba_l=(4, 5, 6), gamba_r=(-4, 5, 6), braccio_l=(24, 18, 40), braccio_r=(8, 16, 14), arma=(60, 0), fiamma=1.0)
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(76, 20, 70), respiro=0.4, fiamma=1.1), dict(braccio_r=(86, 20, 50), toc=1, respiro=0.6, fiamma=0.9, vento_f=0.4), dict(braccio_r=(80, 24, 70), respiro=0.6, testa_off=(-0.8, 0, 0), fiamma=0.6, vento_f=1.4), dict(braccio_r=(84, 30, 96), respiro=0.4, piega=-3, avanti=-0.8, testa_off=(-0.8, 0, 0.3), fiamma=0.5, vento_f=1.8), dict(braccio_r=(30, 20, 40), piega=1, fiamma=0.9, vento_f=0.6)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.85, 0, 0.7, 4), [dict(piega=9, spalla=1, testa_off=(0, 0.5, -0.8), braccio_l=(62, 8, 112), braccio_r=(28 * np.cos(i * np.pi / 4), 14, 18), fiamma=0.9 + 0.2 * (i % 2), vento_f=0.8) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
