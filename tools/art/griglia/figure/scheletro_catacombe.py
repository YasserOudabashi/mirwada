"""Lo scheletro delle catacombe (nemico_base, aspetto scheletro_catacombe), a griglia: ossa bianche sottili, costole
che si vedono, teschio con le orbite nere e un punto rosso negli occhi, una cintura di cuoio marcio, la spada corta
arrugginita. Si muove a scatti come un burattino; quando muore crolla in un mucchio d'ossa e il teschio rotola via.
Pose sue (_mosse.py)."""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

CORPO = Umano(anca=11.0, busto=11.5, spalle=5.8, fianchi=2.4, braccio=5.6, avambraccio=5.0,
              coscia=5.6, stinco=5.6, piede=2.0, collo=1.4)
R = {"ossa": Rampa("grey", "grey_l", "white"), "cavo": Rampa("ink", "slate_d", "slate"),
     "pelle": Rampa("grey", "grey_l", "white"), "cuoio": Rampa("brown_dd", "brown_dd", "brown_d"),
     "ruggine": Rampa("brown_dd", "rust", "orange_d"), "sangue": Rampa("slate", "grey", "grey_l"),
     "luce": Rampa("red_d", "red", "pink")}
M = {"w": colore("white"), "g": colore("grey_l"), "K": colore("ink"), "E": colore("red")}
TESTA = {
    "down": ["...wwwwwww....", "..wwwwwwwwww..", ".wwwwwwwwwwgw.", ".wwwwwwwwwwwg.", ".wKKKwwwKKKwg.",
             ".wKKEwwwKEKwg.", ".wKKKwwwKKKgg.", "..wwwwKwwwwg..", "..gwwKKKwwgg..", "...wKwKwKwg...",
             "...gwgwgwg....", "....ggggg....."],
    "up": ["...wwwwwww....", "..wwwwwwwwww..", ".wwwwwwwwwwgw.", ".wwwwwwwwwwwg.", ".wwwwwwwwwwwg.",
           ".wwwwwwwwwwgg.", ".gwwwwwwwwwgg.", "..gwwwwwwwgg..", "...ggggggg....", "....ggggg....."],
    "left": ["....wwwwww....", "...wwwwwwwww..", "..wwwwwwwwwwg.", ".wwwwwwwwwwwg.", ".KKKwwwwwwwwg.",
             ".KEKwwwwwwwgg.", ".KKwwwwwwwwgg.", "Kwwwwwwwwwgg..", ".wKwKwwwwgg...", ".gwgwgwggg....",
             "..ggggg......."],
}
S = dict(P.S, falde=0, sciarpa=False, fiale=False, busto="cavo", braccio="ossa", avambraccio="ossa", gamba="ossa",
         piede="ossa", camicia=None, larghezza=(3.2, 4.6), spessore=0.55,
         arma=dict(manico=3.0, guardia=2.0, lama=13.0, spessa=(1.3, 1.0), punta=1.2, rampa="ruggine", elsa="cuoio",
                   metallo="ruggine"))


def _costole(tela, v, g, posa):
    """Quattro costole bianche sul petto scuro e la colonna in mezzo (da dietro solo la colonna)."""
    def f():
        for k in range(4):
            c = g["bacino"] + g["su"] * (5.0 + k * 1.7)
            larga = 3.6 - abs(k - 1.5) * 0.4
            if v.dir in ("down", "up"):
                segmento(tela, v.xy(c - g["destra"] * larga), v.xy(c + g["destra"] * larga), 0.6, 0.6, R["ossa"],
                         "costole", separa=False)
            else:
                segmento(tela, v.xy(c - np.cross(g["su"], g["destra"]) * 1.6), v.xy(c), 0.6, 0.6, R["ossa"], "costole",
                         separa=False)
        segmento(tela, v.xy(g["bacino"]), v.xy(g["collo"]), 0.7, 0.7, R["ossa"], "colonna", separa=False)
    return (v.prof(g["bacino"]) + 0.05, 1.1, f)


