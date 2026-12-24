"""Il ladro di tempo (nemico_base, aspetto ladro_di_tempo), a griglia: ruba i minuti che gli altri buttano, e con te si sente
ricco. Un ometto lungo e secco in frac grigio a coda di rondine, il cilindro pieno d'orologi, un naso a becco e il monocolo; dal
panciotto gli pendono dieci orologi da taschino, e tiene in mano una clessidra. Da fermo ne tira fuori uno, lo scuote,
se lo porta all'orecchio; per colpire capovolge la clessidra e ti soffia addosso i secondi, una lama di sabbia d'oro. Quando muore
il tempo che ha rubato gli torna tutto insieme: invecchia in un attimo e resta un mucchietto di sabbia col cilindro sopra."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=14.0, busto=11.0, spalle=4.8, fianchi=2.2, braccio=6.0, avambraccio=6.0, coscia=7.0, stinco=7.0, piede=2.8, collo=1.4)
R = {"pelle": Rampa("tan", "cream", "white"), "frac": Rampa("navy", "slate_d", "slate"), "panciotto": Rampa("purple_d", "purple", "pink"), "righe": Rampa("slate_d", "slate", "grey"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "bianco": Rampa("grey_l", "white", "white"),
     "sabbia": Rampa("orange_d", "amber", "yellow"), "vetro": Rampa("blue", "cyan", "white"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "sangue": Rampa("orange_d", "amber", "yellow"), "luce": Rampa("orange", "yellow", "white")}
M = {"N": colore("slate_d"), "n": colore("navy"), "o": colore("amber"), "O": colore("yellow"), "S": colore("cream"), "s": colore("tan"), "K": colore("ink"), "E": colore("cyan"), "G": colore("grey_l"), "w": colore("white")}
TESTA = {
    "down": ["...NNNNNNNN...", "...NNNwNNNN...", "...NNwKwNNN...", "...NNNwNNNN...", "...oooooooo...", ".NNNNNNNNNNNN.", "..GSSSSSSSSG..", "..GSKSSoOoSG..", "...SKSSoEoS...", "...SSsSoOoS...", "...SSssSSSS...", "....SKKKKS....", ".....SSSS....."],
    "up": ["...NNNNNNNN...", "...NNNNNNNN...", "...NNNNNNNN...", "...NNNNNNNN...", "...oooooooo...", ".NNNNNNNNNNNN.", "..GGGGGGGGGG..", "..GGGGGGGGGG..", "...GGGGGGGG...", "...GGGGGGGG...", "...SSSSSSSS...", "....SSSSSS....", ".....SSSS....."],
    "left": ["....NNNNNNNN..", "....NwNNNNNN..", "....wKwNNNNN..", "....NwNNNNNN..", "....oooooooo..", "..NNNNNNNNNNN.", "....SSSSSGGG..", "....oOoSSGGG..", "..SSoEoSSGG...", "sSSSoOoSSG....", "ss..SSSSS.....", "....KKKSS.....", ".....SSS......"],
}
S = dict(P.S, falde=1.0, sciarpa=False, fiale=False, busto="frac", braccio="frac", avambraccio="frac", gamba="righe", piede="cuoio", camicia=None, larghezza=(3.6, 4.6), spessore=0.86,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _orologi(tela, v, g, posa):
    """Il panciotto con le catenelle e gli orologi che dondolano (`dondola`); le code del frac."""
    avanti = np.cross(g["su"], g["destra"])
    o = posa.get("dondola") or 0

    def f():
        for k in (-1, 1):
            a = g["bacino"] + g["destra"] * k * 2.6 - avanti * 2.4
            b = a - np.array([0, 0, 11.0]) - avanti * (3 + o)
            segmento(tela, v.xy(a), v.xy(b), 2.4, 0.8, R["frac"], f"coda{k}")
        if v.dir != "up":
            a, b = v.xy(g["collo"] - g["su"] * 2 + avanti * 3.2), v.xy(g["bacino"] + avanti * 3.4)
            segmento(tela, a, b, 2.2, 2.8, R["panciotto"], "panciotto")
            L.riga(tela, (a[0], a[1] + 1), (b[0], b[1]), 0.4, "purple_d", "panciotto")
            for i in range(5):
                t = i / 4
                q = v.xy(g["bacino"] + g["destra"] * (t - 0.5) * 9 + avanti * 4 + g["su"] * (2 - 1.5 * np.sin(t * np.pi)))
                z = (q[0] + o * (0.6 + 0.4 * (i % 2)), q[1] + 4 + i % 2 * 2)
                L.riga(tela, q, z, 0.35, "amber", f"catena{i}", separa=False)
                L.punto(tela, z[0], z[1] + 1, 1.7, R["oro"], f"orologio{i}")
                L.riga(tela, (z[0], z[1] + 1), (z[0], z[1] + 1), 0.7, "white", f"orologio{i}")
    return (v.prof(g["bacino"]) + (3.0 if v.dir != "up" else 2.0), 1.6, f)


def _clessidra(tela, v, g, posa):
    """La clessidra nella destra (`capovolta` 0..1) e la lama di sabbia che ne esce (`sabbia` 0..1); l'orologio nella sinistra."""
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]

    def f():
        x, y = v.xy(g["mano_r"])
        y -= 1
        a = (posa.get("capovolta") or 0) * np.pi
        d = (np.sin(a), -np.cos(a))
        for k in (-1, 1):
            z = (x + d[0] * 5 * k, y + d[1] * 5 * k)
            n = (-d[1], d[0])
            L.pezza(tela, [(x, y), (z[0] + n[0] * 3.6, z[1] + n[1] * 3.6), (z[0] - n[0] * 3.6, z[1] - n[1] * 3.6)], R["vetro"] if k > 0 else R["sabbia"], f"cono{k}")
            segmento(tela, (z[0] + n[0] * 4, z[1] + n[1] * 4), (z[0] - n[0] * 4, z[1] - n[1] * 4), 0.9, 0.9, R["oro"], f"base{k}")
        t = posa.get("sabbia") or 0
        if t:                                          # la lama d'oro: una mezzaluna di granelli
            for i in range(16):
                b = (i / 15 - 0.5) * 1.9
                r = 6 + 17 * t
                q = (x + u[0] * r * np.cos(b) - u[1] * r * np.sin(b) * 0.9, y + 3 + u[1] * r * np.cos(b) * 0.8 + u[0] * r * np.sin(b) * 0.9)
                q = (min(max(q[0], 4), tela.w - 5), min(max(q[1], 4), tela.h - 5))
                L.punto(tela, q[0], q[1], 1.9 * (1 - abs(b) * 0.45) * (1.1 - 0.4 * t), R["sabbia"], "lama", uniti=("lama",))
        if posa.get("ascolta"):
            m = v.xy(g["mano_l"])
            L.punto(tela, m[0], m[1] - 1, 2.6, R["oro"], "ascolta")
            L.riga(tela, (m[0] - 0.6, m[1] - 1), (m[0] + 0.6, m[1] - 1), 1.1, "white", "ascolta")
    return (v.prof(g["mano_r"]) + 2.4, 2.5, f)


