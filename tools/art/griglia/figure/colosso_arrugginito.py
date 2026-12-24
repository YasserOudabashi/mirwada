"""Il colosso arrugginito (nemico_base, aspetto colosso_arrugginito), a griglia: armature vuote saldate insieme dai fabbri per
l'ultima difesa; dentro ci dormono i corvi. Largo come una porta, tre elmi diversi sulle spalle al posto della testa, le
saldature rosse di ruggine, una mano fatta di scudi e l'altra di mazze legate; dalle fessure spunta il becco di un corvo.
Cammina a scossoni; prima di caricare abbassa le spalle e raspa come un toro; quando cade si smonta pezzo per pezzo e i corvi
volano via."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=11.0, busto=15.0, spalle=10.5, fianchi=4.2, braccio=8.0, avambraccio=7.5, coscia=5.4, stinco=5.4, piede=3.0, collo=0.5)
R = {"pelle": Rampa("slate_d", "slate", "grey"), "ferro": Rampa("slate_d", "slate", "grey"), "ruggine": Rampa("brown_dd", "rust", "orange_d"),
     "scuro": Rampa("ink", "slate_d", "slate"), "oro": Rampa("brown_d", "orange_d", "amber"), "cuoio": Rampa("ink", "brown_dd", "brown_d"),
     "corvo": Rampa("ink", "navy", "slate_d"), "sangue": Rampa("rust", "orange_d", "amber"), "luce": Rampa("orange", "yellow", "white")}
M = {"K": colore("ink")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=4.0, sciarpa=False, fiale=False, busto="ferro", braccio="ruggine", avambraccio="ferro", gamba="scuro", piede="ruggine", camicia=None,
         larghezza=(8.4, 10.4), spessore=1.9, testa_su=4.0, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="ferro", elsa="ferro", metallo="ferro"))


def _elmo(tela, x, y, tipo, s, nome, acceso):
    r = (R["ferro"], R["ruggine"], R["scuro"])[tipo]
    if s and tipo != 1:
        s *= 0.8
    if tipo == 0:                                      # a pentola
        segmento(tela, (x, y - 3), (x, y + 2.6), 4.2, 4.2, r, nome, tappi=False)
        L.riga(tela, (x - 2.6 + s, y - 0.4), (x + 2.6 + s, y - 0.4), 0.6, "ink", nome)
    elif tipo == 1:                                    # col becco e la cresta
        L.punto(tela, x, y, 3.9, r, nome)
        segmento(tela, (x + s * 2, y + 1), (x + s * 5.4, y + 2.4), 1.6, 0.5, r, nome, uniti=(nome,))
        segmento(tela, (x - 1, y - 4), (x - 3.4, y - 8), 1.3, 0.5, R["scuro"], nome + "c")
        L.riga(tela, (x - 1 + s * 1.5, y - 0.6), (x + 1.8 + s * 1.5, y - 0.6), 0.6, "ink", nome)
    else:                                              # basso, a scodella
        L.punto(tela, x, y, 3.6, r, nome)
        segmento(tela, (x - 4.4, y + 1), (x + 4.4, y + 1), 0.9, 0.9, r, nome, uniti=(nome,))
    if acceso:
        L.lampo(tela, x + s * 1.5, y - 0.4, nome + "l", 0.7)


def _teste(tela, v, g, posa):
    s = L.lato(v)
    c = g["collo"]

    def f():
        su = v.dir == "up"
        ordine = (1, 0, 2)
        for i in ordine:
            dx, dz = ((-8.6, 3.4), (0.0, 7.2), (8.6, 3.0))[i]
            q = v.xy(c + g["destra"] * dx + g["su"] * dz)
            _elmo(tela, q[0], q[1] + (posa.get("trema") or 0) * (-1) ** i, i, s, f"elmo{i}", posa.get("lampo") and not su)
    return (v.prof(c) + 9.0, 3.0, f)


def _pezzi(tela, v, g, posa):
    """Le saldature, i chiodi, il becco del corvo nella fessura del petto, i due pugni diversi."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        a, b = v.xy(g["spalle_c"]), v.xy(g["bacino"])
        w = 8 if not L.lato(v) else 5
        L.riga(tela, (a[0] - w, a[1] + 5), (a[0] + w, a[1] + 7), 0.7, "rust", "salda")
        L.riga(tela, (a[0] + 2, a[1] + 1), (b[0] - 1, b[1]), 0.6, "orange_d", "salda2")
        for i in range(4):
            L.riga(tela, (a[0] - w + 1 + i * (2 * w - 2) / 3, a[1] + 2.5), (a[0] - w + 1 + i * (2 * w - 2) / 3, a[1] + 2.5), 0.6, "grey_l", f"chiodo{i}")
        if v.dir != "up":
            q = v.xy(g["spalle_c"] - g["su"] * 8 + avanti * 7)
            segmento(tela, (q[0] - 2.4, q[1]), (q[0] + 2.4, q[1]), 1.9, 1.9, None, "fessura", colore_fisso=colore("ink"))
            if posa.get("corvo"):
                segmento(tela, q, (q[0] + 4, q[1] + 1.4), 1.2, 0.4, R["pelle"], "beccuccio")
                L.riga(tela, (q[0] - 0.6, q[1] - 0.6), (q[0], q[1] - 0.6), 0.6, "yellow", "occhietto")
    return (v.prof(g["bacino"]) + 2.0, 1.5, f)


