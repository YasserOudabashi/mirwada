"""Bram Incudine (personaggio, aspetto fabbro), a griglia: il fabbro di Mirwada; ha saldato il primo colosso e non lo racconta. Un
armadio d'uomo, pelato, la barba nera a due trecce fermate da anelli di ferro, il grembiule di cuoio bruciacchiato, il torso
in canottiera; il braccio sinistro finisce in un guanto di ferro arrugginito, lo stesso ferro del colosso, e non lo toglie
mai. Da fermo si appoggia al martello, chiude e apre il guanto, e lo guarda; cammina pesante col martello in spalla."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=11.0, busto=14.5, spalle=8.8, fianchi=3.8, braccio=6.4, avambraccio=6.0, coscia=5.6, stinco=5.4, piede=3.0, collo=0.2)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "canotta": Rampa("grey", "grey_l", "white"), "grembiule": Rampa("brown_dd", "brown_d", "brown"), "braghe": Rampa("ink", "slate_d", "slate"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "ruggine": Rampa("brown_d", "rust", "orange"), "legno": Rampa("brown_d", "brown", "tan"), "barba": Rampa("ink", "ink", "slate_d"), "brace": Rampa("orange", "yellow", "white"), "sangue": Rampa("red_d", "red", "red")}
M = {"S": colore("skin_m"), "s": colore("brown"), "l": colore("skin_l"), "K": colore("ink"), "B": colore("ink"), "b": colore("slate_d"), "f": colore("grey_l"), "d": colore("brown_d")}
TESTA = {
    "down": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", "..SSSSSSSSSS..", "..SBBBSSBBBS..", ".sSSKSSSSKSSs.", ".sSSSSssSSSSs.", "..SBBBBBBBBS..", "..BBBKKKKBBB..", "...BBBBBBBB...", "...BBBbbBBB...", "...BB.BB.BB..."],
    "up": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", "..SSSSSSSSSS..", "..SSSSSSSSSS..", ".sSSSSSSSSSSs.", ".sSSSssssSSSs.", "..SSSSSSSSSS..", "...sSSSSSSs...", "...ssssssss...", "..............", ".............."],
    "left": ["....SSSSSS....", "...SllSSSSS...", "..SllSSSSSSS..", "..SlSSSSSSSS..", "..SSSSSSSSSS..", "..BBSSSSSSSS..", "..KSSSSsSSSS..", ".SSSSSSssSSS..", "..BBBBSBSSs...", "..KBBBBBSs....", "..BBBBBB......", "...BBbB.......", "...BB........."],
}
S = dict(P.S, profilo=0.62, falde=0.0, sciarpa=False, fiale=False, busto="canotta", braccio="pelle", avambraccio="pelle", gamba="braghe", piede="cuoio", camicia=None, larghezza=(6.8, 9.0), spessore=1.36, testa_su=4.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ferro"))


def _guanto(tela, v, g, posa):
    k = posa.get("pugno") if posa.get("pugno") is not None else 1.0

    def f():
        e, m = np.array(v.xy(g["gomito_l"])), np.array(v.xy(g["mano_l"]))
        d = (m - e) / max(np.linalg.norm(m - e), 1e-6)
        a = e + (m - e) * 0.35
        segmento(tela, tuple(a), tuple(m), 3.2, 3.0, R["ruggine"], "guanto")
        n = np.array([-d[1], d[0]])
        L.riga(tela, tuple(a + n * 2.4), tuple(a - n * 2.4), 0.8, "slate_d", "guanto")
        L.punto(tela, m[0], m[1], 3.2, R["ruggine"], "guanto", uniti=("guanto",))
        for i in range(3):                             # le dita che si aprono
            z = m + d * (2.2 + 3 * (1 - k)) + n * (i - 1) * 2.2
            segmento(tela, tuple(m + n * (i - 1) * 1.8), tuple(z), 1.3, 1.0, R["ruggine"], "guanto", uniti=("guanto",))
        if k < 0.4:
            L.punto(tela, m[0], m[1], 1.2, R["brace"], "brace", separa=False)
    return (v.prof(g["mano_l"]) + 1.2 + (2.8 if v.lato_visibile() == "l" else 0), 2.4, f)


def _martello(tela, v, g, posa):
    """Il martello: poggiato a terra con la testa in giu', o in spalla."""
    s = L.lato(v)

    def f():
        m = g["mano_r"]
        if posa.get("spalla"):
            d = A.verso(-58, -10)
            a, b = v.xy(m - d * 5), A.dentro(tela, v.xy(m + d * 15), 7)
        else:
            x, y = v.xy(m)
            a, b = (x, y - 2), (x + (s or 0.3) * 1.5, v.piedi - 3.2)
        segmento(tela, a, b, 1.2, 1.2, R["legno"], "manico")
        w = 5.0 if not s or posa.get("spalla") else 3.6
        segmento(tela, (b[0] - w, b[1]), (b[0] + w, b[1]), 3.2, 3.2, R["ferro"], "testa_m", tappi=False)
        q = v.xy(m)
        L.punto(tela, q[0], q[1], 2.4, R["pelle"], "presa")
    dietro = posa.get("spalla") and v.dir == "down"
    return (v.prof(g["mano_r"]) + (2.5 if not dietro else -9.0) + (2.8 if v.lato_visibile() == "r" else 0), 2.5, f)


def _trecce(tela, v, g, posa):
    """Le due trecce della barba con gli anelli."""
    s = L.lato(v)

    def f():
        if v.dir == "up":
            return
        x, y = v.xy(g["testa"] + g["su"] * 4.0 + np.array([0, 4.0, 0]))
        for e in ((-1, 1) if not s else (0,)):
            a, b = (x + e * 2.6 + s * 0.5, y + 4.5), (x + e * 2.9 + s * 0.8, y + 9.5)
            segmento(tela, a, b, 1.7, 1.1, R["barba"], f"treccia{e}")
            L.riga(tela, (b[0] - 1, b[1] - 1.6), (b[0] + 1, b[1] - 1.6), 0.6, "grey_l", f"treccia{e}")
    return (v.prof(g["testa"]) + 3.6, 3.4, f)


EXTRA = (A.grembiule(R, "grembiule", 9.0, 6.2, 9.0, ((-0.5, 2, "ink"), (0.4, 5, "ink"), (0.1, -4, "ink"), (-0.2, 7, "rust"))), _guanto, _martello, _trecce)
_B = dict(piega=4, gamba_l=(4, 8, 6), gamba_r=(-4, 8, 6), braccio_l=(10, 20, 24), braccio_r=(16, 16, 14), arma=(60, 0), pugno=1.0)
_GUARDA = dict(braccio_l=(48, 0, 84), testa_off=(-0.4, 0.4, -0.6))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(_GUARDA, braccio_l=(34, 8, 60), pugno=0.8, respiro=0.4), dict(_GUARDA, pugno=0.2, respiro=0.8), dict(_GUARDA, pugno=0.1, respiro=0.8), dict(_GUARDA, pugno=1.0, respiro=0.5), dict(braccio_l=(20, 16, 40), respiro=0.2)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.72, 0, 0.5, 6), [dict(piega=6, spalla=1, inclina=3.5 * np.sin(i * np.pi / 4), braccio_r=(66, 10, 112), braccio_l=(-24 * np.cos(i * np.pi / 4), 18, 22), bob=-0.8 * (i % 4 == 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