EXTRA = (_orologi, _clessidra)
_B = dict(piega=6, gamba_l=(4, 4, 6), gamba_r=(-6, 4, 10), braccio_l=(16, 20, 30), braccio_r=(34, 24, 60), arma=(60, 0))
_ORECCHIO = dict(braccio_l=(66, 10, 104), ascolta=1, testa_off=(-0.6, 0, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(dondola=0), dict(dondola=1.2, braccio_l=(40, 16, 60), ascolta=1), dict(_ORECCHIO, dondola=0.6), dict(_ORECCHIO, dondola=-0.6, inclina=-4), dict(_ORECCHIO, dondola=-1.2, inclina=-4), dict(dondola=-0.5, braccio_l=(36, 16, 50), ascolta=1)], True),
    # cammina in punta di piedi, a passi lunghi
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.95, 4, 1.5, 3), [dict(piega=16, dondola=1.8 * np.sin(i * np.pi / 4), bob=1.2 * abs(np.sin(i * np.pi / 4)), braccio_l=(50, 14, 80), braccio_r=(50, 14, 80)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(braccio_r=(70, 20, 60), lampo=True, dondola=0.6), dict(braccio_r=(100, 20, 60), capovolta=0.35, piega=0, lampo=True, dondola=1), dict(braccio_r=(120, 20, 56), capovolta=0.75, piega=-5, lampo=True, dondola=1.6, avanti=-1, gamba_l=(18, 5, 24)), dict(braccio_r=(126, 20, 54), capovolta=1.0, piega=-7, lampo=True, dondola=1.8, avanti=-1.5, gamba_l=(20, 5, 28))], False),
    "attack": _mosse.serie(_B, [dict(braccio_r=(110, 6, 10), capovolta=1.0, piega=10, sabbia=0.1, avanti=0.5, gamba_l=(26, 5, 26), gamba_r=(-20, 5, 10)), dict(braccio_r=(86, 0, 6), capovolta=1.0, piega=20, sabbia=0.45, avanti=1, dondola=-1.6, gamba_l=(32, 5, 30), gamba_r=(-28, 5, 10)), dict(braccio_r=(80, -4, 8), capovolta=1.0, piega=22, sabbia=0.85, avanti=1, dondola=-2, gamba_l=(34, 5, 32), gamba_r=(-30, 5, 10)),
        dict(braccio_r=(78, -4, 10), capovolta=1.0, piega=20, avanti=1, dondola=-1, gamba_l=(32, 5, 30), gamba_r=(-28, 5, 10)), dict(braccio_r=(56, 10, 40), capovolta=0.5, piega=12, dondola=0.6), dict(dondola=0.8)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_l=(60, 44, 20), braccio_r=(60, 44, 20), sangue=0.9, dondola=-2.4), dict(piega=18, avanti=-3, gamba_l=(22, 5, 44), gamba_r=(0, 5, 36), sangue=1.4, dondola=2.4, capovolta=0.4), dict(piega=16, avanti=-2.5, gamba_l=(22, 5, 44), gamba_r=(0, 5, 36), dondola=-1.2), dict(piega=10, avanti=-1)], False),
    # il tempo gli torna addosso tutto insieme
    "death": _mosse.serie(_B, [dict(piega=-8, sangue=1.3, braccio_l=(60, 44, 20), braccio_r=(60, 44, 20), dondola=-2.4), dict(piega=16, sangue=1.5, gamba_l=(24, 5, 48), gamba_r=(4, 5, 42), dondola=2.4, capovolta=0.5), dict(piega=34, gamba_l=(26, 5, 56), gamba_r=(6, 5, 50), capovolta=1.0, braccio_l=(30, 6, 60), braccio_r=(40, 6, 60)), dict(piega=48, gamba_l=(36, 5, 80), gamba_r=(8, 5, 76), capovolta=1.0, braccio_l=(30, 6, 60), braccio_r=(40, 6, 60)),
        dict(polvere=1.1), dict(polvere=1.35), dict(polvere=1.6), dict(polvere=1.85), dict(polvere=2.0), dict(polvere=2.0)], False),
}


