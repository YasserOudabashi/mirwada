"""Il devoto fuori controllo (nemico_base, aspetto devoto_fuori_controllo), a griglia: monaco fanatico con la
tonsura, occhi spiritati bianchi, bocca aperta che urla, saio bianco sporco e strappato, cordone rosso alla vita,
piedi nudi; un turibolo di ottone fumante (la catena e la sfera) che dondola mentre prega. Lo fa roteare sopra la testa e
sputa braci in avanti. Pose sue (_mosse.py)."""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=10.5, busto=12.0, spalle=6.0, fianchi=3.0, braccio=5.4, avambraccio=5.0, coscia=5.2, stinco=5.2, piede=2.2, collo=0.6)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "saio": Rampa("grey", "grey_l", "white"),
     "cordone": Rampa("red_d", "red", "pink"), "catena": Rampa("slate", "grey", "grey_l"),
     "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "fumo": Rampa("grey", "grey_l", "white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("red_d", "red_d", "red"),
     "luce": Rampa("blue", "cyan", "white")}
M = {"H": colore("brown_d"), "S": colore("skin_l"), "d": colore("skin_m"), "K": colore("ink"), "w": colore("white"), "m": colore("red_d"), "E": colore("white")}
TESTA = {
    "down": ["....SSSSSS....", "...SSSSSSSS...", "..HSSSSSSSSH..", "..HHSSSSSSHH..", "..SKKSSSSKKS..", "..SKwSSSSwKS..", "..SSSSddSSSd..", "..SSSKmmKSSd..", "...SSmmmmSd...", "....dddddd...."],
    "up": ["....SSSSSS....", "...SSSSSSSS...", "..HSSSSSSSSH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "..HHHHHHHHHH..", "...HHHHHHHH...", "....dddddd...."],
    "left": ["....SSSSSS....", "...SSSSSSSS...", "..SSSSSSSSHH..", "..SSSSSSHHHH..", "..KKSSSSHHHH..", "..wKSSSSHHHH..", ".SSSSSSdHHH...", "..KmmSSSdH....", "..mmmSSSd.....", "...dddddd....."],
}
S = dict(P.S, falde=10.0, sciarpa=False, fiale=False, busto="saio", braccio="saio", avambraccio="pelle", gamba="saio", piede="pelle", camicia="cordone", larghezza=(5.6, 6.0),
         arma=dict(manico=1.0, guardia=0, lama=9.0, spessa=(0.4, 0.4), punta=0, rampa="catena", elsa="catena", metallo="catena"))


def _turibolo(tela, v, g, posa):
    """La sfera di ottone traforata in fondo alla catena: il fumo sale a sbuffi (`fumo`), o le resta dietro in cerchio
    quando rotea (`ruota`)."""
    d = g["arma_d"]
    pomo = g["arma_pomo"]
    tip = pomo + d * 10.5

    def f():
        x, y = v.xy(tip)
        if posa.get("ruota"):
            a0 = np.arctan2(d[1], d[0])
            for k in range(1, 7):
                a = a0 + k * 0.42                    # la direzione gira verso destra: la scia sta dall'altra parte
                q = v.xy(pomo + np.array([np.cos(a), np.sin(a), 0.02]) * 10.5)
                segmento(tela, q, q, 1.9 - k * 0.2, 1.9 - k * 0.2, R["fumo"] if k > 2 else R["ottone"], "scia", separa=False)
        elif not posa.get("arma_a_terra"):
            fase = posa.get("fumo") or 0
            for k in range(3):
                alto = (k * 2 + fase) % 6
                q = (x + np.sin(alto * 1.3) * 1.2, y - 3.5 - alto * 1.3)
                segmento(tela, q, q, 1.3 - alto * 0.12, 1.3 - alto * 0.12, R["fumo"], "fumo", separa=False)
        segmento(tela, (x, y), (x, y), 2.8, 2.8, R["ottone"], "turibolo")
        segmento(tela, (x - 1.6, y + 0.4), (x + 1.6, y + 0.4), 0.5, 0.5, R["cordone"], "turibolo", separa=False)
    return (v.prof(tip) + 0.2, 2.6, f)


def _braci(tela, v, g, posa):
    """Le braci accese che il turibolo sputa in avanti (`braci`: a che punto del volo sono)."""
    t = posa.get("braci") or 0
    c = np.array([0.0, 17.0 + t * 5.0, 17.0 - t * 3.0])

    def f():
        for i, (dx, dy, dz) in enumerate(((0, 6, 1), (-3, 4, 4), (3.5, 4, -2), (-5, 1, -1), (5, 0, 3), (0, 1, 6)) if t else ()):
            p = c + np.array([dx, dy * 0.8, dz]) * (0.45 + t * 0.6)
            if p[1] > 28 or (t > 1.2 and i % 2):
                continue
            p[2] = max(p[2], 1.0)
            x, y = v.xy(p)
            r = 1.7 - t * 0.6
            segmento(tela, (x, y), (x, y), r, r, None, f"brace{i}", separa=False,
                     colore_fisso=colore("yellow" if i % 3 == 0 else "orange" if i % 3 == 1 else "red"))
    return (v.prof(c) + 1.0, 5, f)


EXTRA = (_turibolo, _braci)

ANIM = _mosse.DEVOTO


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
