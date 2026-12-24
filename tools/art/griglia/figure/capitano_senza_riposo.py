"""Il capitano senza riposo (nemico_base, aspetto capitano_senza_riposo), a griglia: ha mandato tutti avanti e ha giurato di
chiudere la fila; la fila non e' finita. Alto e dritto nel cappotto blu coi bottoni d'oro bruciato in fondo, il bicorno di
traverso, meta' faccia e' teschio; alla cintura il mazzo delle piastrine dei suoi, nella sinistra una lanterna accesa per chi
e' rimasto indietro, nella destra la sciabola. Da fermo si volta a contare la fila; saluta con la lama davanti al viso prima
di colpire. Quando cade si mette sull'attenti in ginocchio e posa la lanterna."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=13.0, busto=12.5, spalle=6.2, fianchi=2.6, braccio=5.8, avambraccio=5.6, coscia=6.4, stinco=6.4, piede=2.4, collo=0.9)
R = {"pelle": Rampa("slate", "grey_l", "white"), "cappotto": Rampa("ink", "navy", "blue_d"), "oro": Rampa("orange_d", "amber", "yellow"),
     "osso": Rampa("tan", "cream", "white"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "lama": Rampa("slate", "grey", "grey_l", riflesso="white"),
     "braghe": Rampa("grey", "grey_l", "white"), "stivali": Rampa("ink", "brown_dd", "brown_d"), "sangue": Rampa("red_d", "red_d", "red"), "luce": Rampa("orange", "yellow", "white"),
     "camicia": Rampa("grey", "grey_l", "white"), "nastro": Rampa("red_d", "red", "red")}
M = {"N": colore("navy"), "n": colore("ink"), "o": colore("amber"), "S": colore("grey_l"), "s": colore("grey"), "B": colore("cream"), "b": colore("tan"), "K": colore("ink"), "E": colore("cyan"), "W": colore("slate")}
TESTA = {
    "down": ["......oo......", "..NNNNNNNNNN..", ".NNNNNNNNNNNN.", "NNooooooooooNN", "NnnnnnnnnnnnnN", "..WSSSSBBBBb..", "..WSKKSBKKBb..", "..WSEKSBEKBb..", "..WSSSsBKBBb..", "...SSssBKBb...", "...sKKKKbKb...", "....sSSbBb...."],
    "up": ["......oo......", "..NNNNNNNNNN..", ".NNNNNNNNNNNN.", "NNNNNNNNNNNNNN", "NnnnnnnnnnnnnN", "..WWWWWWWWWW..", "..WWWWWWWWWW..", "..WWWWWWWWWW..", "...WWWWWWWW...", "...WWWWWWWW...", "....sssss.....", "....ssss......"],
    "left": ["....NNNNN.....", "..NNNNNNNNN...", ".NNNNNNNNNNN..", "NNoooooooNNNN.", "NnnnnnnnnnnnN.", "...SSSSWWWWW..", "..SKKSSWWWWW..", "..SEKSSSWWWW..", ".SSSSSSSWWW...", "...SSssSWWW...", "...KKKsSWW....", "....SSss......"],
}
S = dict(P.S, falde=11.0, sciarpa=False, fiale=False, busto="cappotto", braccio="cappotto", avambraccio="cappotto", gamba="braghe", piede="stivali", camicia="camicia", larghezza=(4.6, 6.4),
         arma=dict(manico=3.4, guardia=2.6, lama=17.0, spessa=(1.0, 0.8), punta=3.0, rampa="lama", elsa="cuoio", metallo="oro"))


def _addosso(tela, v, g, posa):
    """Le spalline a frange, i bottoni, e il mazzo di piastrine alla cintura che tintinna (`suona`)."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        for lato in "lr":
            x, y = v.xy(g[f"spalla_{lato}"])
            segmento(tela, (x - 2, y - 1), (x + 2, y - 1), 1.7, 1.7, R["oro"], f"spallina{lato}")
            for k in (-2, 0, 2):
                L.riga(tela, (x + k, y + 1), (x + k, y + 2.6), 0.5, "amber", f"spallina{lato}")
        if v.dir != "up":
            for i in range(3):
                q = v.xy(g["collo"] - g["su"] * (3.5 + i * 3) + avanti * 4.6 + g["destra"] * 2.2)
                L.riga(tela, q, q, 0.7, "yellow", f"bottone{i}")
        q = v.xy(g["bacino"] - g["destra"] * 4.2 + avanti * 2)
        o = posa.get("suona") or 0
        for i in range(5):
            segmento(tela, (q[0] + i - 2, q[1] + 1), (q[0] + (i - 2) * 1.7 + o, q[1] + 5 + i % 2), 0.9, 1.1, R["lama"], f"piastrina{i}")
    return (v.prof(g["bacino"]) + (3.2 if v.dir != "up" else -0.5), 1.6, f)


def _lanterna(tela, v, g, posa):
    k = posa.get("posata")

    def f():
        x, y = v.xy(g["mano_l"])
        if k:
            x, y = v.cx - 11, v.piedi - 9
        o = posa.get("dondola") or 0
        L.riga(tela, (x, y), (x + o, y + 2.4), 0.5, "slate", "gancio")
        x += o
        segmento(tela, (x, y + 3), (x, y + 3), 1.9, 1.9, R["cuoio"], "lant")
        segmento(tela, (x, y + 5), (x, y + 8), 2.1, 2.1, R["luce"], "lant", tappi=False, uniti=("lant",))
        L.riga(tela, (x - 2.6, y + 9), (x + 2.6, y + 9), 0.8, "brown_dd", "lant")
    return (v.prof(g["mano_l"]) + (2.0 if not k else 9.0), 2.4, f)