def disegna(tela, v, g, posa):
    k = (posa.get("polvere") or 0) - 1
    if k >= 0:                                         # il mucchietto di sabbia col cilindro
        x, y = v.cx, v.piedi
        h = 24 * (1 - k) + 9
        L.pezza(tela, [(x - 13 - 5 * k, y), (x + 13 + 5 * k, y), (x + 5, y - h * 0.62), (x + 1, y - h), (x - 4, y - h * 0.7)], R["sabbia"], "mucchio")
        for i in range(7):
            q = (x - 15 + i * 5, y - 2 - (i * 5 % 7))
            L.riga(tela, q, q, 0.7, "yellow" if i % 2 else "orange_d", f"grano{i}")
        cy = y - h - 1
        segmento(tela, (x - 6, cy + 1), (x + 6, cy), 1.3, 1.3, R["frac"], "tesa")
        segmento(tela, (x, cy - 1), (x + 1, cy - 8), 4.0, 4.2, R["frac"], "cil", tappi=False)
        L.riga(tela, (x - 3.6, cy - 2), (x + 4, cy - 2.4), 0.8, "amber", "cil")
        for i in range(3):
            q = (x - 14 + i * 14, y - 1)
            L.punto(tela, q[0], q[1], 1.9, R["oro"], f"or{i}")
            L.riga(tela, q, q, 0.8, "white", f"or{i}")
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