EXTRA = (_costole,)
ANIM = _mosse.SCHELETRO


# le ossa del mucchio: dove finiscono (destra, avanti), quanto sono lunghe, come sono girate, da che altezza cadono
OSSA = ((-6, 0, 9, 20, 12), (4, -1, 10, 160, 15), (-1, 3, 9, 95, 20), (6, 3, 8, 40, 9), (-7, 4, 8, 130, 22), (0, -3, 11, 5, 10),
        (-3, -1, 8, 60, 25), (3, 5, 8, 175, 18))


def _mucchio(tela, v, posa):
    """Morto: niente piu' lo tiene insieme. Le ossa cadono una sull'altra (`mucchio` 0..1), il teschio rotola via."""
    m = posa["mucchio"]
    parti = []
    for i, (x, y, lungo, giro, alto) in enumerate(OSSA):
        c = np.array([x * (0.5 + 0.5 * m), y, 1.0 + (i % 3) * 1.4 + alto * (1 - m)])
        a = np.radians(giro + (1 - m) * 70 * (1 if i % 2 else -1))
        lancia = np.array([np.cos(a), np.sin(a), (1 - m) * 0.5]) * lungo / 2

        def osso(c=c, lancia=lancia, i=i):
            segmento(tela, v.xy(c - lancia), v.xy(c + lancia), 1.1, 1.1, R["ossa"], f"osso{i}")
            for e in (c - lancia, c + lancia):
                segmento(tela, v.xy(e), v.xy(e), 1.6, 1.6, R["ossa"], f"osso{i}", uniti=(f"osso{i}",))
        parti.append((v.prof(c) + c[2] * 0.2, osso))

    def cassa():                                     # la cassa toracica in cima al mucchio
        x, y = v.xy(np.array([-1.0, 1.0, 4.5 + 16 * (1 - m)]))
        segmento(tela, (x - 3, y), (x + 3, y), 3.6, 3.6, R["cavo"], "cassa")
        for k in range(4):
            segmento(tela, (x - 4.5 + k * 3, y - 2.6), (x - 4.5 + k * 3, y + 2.6), 0.6, 0.6, R["ossa"], "cassa", separa=False)
        segmento(tela, (x - 5.4, y - 2.8), (x + 5.4, y - 2.8), 0.6, 0.6, R["ossa"], "cassa", separa=False)
    parti.append((v.prof(np.array([0, 1.0, 0])) + 1.2, cassa))

    def spada():
        a, b = np.array([10.0, 2.0, 0.6]), np.array([13.0, -12.0, 0.6])
        segmento(tela, v.xy(a), v.xy(a + (b - a) * 0.25), 0.9, 0.9, R["cuoio"], "spada")
        segmento(tela, v.xy(a + (b - a) * 0.25), v.xy(b), 1.3, 0.8, R["ruggine"], "spada", uniti=("spada",))
    parti.append((-60, spada))

    def teschio():
        t = np.array(posa["testa_via"], float)
        # rotola in avanti: di profilo gira a quarti, da davanti e da dietro alterna faccia e nuca
        q = posa.get("testa_quarti") or 0
        righe = TESTA["left"] if v.dir in ("left", "right") else TESTA[v.dir if q in (0, 1) else {"down": "up", "up": "down"}[v.dir]]
        gira = q if v.dir == "left" else -q % 4 if v.dir == "right" else (1 if q == 1 else 0)
        w, h = len(righe[0]), len(righe)
        if gira % 2:
            w, h = h, w
        x, y = v.xy(t)
        griglia(tela, righe, M if q == 0 and m < 0.5 else {**M, "E": colore("ink")}, int(round(x - w / 2)), int(round(y - h / 2)), "testa",
                specchia=v.dir == "right", ruota=gira)
    parti.append((v.prof(np.array(posa["testa_via"])) + 3, teschio))
    for _, f in sorted(parti, key=lambda p: p[0]):
        f()


def disegna(tela, v, g, posa):
    if posa.get("mucchio"):
        _mucchio(tela, v, posa)
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