def _pugni(tela, v, g, posa):
    def f():
        m, e = v.xy(g["mano_r"]), v.xy(g["gomito_r"])
        for i in (-1, 0, 1):                           # tre mazze legate
            d = np.array([m[0] - e[0], m[1] - e[1]]) / max(np.hypot(m[0] - e[0], m[1] - e[1]), 1e-6)
            n = np.array([-d[1], d[0]])
            q = np.array(m) + n * i * 2.4
            segmento(tela, tuple(q), tuple(q + d * 5 + n * i), 1.1, 1.1, R["cuoio"], f"asta{i}")
            L.punto(tela, *(q + d * 6.5 + n * i * 1.4), 2.6, R["scuro"] if i else R["ferro"], f"mazza{i}")
        m = v.xy(g["mano_l"])                          # e uno scudo per mano
        k = 0.55 if L.lato(v) else 1.0
        segmento(tela, (m[0], m[1] - 2), (m[0], m[1] + 3), 5.6 * k + 1, 4.8 * k + 1, R["ruggine"], "scudo")
        segmento(tela, (m[0], m[1] - 1), (m[0], m[1] + 1), 1.6, 1.6, R["oro"], "scudo", separa=False)
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 1.6, 2.3, f)


def _corvi(tela, v, g, posa):
    k = posa.get("volano") or 0

    def f():
        for i in range(4 if k else 0):
            a = i * 1.7 + 0.4
            q = (v.cx + np.cos(a) * 9 * k + (-1) ** i * 6 * k, v.piedi - 20 - 13 * k - i * 3)
            ap = 3.4 if (i + int(k * 6)) % 2 else 1.4
            for s in (-1, 1):
                segmento(tela, q, (q[0] + s * 4, q[1] - ap), 1.2, 0.4, R["corvo"], f"cv{i}")
            L.punto(tela, q[0], q[1], 1.3, R["corvo"], f"cv{i}", uniti=(f"cv{i}",))
    return (90, 6, f)


def _crepa(tela, v, g, posa):
    return _mosse.crepe(tela, v, g, posa, dove=(0.0, 8.0), s=0.9)


