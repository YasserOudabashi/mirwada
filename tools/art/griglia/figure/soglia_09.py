"""Chi sbagliava (personaggio, aspetto soglia_09), a griglia: era l'eccezione che teneva insieme la regola; rideva di tutto, l'ultima
barzelletta la lascio' a meta'. Un signore elegante tagliato in due e rimontato male: la meta' destra di lui e' spostata di tre
dita e di un altro colore, un occhio col monocolo e uno a croce, la giacca rosa di qua e azzurra di la', un guanto solo, e una
risata che comincia e non finisce. Da fermo le due meta' slittano, ride, si blocca con la bocca aperta, si aggiusta da solo."""
import types

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, Tela, colore

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.5, busto=12.0, spalle=5.4, fianchi=2.6, braccio=5.8, avambraccio=5.6, coscia=6.4, stinco=6.4, piede=2.6, collo=1.0)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "giacca": Rampa("purple", "pink", "white"), "braghe": Rampa("ink", "slate_d", "slate"), "camicia": Rampa("grey_l", "white", "white"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "sangue": Rampa("purple", "pink", "white")}
M = {"H": colore("purple"), "h": colore("pink"), "S": colore("skin_l"), "s": colore("skin_m"), "k": colore("ink"), "o": colore("amber"), "O": colore("yellow"), "e": colore("cyan"), "r": colore("red"), "w": colore("white"), "n": colore("purple_d")}
_BOCCHE = {0: ("..SkSSSSSSkS..", "...SkkkkkkS..."), 1: ("..SkwwwwwwkS..", "...SkrrrrkS..."), 2: ("..SkkkkkkkkS..", "...SkkrrkkS...")}
_VOLTO = {
    "down": [".....HH..H....", "...HHhHHHHH...", "..HhHHHHHHHH..", ".HHhHHHnHHHHH.", ".HHSSHHHSSSHH.", "..SSSSSSSSSS..", "..SkSkSSoooS..", "..SSkSSoOeOo..", "..SkSkSSoooS..", "..SSSSssSSoS..", None, None, "....SSSSSS...."],
    "up": [".....HH..H....", "...HHhHHHHH...", "..HhHHHHHHHH..", ".HHhHHHnHHHHH.", ".HHHHHHHHHHHH.", "..HHHhHHHHHH..", "..HHHhHHhHHH..", "..HHHHHHhHHH..", "..sHHHHHHHHs..", "...sHHHHHHs...", "....ssssss....", "....ssssss....", ".............."],
    "left": ["......HH..H...", "....HHhHHHHH..", "...HhHHHHHHHH.", "..HHhHHHHHHHH.", "..SSHHHHHHHHH.", "..SSSSHHhHHH..", ".oooSSSHhHHH..", ".OeOSSSHHHH...", "SoooSSsHHH....", ".SSSSSsHH.....", None, None, "...SSSS......."],
}


def _faccia(b):
    a, c = _BOCCHE[b]
    return {"down": [*_VOLTO["down"][:10], a, c, _VOLTO["down"][12]], "up": _VOLTO["up"],
            "left": [*_VOLTO["left"][:10], ".kSSSSSs......" if b == 0 else ".kwwkSSs......", "..kkkSs......." if b == 0 else ".krrkSs.......", _VOLTO["left"][12]]}


TESTA = _faccia(0)
S = dict(P.S, falde=7.5, sciarpa=False, fiale=False, busto="giacca", braccio="giacca", avambraccio="giacca", gamba="braghe", piede="cuoio", camicia="camicia", larghezza=(4.6, 5.4), testa_su=4.8, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _farfallino(tela, v, g, posa):
    def f():
        if v.dir == "up":
            return
        x, y = v.xy(g["collo"] - g["su"] * 0.6 + np.array([0, 4.0, 0]))
        for e in (-1, 1):
            L.pezza(tela, [(x, y), (x + e * 3.6, y - 2.2), (x + e * 3.6, y + 2.2)], R["oro"], f"fiocco{e}")
        L.punto(tela, x, y, 0.9, R["oro"], "nodo")
    return (v.prof(g["collo"]) + 3.0, 2.0, f)


EXTRA = (_farfallino,)
_B = dict(piega=2, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(8, 16, 20), braccio_r=(8, 16, 20), arma=(60, 0), scarto=2.0, bocca=0)
_RIDE = dict(braccio_l=(40, -10, 90), braccio_r=(40, -10, 90), piega=-4, bocca=1, testa_off=(0, -0.4, 0.6))
ANIM = {
    "idle": _mosse.serie(_B, [dict(scarto=2), dict(_RIDE, scarto=3, respiro=0.6), dict(_RIDE, scarto=1, respiro=0.0, bocca=2, piega=-6), dict(_RIDE, scarto=5, respiro=0.6), dict(scarto=5, bocca=2, braccio_l=(70, 30, 30), braccio_r=(30, 30, 60)), dict(scarto=0, bocca=0, braccio_l=(60, -16, 80), respiro=0.2)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.9, 0, 0.8, 4), [dict(piega=6, scarto=2 + 2 * (i % 3 == 0) - 3 * (i == 5), bocca=1 if i in (2, 3) else 0, braccio_l=(-30 * np.cos(i * np.pi / 4), 14, 20), braccio_r=(30 * np.cos(i * np.pi / 4), 14, 20)) for i in range(8)]), True),
}


def _altra():
    """La stessa figura con gli altri colori (l'altra meta')."""
    st = types.SimpleNamespace(CORPO=CORPO, EXTRA=EXTRA, S=S)
    st.R = dict(R, giacca=Rampa("blue_d", "blue", "cyan"), braghe=Rampa("rust", "orange", "amber"), pelle=Rampa("green_d", "green_m", "green"), camicia=Rampa("ink", "navy", "slate_d"))
    st.M = dict(M, H=colore("blue"), h=colore("cyan"), n=colore("navy"), S=colore("green_m"), s=colore("green_d"))
    return st


def disegna(tela, v, g, posa):
    """Due figure con due tavolozze, tagliate a meta' e rimontate con uno scarto (`scarto` pixel in alto)."""
    k = tela.k
    d = int(round((posa.get("scarto") or 0) * k))
    facce = _faccia(int(posa.get("bocca") or 0))
    una, due = Tela(tela.w, tela.h, k), Tela(tela.w, tela.h, k)
    qui = types.SimpleNamespace(CORPO=CORPO, EXTRA=EXTRA, S=S, R=R, M=M, TESTA=facce)
    altra = _altra()
    altra.TESTA = facce
    P.disegna(una, v, {n: np.array(q) for n, q in g.items()}, posa, st=qui)
    P.disegna(due, v, {n: np.array(q) for n, q in g.items()}, posa, st=altra)
    taglio = int(round((v.xy(g["testa"])[0] + 0.5) * k))
    a = una.a.copy()
    a[:, taglio:] = False
    tela.metti(a, una.col, "una")
    b, col = np.zeros_like(due.a), np.zeros_like(due.col)
    h = b.shape[0]
    lato = 2 * k                                       # l'altra meta' slitta in alto e un poco di lato
    if d >= 0:                                         # scarto negativo: per un fotogramma l'altra meta' non c'e'
        b[:h - d, lato:] = due.a[d:, :-lato]
        col[:h - d, lato:] = due.col[d:, :-lato]
    b[:, :taglio + lato // 2] = False
    tela.metti(b, col, "due")
