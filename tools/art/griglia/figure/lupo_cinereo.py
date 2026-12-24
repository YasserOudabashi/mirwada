"""Il lupo cinereo (pet, specie `lupo_cinereo`), a griglia: il compagno di chi fa la guardia. Pelo color cenere con le punte
bruciate, occhi di brace che restano accesi, la coda che perde cenere; al collo ha un pezzo della sciarpa rossa di Enel. Da fermo
sta dritto davanti al padrone e si volta a controllare; cammina al trotto, morde saltando alla spalla."""
import sys

import numpy as np

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True
CORPO = Quadrupede(lungo=12.5, largo=3.2, zampa=(5.6, 5.4), collo=4.0, piedi_pari=True)
R = {"manto": Rampa("slate_d", "slate", "grey"), "manto_scuro": Rampa("navy", "slate_d", "slate"), "piede": Rampa("ink", "navy", "slate_d"), "pancia": Rampa("slate", "grey", "grey_l"),
     "coda": Rampa("slate_d", "slate", "grey"), "punta": Rampa("ink", "brown_dd", "rust"), "sciarpa": Rampa("red_d", "red", "pink"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"g": colore("slate"), "l": colore("grey"), "L": colore("grey_l"), "d": colore("slate_d"), "n": colore("navy"), "E": colore("orange"), "y": colore("yellow"), "K": colore("ink"), "r": colore("rust"), "t": colore("white"), "m": colore("red_d")}
TESTA = {
    "down": ["r.........r", "nr.......rn", "ndg.....gdn", "dggglllgggd", "dglglllglgd", "gyEglllgEyg", "ggKglLlgKgg", ".glLLLLLlg.", "..lLLKLLl..", "...LLKLL...", "....LLL...."],
    "up": ["r.........r", "nr.......rn", "ndg.....gdn", "dgggdddgggd", "dggddddddgd", "gggddddddgg", ".ggdddddgg.", "..gggdggg.."],
    "left": [".....r.....", "....nr.....", "....ndg....", "...gggdd...", "..gyEgggdd.", ".LlgKggggdd", "LLLLlggggd.", "KLLLLlggg..", ".lLLLlgg...", "...ll......"],
}
APERTA = {
    "down": TESTA["down"][:8] + ["..tKmmmKt..", "..LmmmmmL..", "...tLLLt..."],
    "left": TESTA["left"][:6] + ["LLLLlggggd.", "Kt.tmlggg..", "..mmmlgg...", ".LtLtll...."],
}
B = dict(zampa=(2.2, 2.7, 1.2), corpo=(4.0, 5.2), coda="folta", pancia=True, collo=3.0, muso=3, testa_dy=-2)


def _sciarpa(tela, v, g, posa):
    def f():
        a, b = v.xy(g["spalle"] + g["su"] * 2.2), v.xy(g["testa"])
        q = (a[0] * 0.45 + b[0] * 0.55, a[1] * 0.45 + b[1] * 0.55 + (2.2 if v.dir == "down" else 1.4))
        segmento(tela, (q[0] - 3.4, q[1]), (q[0] + 3.4, q[1] + 0.4), 1.6, 1.6, R["sciarpa"], "sciarpa")
        s = {"left": 1, "right": -1}.get(v.dir, 1)
        segmento(tela, (q[0] + 2.4 * s, q[1] + 0.6), (q[0] + 5.6 * s, q[1] + 4.6), 1.3, 0.8, R["sciarpa"], "sciarpa", uniti=("sciarpa",))
    return v.prof(g["testa"]) + (1.4 if v.dir != "up" else 3.0), 2.6, f


def _cenere(tela, v, g, posa):
    """La cenere che la coda perde, e una scintilla."""
    def f():
        x, y = v.xy(g["coda_2"])
        for i, (dx, dy, c) in enumerate(((1, 3, "slate"), (-2, 6, "grey"), (3, 8, "orange"), (-1, 11, "slate"))):
            if (i + int(posa.get("onda", 0))) % 4 < 3:
                griglia(tela, ["c"], {"c": colore(c)}, int(round(x + dx)), int(round(y + dy - 2 * posa.get("onda", 0) % 3)), f"cenere{i}", separa=False)
    return v.prof(g["coda_2"]) + 0.2, 0.6, f


EXTRA = (_sciarpa, _cenere)
_CAR = dict(piega=16, testa=(18, 0), ant_l=(28, 6, 56), ant_r=(28, 6, 56), post_l=(-12, 4, 24), post_r=(-12, 4, 24), coda=(66, 0), avanti=-2, per_vista={"down": {"volo": 3.0}})
ANIM = {
    "idle": _bestia.serie([dict(coda=(12, 0), onda=0), dict(coda=(18, 8), bob=-0.5, testa=(6, 28), onda=1), dict(coda=(12, 0), bob=-0.7, testa=(-6, 0), onda=2), dict(coda=(18, -8), testa=(6, -28), onda=3)]),
    "walk": _bestia.andatura("trotto", ampia=30, dietro=30, alza=62, alto=1.2, becco=5, coda=(26, 0), testa=4),
    "attack": _bestia.serie([dict(_CAR, lampo_occhi=True, bocca=1), dict(piega=-16, testa=(-6, 0), bocca=1, ant_l=(66, 4, 60), ant_r=(56, 4, 66), post_l=(-46, 4, 8), post_r=(-40, 4, 8), avanti=7, volo=5, a_terra=False, coda=(8, 0)),
                             dict(piega=8, testa=(16, 16), avanti=7, ant_l=(34, 4, 14), ant_r=(24, 4, 14), post_l=(-24, 4, 10), post_r=(-30, 4, 10), coda=(30, 0), per_vista={"down": {"avanti": 3}}), dict(avanti=3, piega=3, coda=(18, 0))], ciclo=False),
    "hurt": _bestia.serie([dict(piega=-12, testa=(-26, 0), avanti=-3, bocca=1, sangue=0.6, coda=(-20, 0), ant_l=(26, 6, 30), ant_r=(20, 6, 30)), dict(piega=-6, testa=(-10, 20), avanti=-3, sangue=1.1, coda=(-26, 0)), dict(avanti=-1, coda=(-4, 0))], ciclo=False),
    "death": dict(_bestia.serie([dict(piega=-10, testa=(-24, 0), bocca=1, sangue=0.8), dict(piega=16, testa=(26, 0), ant_l=(44, 6, 104), ant_r=(44, 6, 104), sangue=1.3), dict(piega=6, testa=(40, 0), ant_l=(72, 20, 150), ant_r=(72, 20, 150), post_l=(40, 20, 120), post_r=(40, 20, 120), coda=(-8, 0)),
                                 dict(testa=(56, 8), ant_l=(80, 40, 150), ant_r=(72, 36, 150), post_l=(56, 40, 140), post_r=(50, 36, 140), coda=(-24, 6), cade=16, volo=3.4), dict(testa=(68, 10), ant_l=(84, 50, 150), ant_r=(76, 44, 150), post_l=(64, 50, 140), post_r=(56, 44, 140), coda=(-32, 10), cade=22, volo=3.4, senza_luna=True),
                                 dict(testa=(70, 10), ant_l=(84, 52, 150), ant_r=(76, 46, 150), post_l=(64, 52, 140), post_r=(56, 46, 140), coda=(-34, 12), cade=24, volo=3.4, senza_luna=True)], ciclo=False), vista="left"),
}


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