EXTRA = (_teste, _pezzi, _pugni, _corvi, _crepa, _mosse.sassi)
_B = dict(piega=8, gamba_l=(6, 7, 10), gamba_r=(-6, 7, 10), braccio_l=(24, 24, 30), braccio_r=(20, 26, 26), arma=(60, 0))
_TORO = dict(piega=38, braccio_l=(70, 6, 30), braccio_r=(-30, 24, 30), gamba_l=(34, 8, 52), gamba_r=(-20, 9, 30))
ANIM = {
    # respira ferro: gli elmi tremano uno per volta, il corvo si affaccia e torna dentro
    "idle": _mosse.serie(_B, [dict(respiro=r, trema=t, corvo=c) for r, t, c in ((0, 0, 0), (0.5, 0.5, 0), (1.0, 0, 1), (1.2, -0.5, 1), (0.8, 0, 1), (0.3, 0.4, 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.62, 3, 0.7, 7), [dict(piega=12, inclina=5 * np.sin(i * np.pi / 4), trema=0.7 * (-1) ** (i // 2), bob=-0.8 * (i % 4 == 0)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(piega=16, braccio_l=(50, 10, 40), lampo=True, trema=0.6), dict(_TORO, avanti=-1.5, lampo=True, trema=-0.6), dict(_TORO, avanti=-2.5, gamba_r=(-34, 9, 60), lampo=True, sassi=0.4), dict(_TORO, avanti=-3, piega=42, gamba_r=(-20, 9, 34), lampo=True, sassi=0.8)], False),
    "attack": _mosse.serie(_B, [dict(_TORO, avanti=1, gamba_l=(46, 6, 40), gamba_r=(-40, 6, 14)), dict(_TORO, avanti=2, gamba_l=(-36, 6, 16), gamba_r=(44, 6, 44), braccio_l=(86, 2, 6)), dict(_TORO, avanti=3, piega=40, gamba_l=(48, 6, 44), gamba_r=(-40, 6, 14), braccio_l=(92, 0, 0), crepe=0.7), dict(_TORO, avanti=3, piega=36, gamba_l=(44, 7, 44), gamba_r=(-34, 7, 14), braccio_l=(90, 2, 0), crepe=1.0, sassi=0.6),
        dict(piega=22, avanti=2, gamba_l=(26, 7, 34), gamba_r=(-14, 7, 16), crepe=0.6), dict(trema=0.5)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, trema=1.2, braccio_l=(50, 50, 20), braccio_r=(50, 50, 20), sangue=0.9, corvo=1), dict(piega=20, avanti=-3, trema=-1.2, gamba_l=(24, 8, 46), gamba_r=(2, 8, 36), sangue=1.4, volano=0.3), dict(piega=24, avanti=-2.5, trema=0.8, gamba_l=(24, 8, 48), gamba_r=(4, 8, 38), volano=0.6), dict(piega=14, trema=-0.4)], False),
    "death": _mosse.serie(_B, [dict(piega=-10, trema=1.4, braccio_l=(60, 46, 20), braccio_r=(60, 40, 30), sangue=1.2, corvo=1), dict(piega=14, trema=-1.4, gamba_l=(30, 8, 60), gamba_r=(10, 8, 56), sangue=1.6, volano=0.2), dict(piega=26, trema=1.0, gamba_l=(62, 9, 100), gamba_r=(16, 9, 104), volano=0.5), dict(piega=28, trema=-1.0, gamba_l=(62, 9, 104), gamba_r=(20, 9, 108), braccio_l=(40, 20, 50), braccio_r=(40, 20, 50), avanti=-3, volano=0.8),
        dict(crolla=1.15, volano=1.1), dict(crolla=1.4, volano=1.4), dict(crolla=1.7, volano=1.5), dict(crolla=2.0), dict(crolla=2.0), dict(crolla=2.0)], False),
}


def disegna(tela, v, g, posa):
    k = posa.get("crolla") or 0
    if k >= 1:                                         # smontato: un mucchio di piastre coi tre elmi sopra
        q, x, y = k - 1, v.cx, v.piedi - 3
        for i, (dx, dy, r, ramp) in enumerate(((-12, 0, 5, "scuro"), (11, 0, 5, "ferro"), (-4, -3, 6, "ferro"), (5, -4, 5.4, "ruggine"), (-9, -6, 4.4, "ruggine"), (1, -9, 5, "scuro"))):
            segmento(tela, (x + dx * (0.6 + 0.5 * q), y + dy * (1.6 - 0.7 * q)), (x + dx * (0.6 + 0.5 * q) + 4, y + dy * (1.6 - 0.7 * q) + 1), r, r * 0.8, R[ramp], f"p{i}")
        for i, (dx, dy) in enumerate(((-15, -4), (2, -15), (16, -3))):
            _elmo(tela, x + dx * (0.7 + 0.35 * q), y + dy * (1.5 - 0.5 * q) + 2, i, 0, f"elmo{i}", False)
        _corvi(tela, v, g, posa)[2]()
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