EXTRA = (_addosso, _lanterna)
_B = dict(piega=2, gamba_l=(5, 4, 5), gamba_r=(-5, 4, 5), braccio_l=(34, 16, 50), braccio_r=(8, 18, 16), arma=(-58, 14), presa=6.0)
_SALUTO = dict(piega=-2, braccio_r=(64, -6, 96), arma=(84, 0), presa=2.0)
_FEND = dict(piega=20, braccio_r=(96, -2, 0), arma=(-8, -30), presa=8.0, avanti=1.5, gamba_l=(42, 5, 42), gamba_r=(-32, 6, 8), gira=-16)
ANIM = {
    # si volta a contare quelli che ha mandato avanti: uno, due, tre
    "idle": _mosse.serie(_B, [dict(respiro=r, testa=(0, t), testa_quarti=q, dondola=d, suona=u) for r, t, q, d, u in ((0, 0, 0, 0, 0), (0.4, 0, 0, 0.7, 0), (0.8, -30, -1, 1, 0.8), (0.8, -30, -1, 0, -0.8), (0.4, 0, 0, -0.7, 0), (0, 0, 0, -1, 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.9, 0, 0.7, 3), [dict(piega=3, braccio_l=(34 + 10 * np.sin(i * np.pi / 4), 16, 50), braccio_r=(8 - 16 * np.sin(i * np.pi / 4), 16, 14), dondola=1.2 * np.sin(i * np.pi / 4), suona=(-1) ** i * 0.8) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(_SALUTO, braccio_r=(50, 4, 70), arma=(50, 10), lampo=True), dict(_SALUTO, lampo=True, dondola=0.5), dict(_SALUTO, piega=-3, lampo=True, braccio_l=(60, 20, 30)), dict(piega=2, gira=24, braccio_r=(120, 34, 60), arma=(40, 160), presa=6.0, lampo=True, braccio_l=(70, 20, 20), gamba_l=(20, 5, 24), gamba_r=(-14, 6, 14))], False),
    "attack": _mosse.serie(_B, [dict(piega=10, gira=10, braccio_r=(136, 20, 20), arma=(50, 40), presa=6.0, avanti=1, gamba_l=(30, 5, 26), gamba_r=(-22, 6, 8), braccio_l=(40, 30, 30)), dict(_FEND, piega=16, gira=0, braccio_r=(112, 6, 4), arma=(14, 0), presa=8.0, avanti=1), dict(_FEND, braccio_l=(-10, 34, 30)), dict(_FEND, piega=22, gira=-24, braccio_r=(76, -14, 6), arma=(-20, -50), braccio_l=(-14, 34, 30)),
        dict(piega=12, gira=-14, braccio_r=(50, -6, 30), arma=(-30, -40), avanti=1.5, gamba_l=(24, 5, 26), gamba_r=(-16, 6, 8)), dict(dondola=0.8)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_l=(60, 44, 20), braccio_r=(40, 44, 20), sangue=0.9, faccia="dolore", suona=1), dict(piega=18, avanti=-3, gamba_l=(22, 5, 42), gamba_r=(0, 6, 34), sangue=1.4, faccia="dolore", arma=(-80, 0), presa=8.0), dict(piega=16, avanti=-2.5, gamba_l=(20, 5, 40), gamba_r=(0, 6, 34), arma=(-84, 0), presa=8.0, braccio_r=(40, 10, 20)), dict(piega=6, avanti=-1)], False),
    # in ginocchio posa la lanterna, si drizza sull'attenti, la testa cade: la fila e' finita
    "death": _mosse.serie(_B, [dict(piega=-8, avanti=-1, braccio_l=(50, 40, 20), braccio_r=(50, 40, 20), sangue=1.2), dict(piega=16, gamba_l=(26, 5, 50), gamba_r=(8, 6, 50), sangue=1.6), dict(piega=22, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(60, 10, 20), arma=(-86, 0), presa=9.0, braccio_r=(46, 8, 20)), dict(piega=30, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(70, 14, 0), arma=(-86, 0), presa=9.0, braccio_r=(46, 8, 20), posata=1),
        dict(piega=8, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(6, 8, 6), arma=(-86, 0), presa=9.0, braccio_r=(46, 8, 20), posata=1), dict(piega=-1, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(4, 8, 4), braccio_r=(64, 0, 96), arma=(84, 0), posata=1),
        dict(piega=2, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(4, 8, 4), braccio_r=(44, 6, 20), arma=(-86, 0), presa=9.0, posata=1, testa_off=(0, 0.6, -0.6)), *[dict(piega=p, gamba_l=(54, 6, 100), gamba_r=(8, 6, 100), braccio_l=(8, 8, 10), braccio_r=(48, 6, 16), arma=(-86, 0), presa=9.0, posata=1, testa_off=(0, 1.6, -1.8)) for p in (12, 16, 16)]], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
