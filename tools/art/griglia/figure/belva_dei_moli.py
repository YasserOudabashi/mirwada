"""La belva dei moli (nemico_base, aspetto belva_dei_moli), a griglia: un cane enorme e rognoso che vive sotto le
banchine, pelo giallastro a chiazze scure, collare di catena spezzata col lucchetto, orecchie mozze, muso largo con
la bava, occhi gialli. Ringhia sempre; azzanna e scuote la presa."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, segmento

CORPO = Quadrupede(lungo=15.0, largo=3.8, zampa=(6.0, 5.8), collo=4.0, piedi_pari=True)
R = {"manto": Rampa("brown", "tan", "cream"), "manto_scuro": Rampa("brown_d", "brown", "tan"),
     "piede": Rampa("brown_d", "brown", "tan"), "pancia": Rampa("tan", "cream", "white"),
     "chiazze": Rampa("brown_dd", "brown_d", "brown"), "catena": Rampa("slate_d", "slate", "grey"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"t": colore("tan"), "b": colore("brown"), "B": colore("brown_d"), "E": colore("yellow"), "K": colore("ink"),
     "w": colore("white"), "m": colore("red_d")}
TESTA = {
    "down": ["bb.......bb", "btbbtttbbtb", ".tttttttttt", "ttEKtttKEtt", "ttttttttttt", ".ttbbbbbtt.", ".tbKKKKKbt.",
             "..tbbbbbt..", "...w...w..."],
    "up": ["bb.......bb", "btbbtttbbtb", ".tttttttttt", "ttttbbbtttt", "ttttttttttt", ".ttttttttt.", "..ttttttt.."],
    "left": ["....bb.....", "...btbtt...", "..tEKtttt..", ".tttttttb..", "Kttttttb...", "bbbbtttb...", ".wmwbtb....",
             "..w.w......"],
}
APERTA = {
    "down": TESTA["down"][:5] + [".ttmmmmmtt.", ".tmwmwmwmt.", "..tmmmmmt..", "...w...w..."],
    "left": TESTA["left"][:5] + ["bmmmmtb....", ".wmwmtb....", "..mmm......"],
}
B = dict(zampa=(2.8, 3.4, 1.3), corpo=(4.8, 6.4), coda="corta", pancia=True, collo=2.6, muso=3)


def _chiazze_catena(tela, v, g, posa):
    def f():
        if v.dir != "down":
            for k, t in enumerate((0.25, 0.55, 0.8)):
                p = g["anche"] + (g["spalle"] - g["anche"]) * t + g["su"] * 2.5 + np.array([(k % 2 - 0.5) * 2, 0, 0])
                x, y = v.xy(p)
                segmento(tela, (x, y), (x + 1.5, y), 1.4, 1.2, R["chiazze"], f"chiazza{k}", separa=False)
        c = v.xy(g["collo"])
        segmento(tela, (c[0] - 3, c[1] + 1), (c[0] + 3, c[1] + 1), 0.9, 0.9, R["catena"], "collare")
        segmento(tela, (c[0] + 1, c[1] + 2), (c[0] + 2, c[1] + 6), 0.5, 0.5, R["catena"], "collare",
                 uniti=("collare",), separa=False)
    return (v.prof(g["collo"]) + 0.5, 2.5, f)


EXTRA = (_chiazze_catena,)
_RINGHIO = dict(piega=9, testa=(28, 0), bocca=1, coda=(-24, 0), ant_l=(10, 6, 0), ant_r=(-6, 6, 0), post_l=(-10, 4, 12), post_r=(4, 4, 12))
_ACQUATTATA = dict(piega=20, testa=(20, 0), bocca=1, ant_l=(48, 8, -96), ant_r=(44, 8, -92), post_l=(-14, 5, 16), post_r=(-6, 5, 16),
                   coda=(30, 0), arco=-1.0)
ANIM = {
    # testa bassa, ringhia a denti scoperti, la bocca si apre e si chiude, avanza di un niente
    "idle": _bestia.serie([dict(_RINGHIO, piega=p, bocca=b, testa=(t, y), avanti=a, coda=(-24, c)) for p, b, t, y, a, c in (
        (9, 1, 28, 0, 0, 0), (11, 0, 32, 0, 0.6, 6), (11, 1, 32, 0, 1.0, 0), (9, 1, 24, 22, 0.6, -6), (11, 0, 30, 10, 0.4, 0),
        (9, 1, 26, -20, 0, 6))]),
    # passo pesante da caccia: una zampa alla volta, le spalle che rollano, il muso a terra
    "walk": _bestia.andatura("passo", n=8, ampia=30, alza=66, becco=9, coda=(-20, 0), testa=30, dondola=16),
    # si schiaccia a terra davanti e abbaia
    "anticipo": _bestia.serie([dict(p, lampo_occhi=True) for p in (
        dict(_RINGHIO, piega=13, avanti=-1), dict(_ACQUATTATA, piega=17, bocca=0, avanti=-2),
        dict(_ACQUATTATA, testa=(-6, 0), avanti=-2.5), dict(_ACQUATTATA, piega=22, testa=(14, 0), avanti=-3.5))], False),
    # salta alla gola, chiude i denti e scuote la presa di qua e di la'
    "attack": _bestia.serie([
        dict(_ACQUATTATA, piega=4, testa=(0, 0), ant_l=(50, 5, -70), ant_r=(40, 5, -70), post_l=(-30, 4, 6), post_r=(-26, 4, 6), avanti=0),
        dict(piega=-14, testa=(-14, 0), bocca=1, ant_l=(76, 6, -30), ant_r=(68, 6, -30), post_l=(-56, 4, 4), post_r=(-50, 4, 4), avanti=2,
             volo=4, coda=(20, 0), arco=-1.0),
        dict(piega=4, testa=(12, 0), bocca=0, ant_l=(44, 5, 0), ant_r=(34, 5, 0), post_l=(-44, 4, 8), post_r=(-36, 4, 8), avanti=3.5, per_vista={"down": {"avanti": 1.5}},
             coda=(30, 0)),
        dict(piega=12, testa=(26, 44), bocca=0, ant_l=(30, 8, 0), ant_r=(22, 8, 0), post_l=(-24, 5, 14), post_r=(-18, 5, 14), avanti=4,
             coda=(10, -40)),
        dict(piega=12, testa=(26, -44), bocca=0, ant_l=(26, 8, 0), ant_r=(20, 8, 0), post_l=(-18, 5, 14), post_r=(-12, 5, 14), avanti=2.5,
             coda=(10, 40)),
        dict(_RINGHIO, avanti=0.6)], False),
    "stagger": _bestia.serie([
        dict(piega=-10, testa=(-20, -36), avanti=-2, ant_l=(34, 8, -60), ant_r=(10, 8, 0), bocca=1, sangue=0.8, coda=(-50, 0)),
        dict(piega=-2, testa=(10, -50), avanti=-3, ant_l=(-10, 9, 0), ant_r=(26, 9, 0), post_l=(24, 6, 60), post_r=(16, 6, 50), sangue=1.4,
             coda=(-60, 0)),
        dict(piega=6, testa=(40, -20), avanti=-2.5, ant_l=(22, 9, -40), post_l=(16, 6, 44), post_r=(10, 6, 36), sangue=0.6, coda=(-50, 0)),
        dict(_RINGHIO, avanti=-1)], False),
    # arretra zoppicando, le cedono le zampe di dietro, poi quelle davanti, si stende sul fianco
    "death": _bestia.serie([
        dict(piega=-8, testa=(-20, -30), sangue=0.8, bocca=1, ant_l=(26, 6, -40), avanti=-1),
        dict(piega=-14, testa=(-10, 20), sangue=1.4, bocca=1, post_l=(50, 8, 90), post_r=(40, 8, 80), avanti=-2, coda=(-40, 0)),
        dict(piega=-22, testa=(10, 0), sangue=0.6, bocca=1, post_l=(76, 12, 122), post_r=(70, 12, 118), ant_l=(8, 6, 0), ant_r=(0, 6, 0),
             avanti=-2, coda=(-30, 0), pozza=0.6),
        dict(piega=-12, testa=(40, 0), post_l=(78, 14, 126), post_r=(74, 14, 124), ant_l=(30, 10, -70), ant_r=(24, 10, -60), avanti=-2,
             coda=(-20, 0), pozza=1.2),
        dict(piega=-2, testa=(60, 0), post_l=(78, 18, 130), post_r=(74, 18, 128), ant_l=(60, 18, 130), ant_r=(54, 18, 128), avanti=-1,
             coda=(-14, 0), pozza=1.8),
        _bestia.steso(testa=(70, 8), ant_l=(70, 34, 146), ant_r=(62, 28, 146), post_l=(60, 34, 134), post_r=(50, 28, 134), cade=14, pozza=2.4,
             coda=(-26, 8), senza_luna=True),
        ] + [_bestia.steso(testa=(80, 12), ant_l=(84, 54, 150), ant_r=(74, 44, 150), post_l=(64, 54, 140), post_r=(54, 44, 140), cade=28,
                  coda=(-34, 12), pozza=p, senza_luna=True) for p in (3.0, 3.4, 3.7, 3.8)], False),
}


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
