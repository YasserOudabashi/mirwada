"""Chi portava il buio (personaggio, aspetto soglia_03), a griglia: si addormento' per far riposare il mondo, e la sua ombra resto'
sveglia. Una donna alta in camicia da notte blu profondo piena di stelle, i capelli viola lunghissimi che finiscono in fumo, gli
occhi chiusi, un cuscino di piume stretto al petto e una falce di luna come fermaglio. Non tocca terra. Ai suoi piedi l'ombra ha
due occhi aperti e una bocca, e si muove per conto suo. Da ferma respira nel sonno, e l'ombra ti fa cenno di fare piano."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.5, busto=12.0, spalle=4.8, fianchi=2.6, braccio=5.6, avambraccio=5.4, coscia=6.6, stinco=6.6, piede=2.2, collo=1.2)
R = {"pelle": Rampa("purple_d", "grey", "grey_l"), "notte": Rampa("ink", "navy", "blue_d"), "capelli": Rampa("ink", "purple_d", "purple"), "fumo": Rampa("ink", "navy", "purple_d"), "oro": Rampa("orange_d", "amber", "yellow"), "cuscino": Rampa("grey", "grey_l", "white"), "ombra": Rampa("ink", "ink", "navy"), "cuoio": Rampa("ink", "navy", "slate_d"), "sangue": Rampa("ink", "purple_d", "purple")}
M = {"H": colore("purple_d"), "h": colore("purple"), "k": colore("ink"), "S": colore("grey_l"), "s": colore("grey"), "y": colore("yellow"), "Y": colore("amber"), "m": colore("purple_d"), "z": colore("navy")}
TESTA = {
    "down": ["....HHHHHH....", "...HhHHHHHH...", "..HhHHHHHyyH..", ".HHhHHHHYyHHH.", ".HHHHHHHHyyHH.", ".HHSSHSSSSHHH.", ".HSSSSSSSSSHH.", ".HSkkSSSkkSHH.", ".HSSkkSkkSSHH.", ".HHSSSssSSHHH.", ".HHSSSmmSSHHH.", ".HHHSSSSSHHHH.", ".HHH.SSS.HHH.."],
    "up": ["....HHHHHH....", "...HhHHHHHH...", "..HhHHHHHHHH..", ".HHhHHHHHHHHH.", ".HHHHHhHHHHHH.", ".HHHHHhHHHHHH.", ".HHhHHHHHhHHH.", ".HHhHHHHHhHHH.", ".HHHHHhHHHHHH.", ".HHHHHhHHHHHH.", ".HHhHHHHHHHHH.", ".HHHHHHHHHHHH.", ".HHHHHHHHHHH.."],
    "left": ["....HHHHHH....", "...HhHHHHHHH..", "..HhHHyyHHHHH.", "..HhHYyHHHHHH.", "..HHHHyyHHHHH.", "..SSSHHHHHHHH.", "..SSSSHHhHHHH.", ".kkSSSSHhHHHH.", ".SkkSSsHHHHHH.", "SSSSSSsHHHHHH.", "..mSSSHHHhHHH.", "..SSSSHHHhHHH.", "...SS.HHHHHH.."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="notte", braccio="notte", avambraccio="notte", gamba="notte", piede="pelle", camicia=None, larghezza=(4.4, 4.8), spessore=0.9, testa_su=5.0, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _ombra(tela, v, g, posa):
    """L'ombra sveglia a terra: due occhi e una bocca; `cenno` alza un braccio e un dito."""
    k = posa.get("cenno") or 0
    o = posa.get("omb") or 0

    def f():
        x, y = v.cx + 7 + 1.5 * o, v.piedi + 1
        L.pezza(tela, [(x - 14, y), (x - 7, y - 4), (x + 5, y - 4.4), (x + 14, y - 1), (x + 8, y + 3.6), (x - 6, y + 3.6)], R["ombra"], "ombra")
        for e in (-1, 1):                              # gli occhi aperti
            L.riga(tela, (x + 5 + e * 2.6 + o, y - 0.8), (x + 5.6 + e * 2.6 + o, y - 0.8), 0.9, "yellow", "ombra")
        L.riga(tela, (x + 3.6 + o, y + 1.6), (x + 7 + o, y + 1.6), 0.5, "purple", "ombra")
        if k:
            m = (x + 14, y - 3 - 6 * k)
            segmento(tela, (x + 9, y), m, 1.8, 1.4, R["ombra"], "braccio_o", uniti=("ombra",))
            segmento(tela, m, (m[0] - 1.5, m[1] - 5 * k), 0.9, 0.7, R["ombra"], "braccio_o", uniti=("braccio_o",))
    return (-30, -5, f)


