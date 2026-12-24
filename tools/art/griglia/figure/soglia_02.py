"""Chi seppelli' tutti (personaggio, aspetto soglia_02), a griglia: scavo' un'ultima fossa e non ebbe il coraggio di dire per chi
era. Un becchino pallido e altissimo, curvo, col cilindro sgualcito e il velo da lutto sul viso, la giacca nera a coda, la
pala d'osso e una bara piccola legata sulla schiena; dalla lapide che porta al collo manca il nome. Da fermo si toglie il
cilindro davanti a te, china il capo, e se lo rimette. Cammina piano, contando i passi."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=14.5, busto=13.0, spalle=5.2, fianchi=2.6, braccio=6.6, avambraccio=6.4, coscia=7.2, stinco=7.2, piede=2.8, collo=1.4)
R = {"pelle": Rampa("grey", "grey_l", "white"), "giacca": Rampa("ink", "navy", "slate_d"), "braghe": Rampa("ink", "slate_d", "slate"), "osso": Rampa("tan", "cream", "white"), "velo": Rampa("ink", "slate_d", "slate"), "legno": Rampa("brown_dd", "brown_d", "brown"), "pietra": Rampa("slate", "grey", "grey_l"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "sangue": Rampa("slate", "grey", "grey_l")}
M = {"v": colore("slate_d"), "V": colore("slate"), "k": colore("ink"), "S": colore("grey_l"), "s": colore("grey"), "w": colore("white"), "H": colore("white"), "h": colore("grey_l"), "e": colore("cyan")}
TESTA = {
    "down": ["....HHHHHH....", "...HHHHHHHH...", "..HHhHHHHhHH..", "..HSSSSSSSSH..", "..HSssSSssSH..", "..HSkekSkekSH.", "..HSSSssSSSH..", "..hvkvkvkvkh..", "..hkvkvkvkvh..", "..hvkvkvkvkh..", "...kvkvkvkv...", "....vkvkvk....", ".....kvkv....."],
    "up": ["....HHHHHH....", "...HHHHHHHH...", "..HHhHHHHhHH..", "..HHHHHHHHHH..", "..HHHhHHhHHH..", "..HHHHHHHHHH..", "..HHhHHHHhHH..", "..hHHHHHHHHh..", "..hHHhHHhHHh..", "...hHHHHHHh...", "...hHHhhHHh...", "....h.hh.h....", ".............."],
    "left": ["....HHHHHH....", "...HHHHHHHH...", "..HHHHHHhHHH..", "..SSSSHHHHHH..", "..SssSSHHHHH..", "..kekSSHHhHH..", ".SSSSSSsHHHH..", "..kvkvkSHHHh..", "..vkvkvsHHHh..", "..kvkvkhHHh...", "..vkvkv.hh....", "..kvkv...h....", "...kv........."],
}
S = dict(P.S, profilo=0.86, falde=11.0, sciarpa=False, fiale=False, busto="giacca", braccio="giacca", avambraccio="giacca", gamba="braghe", piede="cuoio", camicia=None, larghezza=(4.2, 5.0), spessore=0.92, testa_su=5.0, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _cilindro(tela, v, g, posa):
    """In testa, o nella mano sinistra mentre saluta (`tolto` 0..1)."""
    k = posa.get("tolto") or 0

    def f():
        t = np.array(v.xy(g["testa"] + g["su"] * 10.0))
        m = np.array(v.xy(g["mano_l"])) + np.array([0, -1.0])
        x, y = t * (1 - k) + m * k
        segmento(tela, (x - 6.4, y + 1), (x + 6.4, y + 1), 1.2, 1.2, R["giacca"], "tesa")
        segmento(tela, (x, y), (x + 0.8, y - 7), 3.9, 4.3, R["giacca"], "tuba", tappi=False)
        L.riga(tela, (x - 3.8, y - 1.6), (x + 4, y - 1.8), 0.8, "grey_l", "tuba")
    return (v.prof(g["testa"]) + 2.6 + 3 * k, 3.4, f)


def _bara(tela, v, g, posa):
    c = g["spalle_c"] - np.array([0, 5.0, 4.0])
    s = L.lato(v)

    def f():
        x, y = v.xy(c)
        k = 0.55 if s else 1.0
        L.pezza(tela, [(x - 4.5 * k + 1, y - 13), (x + 4.5 * k + 1, y - 13), (x + 7.5 * k, y - 6), (x + 4 * k, y + 13), (x - 4 * k, y + 13), (x - 7.5 * k, y - 6)], R["legno"], "bara")
        L.riga(tela, (x, y - 9), (x, y + 2), 0.6, "tan", "bara")
        L.riga(tela, (x - 2.4 * k, y - 5), (x + 2.4 * k, y - 5), 0.6, "tan", "bara")
    return (v.prof(c) - (1.5 if v.dir != "up" else -4.0), 0.4, f)


def _pala(tela, v, g, posa):
    s = L.lato(v)

    def f():
        x, y = v.xy(g["mano_r"])
        segmento(tela, (x, y - 11), (x + s * 1, v.piedi - 6), 1.0, 1.0, R["osso"], "asta")
        for q in (-1, 1):
            L.punto(tela, x + q * 1.4, y - 12, 1.4, R["osso"], "nocca", uniti=("nocca",))
        w = 3.4 if not s else 2.2
        L.pezza(tela, [(x - w, v.piedi - 7), (x + w, v.piedi - 7), (x + w, v.piedi - 2), (x, v.piedi + 1), (x - w, v.piedi - 2)], R["osso"], "pala")
        L.punto(tela, x, y, 1.8, R["pelle"], "pugno")
    return (v.prof(g["mano_r"]) + 2.4 + (2.6 if v.lato_visibile() == "r" else 0), 2.6, f)


def _lapide(tela, v, g, posa):
    def f():
        if v.dir == "up":
            return
        x, y = v.xy(g["collo"] - g["su"] * 7 + np.array([0, 4.5, 0]))
        a = v.xy(g["collo"])
        for e in (-1, 1):
            L.riga(tela, (a[0] + e * 3, a[1]), (x, y - 3), 0.4, "slate", "cordino")
        segmento(tela, (x, y - 1), (x, y + 2), 2.4, 2.4, R["pietra"], "lapide")
        L.riga(tela, (x - 1.2, y), (x + 1.2, y), 0.4, "slate_d", "lapide")
    return (v.prof(g["bacino"]) + 3.6, 1.8, f)


EXTRA = (_bara, _lapide, _pala, _cilindro)
_B = dict(piega=8, gamba_l=(3, 3, 4), gamba_r=(-3, 3, 4), braccio_l=(6, 12, 14), braccio_r=(22, 14, 44), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_l=(150, 26, 60), respiro=0.3), dict(braccio_l=(110, 16, 60), tolto=1, piega=12, testa_off=(0, 0.6, -0.8), respiro=0.5), dict(braccio_l=(54, -6, 84), tolto=1, piega=20, testa_off=(0, 1.2, -1.6), respiro=0.5), dict(braccio_l=(54, -6, 84), tolto=1, piega=20, testa_off=(0, 1.2, -1.6), respiro=0.2), dict(braccio_l=(150, 26, 60), piega=10)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.75, 0, 0.6, 3), [dict(piega=12, testa_off=(0, 0.6, -0.8), braccio_l=(-14 * np.cos(i * np.pi / 4), 10, 10), braccio_r=(24 + 10 * np.cos(i * np.pi / 4), 14, 44), bob=-0.6 * (i % 4 == 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
