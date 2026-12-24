"""La capra lunare (pet, specie `capra_lunare`), a griglia: bianca azzurrina, le corna sono due falci di luna che fanno luce,
una macchia a forma di luna sulla fronte e una campanella d'ottone che suona solo di notte. Da ferma rumina guardando in su; cammina
a saltelli; attacca impennandosi e calando le corna."""
import sys

from . import _bestia
from ..corpo import Quadrupede
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True
CORPO = Quadrupede(lungo=10.0, largo=2.8, zampa=(5.2, 5.2), collo=4.8, piedi_pari=True)
R = {"manto": Rampa("grey", "grey_l", "white"), "manto_scuro": Rampa("slate", "grey", "grey_l"), "piede": Rampa("navy", "slate_d", "slate"), "pancia": Rampa("blue", "cyan", "white"), "luna": Rampa("amber", "yellow", "white"),
     "ottone": Rampa("orange_d", "amber", "yellow"), "nastro": Rampa("navy", "blue_d", "blue"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"w": colore("white"), "g": colore("grey_l"), "s": colore("grey"), "E": colore("ink"), "b": colore("cyan"), "Y": colore("yellow"), "A": colore("amber"), "W": colore("white"), "n": colore("slate_d"), "p": colore("pink")}
TESTA = {
    "down": ["YA.........AY", "WY.........YW", "YYA.......AYY", ".YYA.....AYY.", "..YYA...AYY..", "gg.gwwYwwg.gg", ".gggwYYwwggg.", "...wEwYwEw...", "...wwwwwww...", "...gwwwwwg...", "....gwpwg....", "....sgggs....", ".....sgs....."],
    "up": ["YA.........AY", "WY.........YW", "YYA.......AYY", ".YYA.....AYY.", "..YYA...AYY..", "gg.gwwwwwg.gg", ".gggwwwwwggg.", "...wwwwwww...", "...gwwwwwg...", "....ggggg...."],
    "left": [".....AYYW..", "...AYY..YY.", "..AYY....Y.", "..YY.......", "..wYwgg....", ".wYEwwwgg..", "wwwwwwwg...", "pwwwwwg....", ".gwwggg....", "..sg.......", "..s........"],
}
B = dict(zampa=(2.0, 2.4, 1.0), corpo=(3.8, 4.2), coda="corta", pancia=False, collo=2.3, muso=2, testa_dy=-3)


def _campanella(tela, v, g, posa):
    def f():
        a, b = v.xy(g["spalle"]), v.xy(g["testa"])
        x, y = a[0] * 0.5 + b[0] * 0.5, a[1] * 0.5 + b[1] * 0.5 + 2
        segmento(tela, (x - 2.4, y), (x + 2.4, y), 0.9, 0.9, R["nastro"], "nastro")
        griglia(tela, [".A.", "AYA", "AAA"], {"A": colore("amber"), "Y": colore("yellow")}, int(round(x - 1 + posa.get("suona", 0))), int(round(y + 1)), "campanella")
    return v.prof(g["testa"]) + (1.0 if v.dir != "up" else -4.0), 2.6, f


def _luccichio(tela, v, g, posa):
    """La luce delle corna: due scintille che girano."""
    def f():
        x, y = v.xy(g["testa"])
        for i, (dx, dy) in enumerate(((-9, -9), (8, -11), (0, -15))):
            if (i + int(posa.get("suona", 0) + 1)) % 3 != 0:
                griglia(tela, [".y.", "yWy", ".y."], {"y": colore("yellow"), "W": colore("white")}, int(round(x + dx)), int(round(y + dy)), f"luce{i}", separa=False)
    return 98, 7, f


EXTRA = (_campanella, _luccichio)
ANIM = {
    "idle": _bestia.serie([dict(coda=(50, 0), testa=(-8, 0)), dict(coda=(70, 20), testa=(-16, 0), bob=-0.5, suona=1), dict(coda=(50, 0), testa=(-10, 0), bob=-0.6), dict(coda=(70, -20), testa=(2, 0), ant_l=(34, 2, -70), suona=-1)]),
    "walk": _bestia.andatura("balzi", ampia=30, dietro=34, alza=72, alto=4.2, becco=8, coda=(76, 0), testa=-2),
    "attack": _bestia.serie([dict(piega=-34, testa=(-10, 0), ant_l=(60, 2, -60), ant_r=(70, 2, -70), post_l=(20, 2, 10), post_r=(20, 2, 10), a_terra=False, volo=2, coda=(80, 0), lampo_occhi=True), dict(piega=12, testa=(52, 0), ant_l=(12, 2, 0), ant_r=(18, 2, 0), post_l=(-30, 2, 4), post_r=(-36, 2, 4), avanti=6, coda=(20, 0), suona=1),
                             dict(piega=10, testa=(44, 0), ant_l=(10, 2, 0), ant_r=(14, 2, 0), post_l=(-24, 2, 4), post_r=(-28, 2, 4), avanti=5, coda=(30, 0), suona=-1), dict(piega=2, avanti=2, coda=(50, 0))], ciclo=False),
    "hurt": _bestia.serie([dict(piega=-10, testa=(-22, 0), avanti=-3, sangue=0.6, coda=(0, 0), ant_l=(24, 4, 20), ant_r=(16, 4, 20), suona=1), dict(piega=-4, testa=(-10, 24), avanti=-3, sangue=1.0), dict(avanti=-1)], ciclo=False),
    "death": dict(_bestia.serie([dict(piega=-8, testa=(-20, 0), sangue=0.7), dict(piega=16, testa=(20, 0), ant_l=(44, 6, 104), ant_r=(44, 6, 104), sangue=1.1), dict(piega=6, testa=(30, 0), ant_l=(72, 20, 150), ant_r=(72, 20, 150), post_l=(40, 20, 120), post_r=(40, 20, 120)),
                                 dict(testa=(44, 0), ant_l=(80, 40, 150), ant_r=(72, 36, 150), post_l=(56, 40, 140), post_r=(50, 36, 140), cade=12, volo=3.4), dict(testa=(56, 0), ant_l=(84, 50, 150), ant_r=(76, 44, 150), post_l=(64, 50, 140), post_r=(56, 44, 140), cade=16, volo=3.4, senza_luna=True),
                                 dict(testa=(58, 0), ant_l=(84, 52, 150), ant_r=(76, 46, 150), post_l=(64, 52, 140), post_r=(56, 46, 140), cade=16, volo=3.4, senza_luna=True)], ciclo=False), vista="left"),
}


def disegna(tela, v, g, posa):
    _bestia.disegna(tela, v, g, posa, sys.modules[__name__])
