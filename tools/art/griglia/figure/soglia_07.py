"""Chi dava la misura (personaggio, aspetto soglia_07), a griglia: era la statua perfetta su cui tutti prendevano le misure; si trovo'
un difetto e si ruppe in cento pezzi nella piazza. Marmo bianco dai lineamenti perfetti, la toga scolpita, i riccioli e la
corona d'alloro d'oro; le crepe sono saldate con l'oro fuso, il braccio sinistro e' in tre pezzi staccati che lo seguono in
aria, e gli manca mezza guancia. Da fermo i pezzi si allineano, per un attimo e' intero, si guarda la mano, e si rompe di
nuovo. Cammina rigido, coi pezzi che arrivano dopo."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.5, busto=13.0, spalle=6.4, fianchi=2.8, braccio=6.4, avambraccio=6.0, coscia=6.8, stinco=6.6, piede=2.8, collo=1.3)
R = {"pelle": Rampa("grey", "grey_l", "white"), "marmo": Rampa("grey", "grey_l", "white"), "toga": Rampa("grey_l", "white", "white"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "cuoio": Rampa("slate", "grey", "grey_l"), "sangue": Rampa("grey", "grey_l", "white")}
M = {"H": colore("grey_l"), "h": colore("white"), "n": colore("grey"), "S": colore("white"), "s": colore("grey_l"), "d": colore("grey"), "k": colore("slate"), "o": colore("amber"), "y": colore("yellow"), "x": colore("ink"), "b": colore("cyan")}
TESTA = {
    "down": ["....hHhHhH....", "...HhHHhHHh...", "..ohHoHHoHho..", "..yoHyooyHoy..", "..HnSSSSSSnH..", "..nSSSSSSSSn..", "..SddSSSSddS..", "..SkbSSSSbkS..", "..SSSSssSSox..", "..SSSSssSoxx..", "..sSSSSSSSox..", "...sSddddSo...", "....sSSSSs...."],
    "up": ["....hHhHhH....", "...HhHHhHHh...", "..ohHoHHoHho..", "..yoHyooyHoy..", "..HnHhHnHhnH..", "..nHhHnHhHHn..", "..HhHoHhHnHH..", "..HnHhoHHhHH..", "..nHhHoHhHHn..", "...HhHHoHhH...", "....ssssss....", "....ssssss....", ".............."],
    "left": ["....hHhHhHh...", "...HhHHhHHhH..", "..ohHoHHoHhHo.", "..yoHyooyHooy.", "..SSSnHhHnHhH.", "..SSSSnHhHHhH.", "..ddSSShHnHhn.", "..bkSSSSHhHH..", ".SSSSSssHhn...", "..SSSSSoHn....", "..ddSSSoo.....", "..SSSSoo......", "...SSS........"],
}
S = dict(P.S, profilo=0.8, falde=0.0, sciarpa=False, fiale=False, busto="marmo", braccio="marmo", avambraccio="marmo", gamba="marmo", piede="marmo", camicia=None, larghezza=(5.0, 6.4), testa_su=5.0, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _toga(tela, v, g, posa):
    s = L.lato(v)

    def f():
        a, b = v.xy(g["spalle_c"] - g["destra"] * 5.4 + g["su"] * 1), v.xy(g["bacino"] + g["destra"] * 4 - g["su"] * 1)
        segmento(tela, a, b, 2.8, 3.4, R["toga"], "drappo", uniti=("busto",))
        for t in (0.3, 0.6):
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            L.riga(tela, (q[0] - 1.6, q[1] - 1.6), (q[0] + 1.6, q[1] + 1.6), 0.35, "grey", "drappo")
        c = v.xy(g["collo"] - g["su"] * 6 + np.array([0, 5.0, 0]))
        if v.dir != "up":                              # le saldature d'oro
            q = 0.6 if s else 1
            for p1, p2 in (((3, -4), (1, -1)), ((1, -1), (3.4, 2)), ((1, -1), (-2, 3)), ((-2, 3), (-1, 7))):
                L.riga(tela, (c[0] + p1[0] * q, c[1] + p1[1]), (c[0] + p2[0] * q, c[1] + p2[1]), 0.5, "amber", "crepe")
    return (v.prof(g["bacino"]) + 3.2, 1.7, f)


def _braccio(tela, v, g, posa):
    """Il braccio sinistro in tre pezzi che galleggiano (`rotto` 0 intero .. 1 staccati, `ritardo` lo scarto)."""
    k = posa.get("rotto") if posa.get("rotto") is not None else 1.0
    r = posa.get("ritardo") or 0

    def f():
        sp, e, m = (np.array(v.xy(g[f"{n}_l"])) for n in ("spalla", "gomito", "mano"))
        s = L.lato(v) or 1
        giu = np.array([0, 1.0])
        o1, o2, o3 = np.array([2.0 * s * k + r, -1.0 * k]), np.array([3.6 * s * k + 1.6 * r, 1.0 * k]), np.array([5.0 * s * k + 2.2 * r, 3.0 * k])
        for i, (a, b, o, w) in enumerate(((sp, e, o1, 2.3), (e, m, o2, 2.0), (m, m, o3, 2.1))):
            p, q = a + o, b + o
            d = (q - p) * (0.14 * k)
            segmento(tela, tuple(p + d), tuple(q - d), w, w * 0.92, R["marmo"], f"pezzo{i}")
            if i < 2:
                L.riga(tela, tuple(q - d + np.array([-w, 0]) * 0.8), tuple(q - d + np.array([w, 0]) * 0.8), 0.5, "amber" if k < 0.3 else "slate", f"pezzo{i}")
        for i in range(4 if k > 0.4 else 0):           # le schegge
            q = m + o3 + np.array([np.cos(i * 1.9 + r) * 5 * k, -5 - i * 4.5 + np.sin(i + r) * 2])
            L.pezza(tela, [tuple(q + np.array([-1.4, 0.6])), tuple(q + np.array([0.6, -1.6])), tuple(q + np.array([1.5, 0.9]))], R["marmo"], f"scheggia{i}")
    return (v.prof(g["mano_l"]) + 1.4 + (2.6 if v.lato_visibile() == "l" else 0), 2.4, f)


EXTRA = (A.gonna(R, "toga", 9.0, 6.4, balza="grey"), _toga, _braccio)
_B = dict(piega=0, gamba_l=(4, 4, 4), gamba_r=(-4, 4, 8), braccio_l=(6, 14, 14), braccio_r=(6, 14, 24), arma=(60, 0), rotto=1.0)
ANIM = {
    "idle": _mosse.serie(_B, [dict(rotto=1.0), dict(rotto=0.5, ritardo=0.4, braccio_l=(30, 12, 50), respiro=0.2), dict(rotto=0.0, braccio_l=(54, 4, 88), respiro=0.4, testa_off=(-0.4, 0.4, -0.4)), dict(rotto=0.0, braccio_l=(54, 4, 88), respiro=0.4, testa_off=(-0.4, 0.4, -0.4)), dict(rotto=1.5, ritardo=1.4, braccio_l=(40, 14, 60), respiro=0.2, testa_off=(0, 0, 0)), dict(rotto=1.3, ritardo=0.6, braccio_l=(16, 14, 24))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.8, 0, 0.6, 3), [dict(piega=0, rotto=1.0, ritardo=1.6 * np.sin(i * np.pi / 4 - 1), braccio_l=(-26 * np.cos(i * np.pi / 4), 12, 12), braccio_r=(26 * np.cos(i * np.pi / 4), 12, 12)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
