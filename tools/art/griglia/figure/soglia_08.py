"""Chi apriva e chiudeva (personaggio, aspetto soglia_08), a griglia: conosceva ogni porta; una sera disse al cane di aspettarlo sul
molo, che tornava subito. Un portinaio in livrea blu coi bottoni d'argento, il berretto con la visiera, la giacca tutta serrature
e un mazzo di chiavi grande come una ruota; meta' di lui e' gia' dentro lo stipite che lo segue ovunque. In mano ha un
guinzaglio vuoto. Da fermo prova una chiave nell'aria, gira, non apre; poi fischia piano e guarda il guinzaglio."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.5, busto=12.5, spalle=5.6, fianchi=2.8, braccio=5.8, avambraccio=5.6, coscia=6.2, stinco=6.2, piede=2.6, collo=0.9)
R = {"pelle": Rampa("slate", "grey", "grey_l"), "livrea": Rampa("navy", "blue_d", "blue"), "braghe": Rampa("ink", "navy", "slate_d"), "argento": Rampa("slate", "grey_l", "white", riflesso="white"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "legno": Rampa("brown_dd", "brown_d", "brown"), "varco": Rampa("ink", "navy", "blue_d"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "rosso": Rampa("red_d", "red", "pink"), "sangue": Rampa("blue", "cyan", "white")}
M = {"C": colore("blue_d"), "c": colore("blue"), "n": colore("navy"), "g": colore("grey_l"), "S": colore("grey_l"), "s": colore("grey"), "k": colore("ink"), "e": colore("cyan"), "H": colore("slate"), "h": colore("slate_d"), "w": colore("white"), "y": colore("yellow")}
TESTA = {
    "down": ["...CCCCCCCC...", "..CcCCCCCCCC..", "..CCCCyyCCCC..", "..gggggggggg..", "..nnnnnnnnnn..", "..HSSSSSSSSH..", "..HkkSSSSkkH..", "..SSeSSSSeSS..", "..SSSSssSSSS..", "..SHHHssHHHS..", "..SSSkkkkSSS..", "...SSSSSSSS...", "....ssssss...."],
    "up": ["...CCCCCCCC...", "..CcCCCCCCCC..", "..CCCCCCCCCC..", "..gggggggggg..", "..CCCCCCCCCC..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..sHHHHHHHHs..", "...ssssssss...", "....ssssss....", "..............", ".............."],
    "left": ["...CCCCCCCC...", "..CcCCCCCCCC..", "..CyCCCCCCCC..", "..gggggggggg..", ".nnnnCCCCCCC..", "...SSSSHHHHH..", "..kkSSSSHHHH..", "..eSSSSsHHHH..", ".SSSSSSsHHH...", ".HHHSSSsHH....", "..kkSSSSs.....", "..SSSSSs......", "...SSSS......."],
}
S = dict(P.S, profilo=0.86, falde=6.5, sciarpa=False, fiale=False, busto="livrea", braccio="livrea", avambraccio="livrea", gamba="braghe", piede="cuoio", camicia=None, larghezza=(5.0, 5.6), testa_su=4.8, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _stipite(tela, v, g, posa):
    """Lo stipite che lo segue: meta' di lui e' dentro (`largo` = quanto e' aperto)."""
    k = posa.get("largo") or 1.0
    s = L.lato(v)

    def f():
        x = v.cx + (9 if not s else -s * 7)
        y, w, h = v.piedi - 0.5, (7.5 if not s else 4.5) * k, 45
        L.pezza(tela, [(x - w - 2, y), (x - w - 2, y - h - 2), (x + w + 2, y - h - 2), (x + w + 2, y)], R["legno"], "stipite")
        L.pezza(tela, [(x - w, y), (x - w, y - h), (x + w, y - h), (x + w, y)], R["varco"], "varco", uniti=("stipite",))
        for i in range(4):
            r = (i + (posa.get("gira") or 0) * 4) % 4
            L.riga(tela, (x - w * 0.6, y - 6 - r * 10), (x + w * 0.4, y - 10 - r * 10), 0.5, "cyan", "varco")
        L.riga(tela, (x - w - 1, y - h - 1), (x + w + 1, y - h - 1), 0.5, "tan", "stipite")
    return (-20 if v.dir != "up" else 14, -3 if v.dir != "up" else 4, f)


def _serrature(tela, v, g, posa):
    def f():
        if v.dir == "up":
            return
        s = L.lato(v)
        for i in range(3):
            q = v.xy(g["bacino"] + g["su"] * (2 + 3.4 * i) + np.array([0, 5.0, 0]))
            for e in ((-1, 1) if not s else (0,)):
                x = q[0] + e * 2.6
                L.punto(tela, x, q[1], 1.2, R["argento"], f"serr{i}{e}", separa=False)
                L.riga(tela, (x, q[1]), (x, q[1] + 0.6), 0.4, "ink", f"serr{i}{e}")
    return (v.prof(g["bacino"]) + 3.4, 1.7, f)


def _chiavi(tela, v, g, posa):
    """Il mazzo ad anello al fianco e la chiave che prova nell'aria (`prova`, `giro`)."""
    o = posa.get("dondola") or 0

    def f():
        b = v.xy(g["bacino"] + g["destra"] * 5.4 + np.array([0, 2.0, -2.0]))
        for i in range(10):
            a = i * 0.628
            L.punto(tela, b[0] + np.cos(a) * 3.8, b[1] + 1 + np.sin(a) * 3.8, 0.8, R["argento"], "anello", uniti=("anello",))
        for i in range(5):
            a = 0.5 + i * 0.52 + 0.12 * o
            p = (b[0] + np.cos(a) * 3.8, b[1] + 1 + np.sin(a) * 3.8)
            z = (p[0] + o * 0.6, p[1] + 4.6)
            segmento(tela, p, z, 0.8, 0.7, R["ottone"] if i % 2 else R["argento"], f"chiave{i}")
            L.riga(tela, (z[0], z[1]), (z[0] + 1.3, z[1]), 0.5, "amber" if i % 2 else "grey_l", f"chiave{i}")
        if posa.get("prova") and v.dir != "up":
            m = np.array(v.xy(g["mano_r"]))
            s = L.lato(v)
            d = np.array([s, 0.0]) if s else np.array([-0.5, 0.86])
            t = (posa.get("giro") or 0)
            segmento(tela, tuple(m), tuple(m + d * 7), 0.9, 0.9, R["ottone"], "chiavona")
            n = np.array([-d[1], d[0]]) * np.cos(t * np.pi)
            for q in (5, 7):
                L.riga(tela, tuple(m + d * q), tuple(m + d * q + n * 2.4), 0.6, "yellow", "chiavona")
            L.punto(tela, m[0], m[1], 1.9, R["pelle"], "pugno")
    return (v.prof(g["mano_r"]) + 3.0, 2.6, f)


def _guinzaglio(tela, v, g, posa):
    """Il guinzaglio col collare vuoto che striscia a terra."""
    def f():
        m = v.xy(g["mano_l"])
        s = L.lato(v)
        x = m[0] + (6 if not s else s * 7)
        x = min(max(x, 8), tela.w - 9)
        y = v.piedi - 1
        segmento(tela, m, ((m[0] + x) / 2 - 1, (m[1] + y) / 2 + 4), 0.6, 0.6, R["rosso"], "guinzaglio")
        segmento(tela, ((m[0] + x) / 2 - 1, (m[1] + y) / 2 + 4), (x, y - 2), 0.6, 0.6, R["rosso"], "guinzaglio", uniti=("guinzaglio",))
        for i in range(8):
            a = i * 0.785
            L.punto(tela, x + np.cos(a) * 3.4, y - 1 + np.sin(a) * 1.7, 0.8, R["rosso"], "collare", uniti=("collare",))
        L.punto(tela, x + 3, y + 0.8, 0.9, R["ottone"], "medaglietta", separa=False)
    return (v.prof(g["mano_l"]) + 2.4, 2.2, f)


EXTRA = (_stipite, _serrature, _chiavi, _guinzaglio)
_B = dict(piega=3, gamba_l=(3, 4, 4), gamba_r=(-3, 4, 4), braccio_l=(10, 16, 14), braccio_r=(8, 14, 14), arma=(60, 0), largo=1.0)
_PROVA = dict(braccio_r=(80, 6, 20), prova=1)
ANIM = {
    "idle": _mosse.serie(_B, [dict(gira=0), dict(_PROVA, giro=0, gira=0.17, respiro=0.4, dondola=0.5), dict(_PROVA, giro=0.5, gira=0.34, respiro=0.7, largo=0.8), dict(_PROVA, giro=1.0, gira=0.5, respiro=0.7, largo=0.6), dict(gira=0.67, respiro=0.4, testa_off=(0.6, 0.6, -0.9), braccio_l=(30, 14, 30), dondola=-0.6), dict(gira=0.84, testa_off=(0.6, 0.6, -0.9), braccio_l=(24, 14, 24))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.8, 0, 0.6, 3), [dict(piega=5, gira=i / 8, dondola=1.6 * np.sin(i * np.pi / 4), braccio_l=(14, 16, 18), braccio_r=(-22 * np.cos(i * np.pi / 4), 14, 14)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
