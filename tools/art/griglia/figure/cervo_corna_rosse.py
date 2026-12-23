"""Il cervo dalle corna rosse (nemico_base, aspetto cervo_corna_rosse), a griglia: un cervo della Valle impazzito,
manto bruno scuro con le costole che si vedono, corna enormi ramificate rosso sangue con le punte accese, occhi rossi,
schiuma alla bocca. Raspa, abbassa le corna e carica; quando arriva le butta in su."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=15.0, largo=2.6, zampa=(8.0, 7.6), collo=7.5, piedi_pari=True)
R = {"manto": Rampa("brown_dd", "brown_d", "brown"), "manto_scuro": Rampa("ink", "brown_dd", "brown_d"),
     "piede": Rampa("ink", "ink", "brown_dd"), "pancia": Rampa("brown_d", "brown", "tan"),
     "corna": Rampa("red_d", "red", "pink"), "punte": Rampa("red", "pink", "white"),
     "corna_lontane": Rampa("brown_dd", "red_d", "red"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"b": colore("brown_d"), "B": colore("brown_dd"), "t": colore("brown"), "E": colore("red"), "K": colore("ink"),
     "w": colore("white")}
TESTA = {
    "down": [".bb.....bb.", "..bbbbbbb..", ".bbEbbbEbb.", "..bbbbbbb..", "...btttb...", "...ttKtt...", "....www...."],
    "up": [".bb.....bb.", "..bbbbbbb..", ".bbbbbbbbb.", "..bbbbbbb..", "...bBBBb..."],
    "left": ["....bb.....", "...bbbbbB..", "..bEbbbbB..", ".bbbbbbb...", "Kttbbbb....", ".wwtb......"],
}
APERTA = TESTA
B = dict(zampa=(2.2, 2.8, 1.1), corpo=(4.4, 4.8), coda="corta", pancia=True, collo=3.0, muso=2)


def _corna(tela, v, g, posa):
    """Corna rosse enormi, a rami: l'asta esce di lato e curva in su, tre punte per corno, accese in cima. Di profilo
    si vedono tutte e due: quella lontana piu' indietro e piu' scura."""
    giu = posa.get("corna_avanti") or 0.0            # 0: dritte sulla testa, 1: puntate in avanti (la carica)

    def corno(x, y, s, r, gr, k=1.0):
        h = min(1.0, (y - 3.0) / 17.0)               # nel balzo visto da dietro le corna si accorciano: restano nella cella
        if v.dir in ("left", "right"):               # di profilo ruotano verso il muso
            c, n = np.cos(giu * 1.75), np.sin(giu * 1.75) * (-1 if v.dir == "left" else 1)
        else:                                        # di fronte si schiacciano: verso chi guarda o via
            c, n = 1 - giu * (1.35 if v.dir == "down" else 0.55), 0.0
        d = lambda dx, dy: (x + dx * (c if n else 1) - dy * n, y + dx * n + dy * c)
        asta = [(0, 0), (s * 5 * k, -4 * h), (s * 7.5 * k, -9 * h), (s * 6 * k, -15 * h)]
        for i, (a, b) in enumerate(zip(asta, asta[1:])):
            segmento(tela, d(*a), d(*b), 1.3 - i * 0.25, 1.05 - i * 0.25, r, gr, uniti=(gr,), separa=i == 0)
        for (px, py), (dx, dy) in ((asta[1], (s * 5 * k, -1.5)), (asta[2], (s * 5 * k, -4)), (asta[2], (-s * 4 * k, -4))):
            q = (px + dx, py + dy * h)
            segmento(tela, d(px, py), d(*q), 0.8, 0.6, r, gr, uniti=(gr,), separa=False)
            segmento(tela, d(*q), d(*q), 0.6, 0.6, R["punte"], gr, uniti=(gr,), separa=False)
        segmento(tela, d(*asta[3]), d(*asta[3]), 0.6, 0.6, R["punte"], gr, uniti=(gr,), separa=False)

    def f():
        x, y = v.xy(g["testa"])
        if v.dir in ("down", "up"):
            for s in (-1, 1):
                corno(x + s * 1.5, y - 3, s, R["corna"], f"corna{s}")
        else:
            s = 1 if v.dir == "left" else -1          # all'indietro rispetto al muso
            corno(x - s * 0.5, y - 3.5, -s, R["corna_lontane"], "corna_l", 0.7)
            corno(x + s * 1.0, y - 3, s, R["corna"], "corna_v", 0.9)
    return (v.prof(g["testa"]) + (8.5 if v.dir == "up" else 2.5), 3.2, f)


def _costole(tela, v, g, posa):
    def f():
        if v.dir not in ("left", "right"):
            return
        for k in range(4):
            p = g["spalle"] + (g["anche"] - g["spalle"]) * (0.2 + k * 0.12) - g["su"] * 1.0
            x, y = v.xy(p)
            segmento(tela, (x, y - 2), (x, y + 2), 0.4, 0.4, R["manto_scuro"], "costole", separa=False)
    return (v.prof((g["anche"] + g["spalle"]) / 2) + 0.2, 1.4, f)


EXTRA = (_corna, _costole)
_CARICA = dict(piega=10, bruca=0.5, bruca_z=9.0, corna_avanti=1.0, avanti=-7, coda=(50, 0))      # testa bassa, corna puntate
ANIM = {
    # nervoso: la testa scatta di qua e di la', sbuffa, raspa
    "idle": _bestia.serie([
        dict(testa=(22, 0)), dict(testa=(30, 0), piega=3), dict(testa=(8, 30), coda=(40, 20)), dict(testa=(10, -30), coda=(40, -20)),
        dict(testa=(34, 0), piega=5, ant_l=(38, 2, -84)), dict(testa=(34, 0), piega=5, ant_l=(-26, 2, -10), zolle=(4, -1, 0.5))]),
    "walk": _bestia.andatura("trotto", n=8, ampia=30, alza=84, alto=1.6, becco=5, coda=(40, 0), testa=26, dondola=8),
    # si pianta, raspa e abbassa le corna
    "anticipo": _bestia.serie([dict(p, lampo_occhi=True) for p in (
        dict(testa=(30, 0), piega=5, corna_avanti=0.2, ant_l=(40, 2, -90), avanti=-3),
        dict(_CARICA, piega=8, bruca=0.35, corna_avanti=0.6, ant_l=(-28, 2, -8), zolle=(1, -1, 0.4), avanti=-5),
        dict(_CARICA, ant_l=(42, 2, -92), post_l=(-14, 3, 10), post_r=(8, 3, 26)),
        dict(_CARICA, piega=13, ant_l=(-30, 2, -8), post_l=(-18, 3, 14), post_r=(12, 3, 34), zolle=(1, -1, 0.55), avanti=-8))], False),
    # parte, si stende in aria con le corna avanti, incorna e le butta in su
    "attack": _bestia.serie([
        dict(_CARICA, piega=6, ant_l=(46, 2, -80), ant_r=(30, 2, -90), post_l=(-34, 3, 6), post_r=(-28, 3, 6), avanti=-6,
             per_vista={"up": {"avanti": -1}}),
        dict(_CARICA, piega=0, ant_l=(62, 2, -20), ant_r=(54, 2, -24), post_l=(-54, 3, 6), post_r=(-60, 3, 6), avanti=-5, volo=3.5),
        dict(_CARICA, piega=8, bruca=0.35, ant_l=(34, 2, 0), ant_r=(26, 2, 0), post_l=(-40, 3, 8), post_r=(-46, 3, 8), avanti=-3.5,
             corna_avanti=0.8),
        dict(piega=-12, testa=(-34, 0), ant_l=(18, 2, 0), ant_r=(10, 2, 0), post_l=(-16, 3, 14), post_r=(-20, 3, 14), avanti=-1,
             corna_avanti=0.15, coda=(70, 0)),
        dict(piega=-4, testa=(-10, 16), avanti=-1.5, coda=(50, 0)), dict(testa=(22, 0))], False),
    "stagger": _bestia.serie([
        dict(piega=-9, testa=(-30, 24), avanti=-2, ant_l=(30, 6, -50), ant_r=(12, 6, 0), sangue=0.8, coda=(-20, 0)),
        dict(piega=-4, testa=(-20, 40), avanti=-3, ant_l=(-16, 8, 0), ant_r=(24, 8, 0), post_l=(14, 4, 40), sangue=1.4, coda=(-30, 0)),
        dict(piega=8, testa=(30, 20), avanti=-2.5, ant_l=(26, 8, -50), ant_r=(-10, 8, 0), sangue=0.6, corna_avanti=0.2),
        dict(piega=4, testa=(30, 0), avanti=-1)], False),
    # gli cedono le zampe davanti, le corna si piantano a terra, poi si rovescia sul fianco
    "death": _bestia.serie([
        dict(piega=-8, testa=(-30, 0), sangue=0.8, ant_l=(20, 5, 0), ant_r=(-10, 5, 0), avanti=-2),
        dict(piega=10, testa=(20, 0), sangue=1.4, ant_l=(30, 5, -80), ant_r=(20, 5, -60), avanti=-3),
        dict(piega=20, bruca=0.6, bruca_z=8, corna_avanti=0.6, ant_l=(40, 6, -128), ant_r=(34, 6, -124), post_l=(-6, 4, 10),
             post_r=(4, 4, 10), avanti=-6, sangue=0.6),
        dict(piega=22, bruca=0.7, bruca_z=6, corna_avanti=0.8, ant_l=(44, 8, -134), ant_r=(38, 8, -130), avanti=-6, pozza=0.8),
        dict(piega=16, bruca=0.7, bruca_z=6, corna_avanti=0.7, ant_l=(50, 14, -140), ant_r=(44, 14, -136), post_l=(20, 10, 60),
             post_r=(26, 10, 70), avanti=-5, pozza=1.4, coda=(-10, 0)),
        _bestia.steso(piega=6, testa=(60, 10), corna_avanti=0.4, ant_l=(60, 26, 120), ant_r=(54, 22, 120), post_l=(50, 26, 120),
             post_r=(44, 22, 120), cade=12, avanti=-3, pozza=2.0, coda=(-30, 0), senza_luna=True),
        _bestia.steso(testa=(74, 10), corna_avanti=0.3, ant_l=(76, 44, 140), ant_r=(68, 36, 140), post_l=(58, 44, 130), post_r=(50, 36, 130),
             cade=24, avanti=-3, pozza=2.6, coda=(-34, 10), senza_luna=True),
        ] + [_bestia.steso(testa=(80, 12), corna_avanti=0.3, ant_l=(84, 54, 150), ant_r=(76, 44, 150), post_l=(64, 54, 140), post_r=(56, 44, 140),
                  cade=28, avanti=-3, pozza=p, coda=(-36, 12), senza_luna=True) for p in (3.0, 3.3, 3.5)], False),
}


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
