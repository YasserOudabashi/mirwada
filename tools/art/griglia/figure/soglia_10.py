"""Chi recitava (personaggio, aspetto soglia_10), a griglia: recito' ogni parte finche' non ne resto' nessuna; adesso guarda lo
spettacolo dalla prima fila, e applaude. Un buffone a rombi rossi e neri col cappello a due punte e i campanelli muti; sotto la
maschera bianca che gli scivola dal viso non c'e' faccia, solo buio. Porta con se' la poltrona di velluto della prima fila. Da
fermo applaude lento, tre colpi, si inchina a se stesso; la maschera scivola e la rimette. Cammina in punta di piedi."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.0, busto=12.0, spalle=5.2, fianchi=2.6, braccio=5.8, avambraccio=5.6, coscia=6.4, stinco=6.6, piede=3.0, collo=1.0)
R = {"pelle": Rampa("grey_l", "white", "white"), "rosso": Rampa("red_d", "red", "pink"), "nero": Rampa("ink", "navy", "slate_d"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "maschera": Rampa("grey", "grey_l", "white"), "velluto": Rampa("brown_dd", "red_d", "red"), "legno": Rampa("brown_d", "orange_d", "amber"), "cuoio": Rampa("ink", "navy", "slate_d"), "sangue": Rampa("ink", "purple_d", "purple")}
M = {"R": colore("red"), "r": colore("red_d"), "p": colore("pink"), "N": colore("navy"), "n": colore("slate_d"), "k": colore("ink"), "y": colore("yellow"), "Y": colore("amber")}
TESTA = {
    "down": ["..............", "...RRRRNNNN...", "..RpRRRNnNNN..", ".RpRRRRNnNNNN.", ".RRRRRRNNNNNN.", ".yYyYyYyYyYyY.", "..kkkkkkkkkk..", "..kkkkkkkkkk..", "..kkkkkkkkkk..", "..kkkkkkkkkk..", "...kkkkkkkk...", "...kkkkkkkk...", "....kkkkkk...."],
    "up": ["..............", "...NNNNRRRR...", "..NnNNNRpRRR..", ".NnNNNNRpRRRR.", ".NNNNNNRRRRRR.", ".yYyYyYyYyYyY.", "..NNNNNRRRRR..", "..NNNNNRRRRR..", "..NNNNNRRRRR..", "...NNNNRRRR...", "....kkkkkk....", "....kkkkkk....", ".............."],
    "left": ["..............", "...RRRRRRNN...", "..RpRRRRRNNN..", ".RpRRRRRRNNNN.", ".RRRRRRRRNNNN.", ".yYyYyYyYyYyY.", "..kkkkkRRNNN..", "..kkkkkRRNNN..", "..kkkkkRRNN...", "..kkkkkRRNN...", "...kkkkRNN....", "...kkkkk......", "....kkk......."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="rosso", braccio="nero", avambraccio="rosso", gamba="nero", piede="rosso", camicia=None, larghezza=(4.4, 5.2), testa_su=4.8, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _rombi(tela, v, g, posa):
    """I rombi del costume, la gamba destra rossa, il collare a punte coi campanelli."""
    s = L.lato(v)

    def f():
        a, b = v.xy(g["collo"]), v.xy(g["bacino"])
        w = 5 if not s else 3.6
        for i in range(3):
            for j in ((-1, 1) if not s else (0,)):
                t = 0.22 + 0.3 * i
                q = (a[0] + (b[0] - a[0]) * t + j * 2.5 + (0 if i % 2 else 0), a[1] + (b[1] - a[1]) * t)
                if (i + (j > 0)) % 2 == 0:
                    L.pezza(tela, [(q[0], q[1] - 2.2), (q[0] + 2, q[1]), (q[0], q[1] + 2.2), (q[0] - 2, q[1])], R["nero"], "busto", separa=False)
        for i in range(5):                             # il collare
            x = a[0] - w - 1 + i * (2 * w + 2) / 4
            z = (x, a[1] + 4.4 - abs(i - 2) * 0.8)
            segmento(tela, (a[0] + (x - a[0]) * 0.6, a[1] - 0.6), z, 1.6, 0.6, R["nero" if i % 2 else "rosso"], f"punta{i}")
            L.punto(tela, z[0], z[1] + 0.8, 0.9, R["oro"], f"punta{i}", separa=False)
    return (v.prof(g["bacino"]) + 3.0, 1.9, f)


def _gamba(tela, v, g, posa):
    def f():
        a, k, c = (v.xy(g[f"{n}_r"]) for n in ("anca", "ginocchio", "caviglia"))
        segmento(tela, a, k, 2.4, 2.1, R["rosso"], "gamba_r", uniti=("gamba_r",))
        segmento(tela, k, c, 2.1, 1.9, R["rosso"], "gamba_r", uniti=("gamba_r",))
    return (v.prof(g["ginocchio_r"]) + 0.35, 0.1, f)


def _corna(tela, v, g, posa):
    """Le due punte del cappello coi campanelli."""
    o = posa.get("tintinna") or 0
    s = L.lato(v)

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 8.4)
        for e in (-1, 1):
            r = "rosso" if (e < 0) == (v.dir != "up") else "nero"
            m = (x + e * (6 if not s else 4) , y - 5)
            z = (x + e * (10.5 if not s else 7.5) + o * e * 0.6, y + 0.5 + o)
            segmento(tela, (x + e * 3, y), m, 3.0, 2.4, R[r], f"corno{e}", uniti=("testa",))
            segmento(tela, m, z, 2.4, 1.0, R[r], f"corno{e}", uniti=(f"corno{e}",))
            L.punto(tela, z[0], z[1] + 1.4, 1.5, R["oro"], f"campanello{e}")
    return (v.prof(g["testa"]) + 1.8, 3.2, f)


def _maschera(tela, v, g, posa):
    """La maschera bianca sul vuoto (`scivola` 0..1)."""
    k = posa.get("scivola") or 0
    s = L.lato(v)

    def f():
        if v.dir == "up":
            return
        x, y = v.xy(g["testa"] + g["su"] * 3.0)
        x, y = x + s * 3.4 + (2.4 * k if not s else s * 1.6 * k), y + 5 * k
        w = 4.6 if not s else 2.6
        a = 0.35 * k
        Q = lambda p, q: (x + p * np.cos(a) - q * np.sin(a), y + p * np.sin(a) + q * np.cos(a))
        L.pezza(tela, [Q(-w, -4.6), Q(w, -4.6), Q(w * 0.95, 1), Q(w * 0.4, 5), Q(-w * 0.4, 5), Q(-w * 0.95, 1)], R["maschera"], "maschera")
        for e in ((-1, 1) if not s else (0.3 * s,)):
            L.riga(tela, Q(e * 2.2 - 0.9, -1), Q(e * 2.2, -1.9), 0.7, "ink", "maschera")
            L.riga(tela, Q(e * 2.2, -1.9), Q(e * 2.2 + 0.9, -1), 0.7, "ink", "maschera")
        L.riga(tela, Q(-1.8 if not s else -0.6, 1.8), Q(0, 3), 0.6, "red_d", "maschera")
        L.riga(tela, Q(0, 3), Q(1.8 if not s else 0.8, 1.8), 0.6, "red_d", "maschera")
        L.riga(tela, Q(2.2 if not s else 0.4, 0), Q(2.2 if not s else 0.4, 1.4), 0.45, "blue", "maschera")
    return (v.prof(g["testa"]) + 2.4, 3.4, f)


def _poltrona(tela, v, g, posa):
    s = L.lato(v)

    def f():
        x, y = v.cx + (0 if not s else -s * 8), v.piedi - 1
        w = 10.5 if not s else 5.0
        segmento(tela, (x, y - 13), (x, y - 25), w - 1.5, w - 2.5, R["velluto"], "schienale")
        L.riga(tela, (x - w * 0.5, y - 33), (x + w * 0.5, y - 33), 0.8, "amber", "schienale")
        L.pezza(tela, [(x - w, y - 11), (x + w, y - 11), (x + w, y - 3), (x - w, y - 3)], R["velluto"], "seduta")
        for e in (-1, 1):
            segmento(tela, (x + e * w, y - 15), (x + e * w, y - 5), 2.2, 2.0, R["velluto"], f"bracciolo{e}")
            L.punto(tela, x + e * w, y - 15.5, 1.8, R["legno"], f"voluta{e}")
            segmento(tela, (x + e * (w - 1), y - 2), (x + e * w, y + 0.6), 1.2, 0.9, R["legno"], f"piede{e}")
    return ((-14 if v.dir != "up" else 10), -4 if v.dir != "up" else 5, f) if not posa.get("va") else (-99, -9, lambda: None)


EXTRA = (_poltrona, _gamba, _rombi, _corna, _maschera)
_B = dict(piega=3, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(54, 6, 54), braccio_r=(54, 6, 54), arma=(60, 0))
_BATTE = dict(braccio_l=(58, -22, 40), braccio_r=(58, -22, 40), tintinna=1.0)
ANIM = {
    "idle": _mosse.serie(_B, [dict(braccio_l=(54, 16, 40), braccio_r=(54, 16, 40)), dict(_BATTE), dict(braccio_l=(54, 16, 40), braccio_r=(54, 16, 40), respiro=0.4), dict(_BATTE, respiro=0.4), dict(piega=22, scivola=0.8, braccio_l=(40, 30, 20), braccio_r=(50, -20, 90), tintinna=1.6, testa_off=(0, 0.8, -0.8)), dict(piega=6, scivola=0.3, braccio_r=(76, -6, 104), tintinna=0.4)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.9, 0, 1.4, 3), [dict(va=1, piega=8, bob=1.6 * abs(np.sin(i * np.pi / 4)), braccio_l=(60, 30, 60), braccio_r=(60, 30, 60), tintinna=1.4 * np.sin(i * np.pi / 2), scivola=0.2 * (i in (3, 4))) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
