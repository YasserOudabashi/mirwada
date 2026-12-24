"""Orsolya Vitriol (personaggio, aspetto alchimista), a griglia: ha imparato da una pagina strappata dell'Archivio; la pagina ogni
tanto la corregge. Alta, la pelle scura, i capelli bianchi sparati all'indietro e bruciacchiati in punta, gli occhialoni di
ottone sulla fronte, la tunica turchese coi buchi d'acido, i guanti lunghi e la cintura di provette; la pagina le svolazza
accanto. Da ferma agita la beuta: il liquido cambia colore e fa puf, e la pagina scuote il capo. Cammina tenendo la beuta
lontana dal naso."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=12.5, busto=11.5, spalle=5.0, fianchi=2.6, braccio=5.6, avambraccio=5.4, coscia=6.2, stinco=6.2, piede=2.4, collo=1.2)
R = {"pelle": Rampa("brown_d", "brown", "tan"), "veste": Rampa("blue_d", "blue", "cyan"), "guanti": Rampa("brown_dd", "brown_d", "brown"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "vetro": Rampa("grey", "grey_l", "white"), "carta": Rampa("tan", "cream", "white"), "fumo": Rampa("purple_d", "purple", "pink"), "sangue": Rampa("red_d", "red", "red"),
     "liq0": Rampa("green_d", "green_m", "green"), "liq1": Rampa("orange_d", "amber", "yellow"), "liq2": Rampa("red_d", "red", "pink"), "liq3": Rampa("purple_d", "purple", "pink")}
M = {"H": colore("grey_l"), "h": colore("white"), "n": colore("slate_d"), "S": colore("brown"), "s": colore("brown_d"), "l": colore("tan"), "K": colore("ink"), "w": colore("white"), "O": colore("amber"), "o": colore("cyan"), "c": colore("brown_dd"), "m": colore("red_d")}
TESTA = {
    "down": ["...n..H.nH.n..", ".n.HH.HH.HHH.n", ".HHHhHHHHhHHH.", "HHhHHHHHhHHHHH", "HHHHHHHHHHHHHH", "HHSSSSHHSSSSHH", "nOOOOSSSSOOOOn", ".OoOccccccOoO.", ".OOOSSSSSSOOO.", ".HSwKSSSSwKSH.", "..SSSSssSSSS..", "..lSSSSSSSSl..", "...SSSmmSSS...", "....SSSSSS...."],
    "up": ["...n..H.nH.n..", ".n.HH.HH.HHH.n", ".HHHhHHHHhHHH.", "HHhHHHHHhHHHHH", "HHHHHHHHHHHHHH", "HHHHhHHHHHHHHH", "nHHHHHHHHhHHHn", ".cccccccccccc.", ".HHHHHHHHHHHH.", ".HHHHhHHHHHHH.", "..HHHHHHHHHH..", "...HHHHHHHH...", "....ssssss....", ".............."],
    "left": ["......H..n.H.n", "....HHHH.HH.HH", "...HHhHHHHHHH.", "..HhHHHHHhHHHH", "..HHHHHHHHHHHn", "..SSSHHHHHHHHH", ".OOOSSHHHhHHH.", ".OoOccccccccc.", ".OOOSSHHHHHHHn", "..wKSSSsHHHH..", ".SSSSSSsHHH...", "..SSlSSsHH....", "..mmSSS.......", "...SSSS......."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="guanti", gamba="cuoio", piede="cuoio", camicia=None, larghezza=(4.6, 5.2), spessore=0.96, testa_su=4.8,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ottone"))


def _beuta(tela, v, g, posa):
    k = int(posa.get("liquido") or 0) % 4
    o = posa.get("scuote") or 0
    puf = posa.get("puf") or 0

    def f():
        x, y = v.xy(g["mano_r"] + np.array([0, 1.0, 1.0]))
        x, y = A.dentro(tela, (x + o, y), 7)
        L.pezza(tela, [(x - 1.2, y - 4), (x + 1.2, y - 4), (x + 4.6, y + 3.6), (x - 4.6, y + 3.6)], R["vetro"], "beuta")
        L.pezza(tela, [(x - 2.6 + o, y), (x + 2.6 + o, y - 0.6 * o), (x + 3.8, y + 2.8), (x - 3.8, y + 2.8)], R[f"liq{k}"], "liquido", uniti=("beuta",), separa=False)
        segmento(tela, (x - 1.6, y - 5), (x + 1.6, y - 5), 0.7, 0.7, R["vetro"], "collo")
        if puf:
            for i in range(3):
                q = (x + (i - 1) * 2.6 * puf, y - 7 - 5 * puf - (i % 2) * 2.4)
                L.punto(tela, q[0], max(q[1], 5), 1.4 + 1.6 * puf, R["fumo"], "puf", uniti=("puf",))
        L.punto(tela, *v.xy(g["mano_r"]), 1.8, R["guanti"], "presa")
    return (v.prof(g["mano_r"]) + 2.6 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


def _pagina(tela, v, g, posa):
    """La pagina strappata che le svolazza accanto (`pag` = (di lato, in alto), `scuoti` la inclina)."""
    s = L.lato(v)
    dx, h = posa.get("pag") or (12, 30)

    def f():
        x = v.cx + (dx if not s else -s * 12) + (0 if not s else (dx - 12) * 0.6)
        y = v.piedi - h
        a = np.radians((posa.get("scuoti") or 0) * 24 + 8)
        Q = lambda p, q: (x + p * np.cos(a) - q * np.sin(a), y + p * np.sin(a) + q * np.cos(a))
        L.pezza(tela, [Q(-3.6, -5), Q(3.4, -5), Q(3.6, 3), Q(1.6, 5), Q(0.4, 3.6), Q(-1.4, 5.4), Q(-3.6, 4)], R["carta"], "pagina")
        for i in range(3):
            L.riga(tela, Q(-2.2, -3 + i * 2), Q(2.0 - i * 0.7, -3 + i * 2), 0.35, "brown", "pagina")
        if posa.get("scuoti"):
            L.riga(tela, Q(-2.2, 1.6), Q(1, 1.4), 0.6, "red", "pagina")
    return (v.prof(g["bacino"]) + 6.0, 3.0, f)


def _provette(tela, v, g, posa):
    def f():
        b = v.xy(g["bacino"] + g["su"] * 2.4 + np.array([0, 4.0, 0]))
        w = 4.6 if not L.lato(v) else 3.0
        segmento(tela, (b[0] - w, b[1]), (b[0] + w, b[1]), 1.0, 1.0, R["cuoio"], "cintura")
        if v.dir != "up":
            for i, c in enumerate(("green", "red", "yellow", "purple")):
                x = b[0] - w + 1 + i * (2 * w - 2) / 3
                L.riga(tela, (x, b[1] + 0.4), (x, b[1] + 2), 0.6, c, "provette")
    return (A.davanti(v, g) + 1.6, 1.9, f)


def _buchi(tela, v, g, posa):
    def f():
        a = v.xy(g["bacino"] - np.array([0, 0, 5.0]))
        for dx, dy in ((-3, 0), (2.4, 2.4), (-0.6, 4)):
            L.riga(tela, (a[0] + dx, a[1] + dy), (a[0] + dx + 0.5, a[1] + dy), 0.8, "navy", "gonna")
    return (A.davanti(v, g) + 1.2, 1.5, f)


EXTRA = (A.gonna(R, "veste", 12.5, 7.6, orlo="ottone", balza="blue_d"), _buchi, _provette, _beuta, _pagina)
_B = dict(piega=2, gamba_l=(3, 4, 3), gamba_r=(-3, 4, 3), braccio_l=(8, 18, 24), braccio_r=(60, 12, 50), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(liquido=0, pag=(12, 30)), dict(liquido=0, scuote=1.2, pag=(12, 32), respiro=0.3), dict(liquido=1, scuote=-1.2, pag=(13, 33), respiro=0.6), dict(liquido=2, scuote=1.0, pag=(12, 32), puf=0.4, respiro=0.7, testa_off=(0, -0.2, 0.3)), dict(liquido=3, puf=1.0, pag=(13, 30), scuoti=1, piega=-2, braccio_l=(70, 20, 90), respiro=0.4, testa_off=(0, -0.4, 0.4)), dict(liquido=3, pag=(12, 29), scuoti=-1, braccio_l=(40, 18, 60))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.6, 0, 0.4, 3), [dict(piega=0, liquido=0, scuote=0.8 * np.sin(i * np.pi / 2), braccio_r=(78, 10, 14), braccio_l=(-22 * np.cos(i * np.pi / 4), 16, 20), gonna=1.4 * np.sin(i * np.pi / 4), pag=(12 + 1.5 * np.sin(i * np.pi / 4), 31 + 2 * np.cos(i * np.pi / 4))) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
