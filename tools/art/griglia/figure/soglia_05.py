"""Chi faceva crescere (personaggio, aspetto soglia_05), a griglia: pianto' se stesso per sfamare la Valle e non germoglio' mai. Un
giardiniere grande e gentile fatto di terra e corteccia, la pelle verde spento, i capelli di foglie secche, il cappello di
paglia bucato, le radici al posto dei piedi e nel petto aperto un seme che non si schiude; in mano l'annaffiatoio. Da fermo si
annaffia il petto, aspetta, ci guarda dentro: niente. Cammina strappando le radici da terra e ripiantandole."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.0, busto=13.0, spalle=6.8, fianchi=3.2, braccio=6.4, avambraccio=6.2, coscia=6.0, stinco=6.0, piede=2.6, collo=0.4)
R = {"pelle": Rampa("green_d", "green_m", "green"), "corteccia": Rampa("brown_dd", "brown_d", "brown"), "foglie": Rampa("rust", "orange_d", "orange"), "paglia": Rampa("orange_d", "tan", "cream"), "terra": Rampa("ink", "brown_dd", "brown_d"), "seme": Rampa("orange_d", "amber", "yellow"), "latta": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "acqua": Rampa("blue", "cyan", "white"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "muschio": Rampa("teal_d", "green_d", "green_m"), "sangue": Rampa("green_d", "green_m", "green")}
M = {"P": colore("tan"), "p": colore("cream"), "o": colore("orange_d"), "S": colore("green_m"), "s": colore("green_d"), "l": colore("green"), "k": colore("ink"), "y": colore("yellow"), "F": colore("orange"), "f": colore("rust"), "b": colore("brown_d"), "m": colore("brown_dd")}
TESTA = {
    "down": ["....PPPPPP....", "...PpPPPPPP...", "..PpPPoPPPPP..", "..ooooooooooo.", "PPpPPPPPPPPPPP", ".F.PPPPPPPP.F.", "..fSSSSSSSSf..", "..FkkSSSSkkF..", "..fSkySSkySf..", "..SSSSssSSSS..", "..SlSSSSSSlS..", "..bbSmmmmSbb..", "...bbbbbbbb..."],
    "up": ["....PPPPPP....", "...PpPPPPPP...", "..PpPPPPPoPP..", "..ooooooooooo.", "PPpPPPPPPPPPPP", ".F.PPPPPPPP.F.", "..fFfFfFfFFf..", "..FfFfFfFfFF..", "..fFfFfFfFFf..", "..FfFfFfFfFF..", "..SFfFfFfFSS..", "...ssssssss...", ".............."],
    "left": ["....PPPPPP....", "...PpPPPPPP...", "..PpPPPPoPPP..", ".ooooooooooo..", "PPpPPPPPPPPPP.", "...PPPPPPPP.F.", "..SSSSfFfFfF..", "..kkSSSFfFfF..", "..ykSSSfFfF...", ".SSSSSsFfFf...", "..SSlSSsFf....", "..mmSSbb......", "..bbbbbb......"],
}
S = dict(P.S, profilo=0.85, falde=0.0, sciarpa=False, fiale=False, busto="corteccia", braccio="pelle", avambraccio="pelle", gamba="corteccia", piede="terra", camicia=None, larghezza=(6.4, 7.0), spessore=1.12, testa_su=4.6, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _radici(tela, v, g, posa):
    def f():
        for l in "lr":
            c = v.xy(g[f"caviglia_{l}"])
            terra = c[1] > v.piedi - 4
            for i, a in enumerate((-1.0, -0.35, 0.35, 1.0)):
                z = (c[0] + a * (6 if terra else 3), min(c[1] + (2.4 if terra else 6) - abs(a) * (1 if terra else 2.5), v.piedi + 2))
                segmento(tela, (c[0], c[1] - 1), z, 1.6, 0.6, R["corteccia"], f"radice{l}{i}", uniti=(f"gamba_{l}",))
    return (v.prof((g["caviglia_l"] + g["caviglia_r"]) / 2) + 1.2, 0.6, f)


def _petto(tela, v, g, posa):
    """Il petto aperto col seme (`batte`), il muschio sulle spalle."""
    k = posa.get("batte") or 0

    def f():
        for e in (-1, 1):
            q = v.xy(g["spalle_c"] + g["destra"] * e * 6 + g["su"] * 0.5)
            segmento(tela, (q[0] - 1.6, q[1]), (q[0] + 1.6, q[1]), 2.4, 2.0, R["muschio"], f"muschio{e}")
        if v.dir == "up":
            return
        x, y = v.xy(g["collo"] - g["su"] * 6 + np.array([0, 5.0, 0]))
        w = 3.4 if not L.lato(v) else 1.8
        L.pezza(tela, [(x, y - 4.4), (x + w, y - 1), (x + w * 0.7, y + 3.4), (x, y + 4.8), (x - w * 0.7, y + 3.4), (x - w, y - 1)], R["terra"], "cavo")
        segmento(tela, (x, y - 1), (x, y + 1.4), 1.0 + 0.3 * k, 1.5 + 0.4 * k, R["seme"], "seme", separa=False)
        if posa.get("goccia"):
            for i in range(3):
                L.riga(tela, (x - 2 + i * 1.6, y - 6 + i), (x - 2 + i * 1.6, y - 4.6 + i), 0.6, "cyan", "cavo")
    return (v.prof(g["bacino"]) + 4.6, 1.8, f)


def _annaffiatoio(tela, v, g, posa):
    s = L.lato(v) or -1
    k = posa.get("versa") or 0

    def f():
        x, y = v.xy(g["mano_r"])
        d = 1 if (v.dir == "down" or s > 0) else -1     # il becco verso il petto (da davanti), o avanti
        if v.dir in ("left", "right"):
            d = -s if k else s
        y += 3 - 2 * k
        L.pezza(tela, [(x - 3.4, y - 2.6 - 1.4 * k), (x + 3.4, y - 2.6 + 1.4 * k), (x + 3.6, y + 3.6), (x - 3.6, y + 3.6)], R["latta"], "latta")
        segmento(tela, (x + d * 3, y + 2), (x + d * 8, y - 2.6 + 3.4 * k), 1.0, 0.9, R["latta"], "becco")
        segmento(tela, (x + d * 8, y - 3 + 3.4 * k), (x + d * 9, y - 1.6 + 3.4 * k), 1.6, 1.6, R["latta"], "cipolla")
        if k > 0.5:
            for i in range(4):
                z = (x + d * (9.5 + i % 2 * 1.4), y + 2 + i * 1.8)
                L.riga(tela, z, (z[0], z[1] + 0.8), 0.6, "cyan", "getto")
        L.punto(tela, *v.xy(g["mano_r"]), 2.0, R["pelle"], "pugno")
    return (v.prof(g["mano_r"]) + 3.0 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


EXTRA = (_radici, _petto, _annaffiatoio)
_B = dict(piega=6, gamba_l=(4, 8, 4), gamba_r=(-4, 8, 4), braccio_l=(8, 18, 16), braccio_r=(14, 18, 20), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(80, 0, 60), versa=1, goccia=1, batte=0.2, respiro=0.4), dict(braccio_r=(82, 0, 60), versa=1, goccia=1, batte=0.5, respiro=0.7), dict(braccio_r=(30, 16, 40), braccio_l=(52, -10, 96), batte=1.0, testa_off=(0, 0.8, -1.2), piega=10, respiro=0.7), dict(braccio_r=(30, 16, 40), braccio_l=(52, -10, 96), batte=0.6, testa_off=(0, 0.8, -1.2), piega=10, respiro=0.4), dict(testa_off=(0, 0.4, -0.6), piega=9)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 0, 1.0, 7), [dict(piega=10, inclina=4 * np.sin(i * np.pi / 4), braccio_l=(-20 * np.cos(i * np.pi / 4), 18, 18), batte=0.5 * (i % 2), bob=-0.8 * (i % 4 == 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