def _capelli(tela, v, g, posa):
    o = posa.get("omb") or 0
    s = L.lato(v)

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 1.0 - np.array([0, 3.0, 0]))
        for i in range(5):
            dx = (i - 2) * (3.0 if not s else 1.4) - s * 1
            z = (x + dx * 1.5 + 2.4 * np.sin(i * 1.3 + o * 2) - s * 5, y + 19 + 3 * np.cos(i * 2.1))
            m = ((x + dx + z[0]) / 2 + 1.6 * np.sin(o * 3 + i), (y + z[1]) / 2)
            segmento(tela, (x + dx, y), m, 2.6, 2.2, R["capelli"], "chioma", uniti=("chioma",))
            segmento(tela, m, z, 2.2, 0.8, R["fumo"], "chioma", uniti=("chioma",))
    return (v.prof(g["spalle_c"]) - (3.0 if v.dir != "up" else -4.0), 0.8 if v.dir != "up" else 2.8, f)


def _cuscino(tela, v, g, posa):
    def f():
        if v.dir == "up":
            return
        c = (g["mano_l"] + g["mano_r"]) / 2
        x, y = v.xy(c)
        y += 2
        w = 5.4 if not L.lato(v) else 3.2
        L.pezza(tela, [(x - w - 1.6, y - 4.6), (x, y - 3.4), (x + w + 1.6, y - 4.6), (x + w, y), (x + w + 1.6, y + 4.6), (x, y + 3.6), (x - w - 1.6, y + 4.6), (x - w, y)], R["cuscino"], "cuscino")
        for e in (-1, 1):
            q = (x + e * (w + 0.6) * (1 if not L.lato(v) else 0.4), y + 2.4)      # le dita sugli angoli in basso
            segmento(tela, q, (q[0] - e * 1.6, q[1] - 0.6), 1.2, 1.0, R["pelle"], f"dita{e}")
        L.riga(tela, (x - 1, y - 1), (x + 2, y + 0.6), 0.4, "grey", "cuscino")
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 2.6, 2.5, f)


def _stelle(tela, v, g, posa):
    k = int((posa.get("lucc") or 0) * 6)

    def f():
        a = v.xy(g["bacino"])
        for i, (dx, dy) in enumerate(((-4, 3), (2, 6), (5, 11), (-2, 12), (-5.5, 9), (3, -5), (-3, -7))):
            q = 0.55 if L.lato(v) else 1
            L.riga(tela, (a[0] + dx * q, a[1] + dy), (a[0] + dx * q, a[1] + dy), 0.75 if (i + k) % 3 == 0 else 0.45, "white" if (i + k) % 3 == 0 else "cyan", "stelle")
    return (A.davanti(v, g) + 1.2, 1.5, f)


EXTRA = (_ombra, _capelli, A.gonna(R, "notte", 13.0, 8.2, orlo="oro"), _stelle, _cuscino)
_B = dict(piega=6, bob=3, gamba_l=(-4, 2, 14), gamba_r=(-8, 2, 20), braccio_l=(46, -14, 84), braccio_r=(46, -14, 84), arma=(60, 0), testa_off=(0.6, 0.4, -0.4))
ANIM = {
    "idle": _mosse.serie(_B, [dict(bob=3, omb=0, lucc=0), dict(bob=3.8, omb=0.4, lucc=0.17, respiro=0.5), dict(bob=4.6, omb=0.8, lucc=0.34, cenno=0.6, respiro=1.0), dict(bob=4.8, omb=1.0, lucc=0.5, cenno=1.0, respiro=1.0), dict(bob=4.0, omb=0.4, lucc=0.67, cenno=0.8, respiro=0.5), dict(bob=3.2, omb=-0.4, lucc=0.84)], True),
    # fluttua, addormentata; l'ombra le va avanti
    "walk": _mosse.serie(_B, [dict(bob=4 + 1.2 * np.sin(i * np.pi / 4), piega=14, omb=np.sin(i * np.pi / 4), lucc=i / 8, gonna=1.6 * np.sin(i * np.pi / 4), gamba_l=(-16, 2, 20), gamba_r=(-22, 2, 26)) for i in range(8)], True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
