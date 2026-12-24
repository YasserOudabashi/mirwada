"""Chi resto' in piedi cent'anni a fare la guardia (personaggio, aspetto soglia_01), a griglia: un cavaliere piu' alto degli
altri, la corazza di ferro spento con le crepe piene di tramonto, l'elmo a corona con la feritoia arancione, il mantello rosso
strappato che non cade mai fermo. Tiene la spada piantata davanti a se' e le due mani sul pomo. Da fermo le ginocchia gli
cedono un poco alla volta, e ogni volta si raddrizza: non deve sedersi. Cammina trascinando la punta della spada."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=14.0, busto=15.0, spalle=7.8, fianchi=3.4, braccio=7.0, avambraccio=6.6, coscia=7.0, stinco=7.0, piede=3.2, collo=0.4)
R = {"pelle": Rampa("slate_d", "slate", "grey"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "maglia": Rampa("ink", "slate_d", "slate"), "mantello": Rampa("brown_dd", "red_d", "red"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "tramonto": Rampa("rust", "orange", "yellow"), "lama": Rampa("slate", "grey_l", "white", riflesso="white"), "oro": Rampa("brown_d", "orange_d", "amber"), "sangue": Rampa("rust", "orange", "yellow")}
M = {"F": colore("slate"), "f": colore("grey_l"), "d": colore("slate_d"), "k": colore("ink"), "o": colore("orange"), "y": colore("yellow"), "r": colore("rust"), "g": colore("amber")}
TESTA = {
    "down": ["..g..gg..g....", "..gg.gg.gg.g..", "..gggggggggg..", ".dffFFFFFFFFd.", ".dfFFFFFFFFFd.", ".dfFFFFrFFFFd.", ".dkkkkkkkkkkd.", ".dkoyokkoyokd.", ".dFkkkkkkkkFd.", ".dfFFkddkFFFd.", "..dFFkddkFFd..", "..dFFFddFFFd..", "...ddddddddd.."],
    "up": ["..g..gg..g....", "..gg.gg.gg.g..", "..gggggggggg..", ".dffFFFFFFFFd.", ".dfFFFFFFFFFd.", ".dFFFFrFFFFFd.", ".dFFFrFFFFFFd.", ".dFFFFrFFFFFd.", ".dFFFFFFFFFFd.", ".dFFFFFFFFFFd.", "..dFFFFFFFFd..", "..dddddddddd..", ".............."],
    "left": ["...g..g..g....", "...gg.gg.gg...", "..gggggggggg..", "..dffFFFFFFFd.", ".dffFFFFFFFFd.", ".dfFFFFFrFFFd.", ".kkkkkkFFFFFd.", ".koyokkFFrFFd.", ".kkkkkFFFFFFd.", "..dkdFFFFFFd..", "..dkdFFFFFd...", "..dFFFFFFd....", "...dddddd....."],
}
S = dict(P.S, profilo=0.8, falde=0.0, sciarpa=False, fiale=False, busto="ferro", braccio="ferro", avambraccio="ferro", gamba="maglia", piede="ferro", camicia=None, larghezza=(5.6, 7.6), spessore=1.3, testa_su=4.8, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _mantello(tela, v, g, posa):
    o = posa.get("vento_m") or 0
    s = L.lato(v)

    def f():
        a, b = v.xy(g["spalle_c"] - np.array([0, 2.5, 0])), v.xy(g["bacino"] - np.array([0, 6.0, 12.0]))
        w0, w1 = (7.6, 10.5) if not s else (3.0, 5.5)
        n = 7
        orlo = [(b[0] + o * 1.5 - s * 3 - w1 + 2 * w1 * i / (n - 1), min(b[1] + (3.5 if i % 2 else -1.5) + (i * 5 % 3), v.piedi)) for i in range(n)]
        L.pezza(tela, [(a[0] + w0, a[1] - 2), (a[0] - w0, a[1] - 2)] + orlo, R["mantello"], "mantello")
        for i in (1, 3, 5):
            L.riga(tela, (a[0] - w0 + 2 * w0 * i / 6, a[1] + 3), orlo[i], 0.4, "brown_dd", "mantello")
    return (v.prof(g["bacino"]) - (3.0 if v.dir != "up" else -4.0), -1, f)


def _crepe(tela, v, g, posa):
    """Le crepe piene di tramonto e gli spallacci."""
    k = posa.get("brace") or 0

    def f():
        for e in (-1, 1):
            p = v.xy(g["spalle_c"] + g["destra"] * e * 7.6 + g["su"] * 0.5)
            segmento(tela, (p[0] - 1, p[1]), (p[0] + 1, p[1] + 1.5), 3.6, 3.2, R["ferro"], f"spallaccio{e}")
        if v.dir == "up":
            return
        c = v.xy(g["collo"] - g["su"] * 4 + np.array([0, 5.0, 0]))
        col = "yellow" if k > 0.6 else "orange"
        q = 1 if not L.lato(v) else 0.5
        for a, b in (((-3, -2), (-0.5, 1)), ((-0.5, 1), (-2.4, 5)), ((-0.5, 1), (3, 2.6)), ((3, 2.6), (2, 7))):
            L.riga(tela, (c[0] + a[0] * q, c[1] + a[1]), (c[0] + b[0] * q, c[1] + b[1]), 0.55 + 0.35 * k, col, "crepe")
    return (v.prof(g["bacino"]) + 5.0, 2.7, f)


def _spada(tela, v, g, posa):
    """Lo spadone piantato davanti (o trascinato, `trascina`)."""
    s = L.lato(v)

    def f():
        m = np.array(v.xy((g["mano_l"] + g["mano_r"]) / 2 if not posa.get("trascina") else g["mano_r"]))
        if posa.get("trascina"):
            fine = (m[0] + (-s * 17 if s else 5), v.piedi - 1.5)
        else:
            fine = (m[0] + s * 1.5, v.piedi + 1)
        d = np.array(fine) - m
        d = d / np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        segmento(tela, tuple(m - d * 4), tuple(m + d * 1.5), 1.1, 1.1, R["cuoio"], "elsa")
        L.punto(tela, *(m - d * 5), 1.7, R["oro"], "pomo")
        segmento(tela, tuple(m + d * 3), fine, 2.0, 1.5, R["lama"], "lama")
        segmento(tela, tuple(m + d * 2.4 - n * 4.6), tuple(m + d * 2.4 + n * 4.6), 1.1, 1.1, R["oro"], "guardia")
        for l in ("lr" if not posa.get("trascina") else "r"):
            L.punto(tela, *v.xy(g[f"mano_{l}"]), 2.2, R["ferro"], f"pugno{l}")
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + (3.4 if v.dir != "up" else -3.0) + (2 if s else 0), 2.8, f)


EXTRA = (_mantello, _crepe, _spada)
_B = dict(piega=2, gamba_l=(3, 7, 4), gamba_r=(-3, 7, 4), braccio_l=(44, -20, 34), braccio_r=(44, -20, 34), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(brace=0.2), dict(gamba_l=(10, 7, 18), gamba_r=(4, 7, 18), piega=6, brace=0.4, vento_m=0.4), dict(gamba_l=(16, 7, 32), gamba_r=(10, 7, 32), piega=10, brace=0.7, vento_m=0.8), dict(gamba_l=(18, 7, 36), gamba_r=(12, 7, 36), piega=11, brace=1.0, vento_m=0.8), dict(gamba_l=(6, 7, 10), gamba_r=(0, 7, 10), piega=0, brace=0.8, vento_m=0.2), dict(piega=0, brace=0.4, vento_m=-0.3)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 2, 0.5, 6), [dict(piega=7, trascina=1, braccio_l=(-20 * np.cos(i * np.pi / 4), 16, 14), braccio_r=(-16, 14, 6), brace=0.4, vento_m=1.0 + 0.8 * np.sin(i * np.pi / 4), bob=-0.8 * (i % 4 == 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
