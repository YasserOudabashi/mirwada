"""Chi lesse tutto (personaggio, aspetto soglia_06), a griglia: lesse fino all'ultima pagina, e l'ultima pagina lesse lui. Un
vecchio con la barba bianca fatta di righe scritte, la veste viola coperta di note, una benda di carta sugli occhi con due
parole al posto delle pupille, e un librone aperto che gli vola davanti: e' il libro che lo guarda, con un occhio grande in
mezzo alla pagina. Da fermo il libro gira pagina e lui muove le labbra; cammina a tentoni dietro al libro."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.0, busto=12.0, spalle=5.0, fianchi=2.6, braccio=5.8, avambraccio=5.6, coscia=6.0, stinco=6.0, piede=2.4, collo=0.6)
R = {"pelle": Rampa("tan", "cream", "white"), "veste": Rampa("navy", "purple_d", "purple"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "carta": Rampa("tan", "cream", "white"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "barba": Rampa("grey", "grey_l", "white"), "iride": Rampa("blue_d", "blue", "cyan"), "sangue": Rampa("ink", "navy", "purple_d")}
M = {"C": colore("purple_d"), "c": colore("purple"), "o": colore("amber"), "S": colore("cream"), "s": colore("tan"), "P": colore("cream"), "p": colore("white"), "k": colore("ink"), "B": colore("grey_l"), "b": colore("grey"), "w": colore("white"), "r": colore("red")}
TESTA = {
    "down": ["......CC......", ".....CcCC.....", "....CcCCCC....", "...CcCCCCCC...", "..oooooooooo..", "..BSSSSSSSSB..", ".PPPPPPPPPPPP.", ".PkPkkPPkPkkP.", ".PPPPPPPPPPPP.", "..BSSSssSSSB..", "..BBBBBBBBBB..", "..BkBkBkBkBB..", "...BBBBBBBB..."],
    "up": ["......CC......", ".....CcCC.....", "....CcCCCC....", "...CcCCCCCC...", "..oooooooooo..", "..BBBBBBBBBB..", ".PPPPPPPPPPPP.", ".PPPPPPPPPPPP.", ".PPPPPPrPPPPP.", "..BBBBBrBBBB..", "..bBBBBBBBBb..", "...bBBBBBBb...", "....ssssss...."],
    "left": [".......CC.....", "......CcCC....", ".....CcCCCC...", "....CcCCCCCC..", "...oooooooooo.", "...SSSSBBBBB..", "..PPPPPPPPPPP.", "..kPkkPPPPPPP.", "..PPPPPPPPPPP.", ".SSSSSsBBBBB..", "..BBBBBBBBb...", ".BkBkBBBB.....", ".BBBBBBB......"],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="veste", gamba="cuoio", piede="cuoio", camicia=None, larghezza=(4.8, 5.2), testa_su=4.8, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _barba(tela, v, g, posa):
    s = L.lato(v)

    def f():
        if v.dir == "up":
            return
        x, y = v.xy(g["testa"] - g["su"] * 1.0 + np.array([0, 4.4, 0]))
        w = 5.0 if not s else 3.2
        L.pezza(tela, [(x - w, y), (x + w, y), (x + w * 0.7, y + 9), (x + 0.6, y + 14), (x - w * 0.7, y + 9)], R["barba"], "barba", uniti=("testa",))
        for i in range(5):                             # le righe scritte nella barba
            l = (w - 0.6 - i * 0.65) * (1 if i % 2 else 0.8)
            L.riga(tela, (x - l, y + 1.5 + i * 2.2), (x + l * (0.7 if i % 3 else 1), y + 1.5 + i * 2.2), 0.35, "slate", "barba")
    return (v.prof(g["testa"]) + 2.0, 2.9, f)


def _libro(tela, v, g, posa):
    """Il libro con l'occhio (`palpebra` 0 aperto .. 1 chiuso, `sfoglia` 0..1)."""
    s = L.lato(v)
    c = np.array([-1.0, 13.0, 19.0 + (posa.get("vola") or 0)])

    def f():
        x, y = v.xy(c)
        if v.dir == "down":
            x, y = v.cx - 12, v.piedi - 17 - (posa.get("vola") or 0)
        x, y = A.dentro(tela, (x, y), 9)
        w = 6.6 if not s else 4.2
        L.pezza(tela, [(x - w - 1, y - 5), (x, y - 3.6), (x + w + 1, y - 5), (x + w + 1, y + 5), (x, y + 6.6), (x - w - 1, y + 5)], R["cuoio"], "libro")
        L.pezza(tela, [(x - w, y - 5.4), (x, y - 4), (x + w, y - 5.4), (x + w, y + 3.6), (x, y + 5), (x - w, y + 3.6)], R["carta"], "pagine", uniti=("libro",))
        L.riga(tela, (x, y - 4), (x, y + 5), 0.4, "brown", "pagine")
        t = posa.get("sfoglia") or 0
        if t:
            a = np.pi * t
            L.pezza(tela, [(x, y - 4), (x + np.cos(a) * w, y - 5 - 5 * np.sin(a)), (x + np.cos(a) * w, y + 4 - 5 * np.sin(a)), (x, y + 5)], R["carta"], "foglio")
        if v.dir != "up":
            p = posa.get("palpebra") or 0
            L.pezza(tela, [(x - 4, y), (x, y - 3 * (1 - p) - 0.6), (x + 4, y), (x, y + 3 * (1 - p) + 0.6)], R["barba"], "occhio")
            if p < 0.7:
                L.punto(tela, x + s * 0.6, y, 1.9, R["iride"], "iride", separa=False)
                L.riga(tela, (x + s * 0.6, y), (x + s * 0.6, y), 0.8, "ink", "iride")
        else:
            for i in range(3):
                L.riga(tela, (x - w + 1, y - 3 + i * 2.4), (x - 1, y - 2.4 + i * 2.4), 0.35, "slate", "pagine")
    return (12 if v.dir != "up" else -12, 3.8, f)


def _note(tela, v, g, posa):
    def f():
        a = v.xy(g["bacino"])
        q = 0.6 if L.lato(v) else 1
        for i, (dx, dy, l) in enumerate(((-5, 3, 3), (1, 5, 4), (-3, 8, 4), (2, 10.5, 3), (-6, 12, 3))):
            L.riga(tela, (a[0] + dx * q, a[1] + dy), (a[0] + (dx + l) * q, a[1] + dy), 0.4, "pink", "gonna")
    return (A.davanti(v, g) + 1.1, 1.5, f)


EXTRA = (A.gonna(R, "veste", 12.0, 7.6, orlo="oro"), _note, _barba, _libro)
_B = dict(piega=7, gamba_l=(3, 4, 4), gamba_r=(-3, 4, 4), braccio_l=(30, 10, 50), braccio_r=(34, 10, 50), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(vola=0), dict(vola=0.8, sfoglia=0.2, respiro=0.4), dict(vola=1.4, sfoglia=0.5, palpebra=0.5, respiro=0.7), dict(vola=1.4, sfoglia=0.8, palpebra=1.0, respiro=0.7), dict(vola=0.8, palpebra=0.3, respiro=0.4, testa_off=(0, 0.5, -0.4)), dict(vola=0.2, testa_off=(0, 0.5, -0.4))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.55, 0, 0.4, 3), [dict(piega=10, vola=1.2 * np.sin(i * np.pi / 4), braccio_l=(70 + 8 * np.sin(i * np.pi / 4), 12, 14), braccio_r=(66 - 8 * np.sin(i * np.pi / 4), 12, 14), gonna=1.2 * np.sin(i * np.pi / 4)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
