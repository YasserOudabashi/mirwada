"""L'automa custode (nemico_base, aspetto automa_custode), a griglia: costruito per far entrare solo chi conosce la risposta; ha
dimenticato la domanda. Un orologio a pendolo che cammina: cassa di legno scuro coi profili d'ottone, il quadrante bianco per
faccia con le lancette che segnano l'umore, il pendolo che oscilla nel petto dietro il vetro, gambe e braccia di ottone a
pistone. Da fermo ticchetta e gira la testa a scatti in cerca di qualcuno a cui chiedere; per colpire le lancette vanno a
mezzogiorno, si carica come una molla e scatta il pugno a stantuffo. Quando muore la molla gli esce dal petto e le lancette si
fermano."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=10.0, busto=16.0, spalle=7.6, fianchi=3.6, braccio=6.2, avambraccio=6.0, coscia=5.0, stinco=5.0, piede=2.8, collo=0.5)
R = {"pelle": Rampa("orange_d", "amber", "yellow"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "legno": Rampa("ink", "brown_dd", "brown_d"), "quadrante": Rampa("tan", "cream", "white"),
     "vetro": Rampa("ink", "navy", "blue_d"), "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "sangue": Rampa("orange_d", "amber", "yellow"), "luce": Rampa("orange", "yellow", "white")}
M = {"K": colore("ink")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=0.5, sciarpa=False, fiale=False, busto="legno", braccio="ottone", avambraccio="ferro", gamba="ottone", piede="legno", camicia=None, larghezza=(7.0, 7.4), spessore=1.1, testa_su=4.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="ferro", elsa="ferro", metallo="ferro"))


def _quadrante(tela, v, g, posa):
    """La testa: il quadrante con le lancette (`ora` in dodicesimi, `minuti`), la chiavetta per caricarlo dietro."""
    s = L.lato(v)
    c = g["collo"] + g["su"] * 7.0

    def f():
        x, y = v.xy(c)
        x += (posa.get("scatto") or 0) * 1.5
        k = 0.42 if s else 1.0
        L.pezza(tela, [(x - 8 * (0.7 if s else 1), y + 7), (x + 8 * (0.7 if s else 1), y + 7), (x + 7 * (0.7 if s else 1), y - 5), (x, y - 12), (x - 7 * (0.7 if s else 1), y - 5)], R["legno"], "cassa")
        segmento(tela, (x - 8 * (0.7 if s else 1), y + 7), (x + 8 * (0.7 if s else 1), y + 7), 1.0, 1.0, R["ottone"], "profilo")
        L.punto(tela, x, y - 12, 1.7, R["ottone"], "pomo")
        if v.dir == "up":
            a = (posa.get("carica") or 0) * 2 * np.pi
            for e in (-1, 1):
                segmento(tela, (x, y), (x + e * 5 * np.cos(a), y + e * 5 * np.sin(a)), 1.2, 2.0, R["ottone"], "chiavetta", uniti=("chiavetta",))
            return
        qx = x + s * 4.6
        for i in range(6):
            a = i * np.pi / 3
            segmento(tela, (qx, y), (qx + np.cos(a) * 1.8 * k, y + np.sin(a) * 1.8), 4.4 * k + 0.6, 4.4 * k + 0.6, R["quadrante"], "faccia", uniti=("faccia",))
        for i in range(0, 12, 3):
            a = i * np.pi / 6
            L.riga(tela, (qx + np.sin(a) * 5.2 * k, y - np.cos(a) * 5.2), (qx + np.sin(a) * 5.2 * k, y - np.cos(a) * 5.2), 0.6, "brown_d", "faccia")
        for val, l, r in ((posa.get("ora") or 0, 3.2, 0.8), (posa.get("minuti") or 0, 4.8, 0.6)):
            a = val * 2 * np.pi
            L.riga(tela, (qx, y), (qx + np.sin(a) * l * k, y - np.cos(a) * l), r, "red" if posa.get("lampo") else "ink", "faccia")
        L.punto(tela, qx, y, 0.9, R["ottone"], "perno", separa=False)
        if posa.get("lampo"):
            L.lampo(tela, qx, y, "lampo", 1.4)
    return (v.prof(g["collo"]) + 6.0, 3.0, f)


def _petto(tela, v, g, posa):
    """Lo sportello di vetro col pendolo che oscilla (`pendolo` in gradi) e i profili d'ottone; `molla`: gli esce."""
    avanti = np.cross(g["su"], g["destra"])
    s = L.lato(v)

    def f():
        a, b = v.xy(g["collo"] - g["su"] * 3 + avanti * 5), v.xy(g["bacino"] + g["su"] * 1.5 + avanti * 5)
        w = 4.2 if not s else 1.8
        for k in (-1, 1):
            q = 7.0 if not s else 5.0
            a2, b2 = v.xy(g["collo"] - g["su"] * 1.5), v.xy(g["bacino"])
            L.riga(tela, (a2[0] + k * q, a2[1]), (b2[0] + k * q, b2[1]), 0.7, "amber", f"filo{k}")
        if v.dir == "up":
            return
        segmento(tela, a, b, w, w, R["vetro"], "vetro", tappi=False)
        t = np.radians(posa.get("pendolo") or 0)
        z = (a[0] + np.sin(t) * 9 * (1 if not s else 0.4), a[1] + 1 + np.cos(t) * 9)
        L.riga(tela, (a[0], a[1] + 1), z, 0.5, "amber", "pendolo")
        L.punto(tela, z[0], z[1], 1.9, R["ottone"], "pendolo")
        m = posa.get("molla") or 0
        if m:
            for i in range(7):
                q = (b[0] + (s or 0.4) * i * 2.4 * m + ((-1) ** i) * 1.8, b[1] - 5 + (i ** 1.4) * 0.6 * m - 3 * m)
                q2 = (b[0] + (s or 0.4) * (i + 1) * 2.4 * m - ((-1) ** i) * 1.8, b[1] - 5 + ((i + 1) ** 1.4) * 0.6 * m - 3 * m)
                segmento(tela, q, q2, 0.9, 0.9, R["ferro"], "molla", uniti=("molla",))
    return (v.prof(g["bacino"]) + 2.4, 1.5, f)


def _pugni(tela, v, g, posa):
    """I pugni d'ottone quadrati; il destro scatta a stantuffo (`pistone`: quanto si allunga)."""
    def f():
        for lato in "lr":
            m, e = np.array(v.xy(g[f"mano_{lato}"])), np.array(v.xy(g[f"gomito_{lato}"]))
            d = (m - e) / max(np.linalg.norm(m - e), 1e-6)
            k = (posa.get("pistone") or 0) if lato == "r" else 0
            z = m + d * k
            z = np.array([min(max(z[0], 6), tela.w - 7), min(z[1], tela.h - 7)])
            if k > 1:
                segmento(tela, tuple(m), tuple(z), 1.2, 1.2, R["ferro"], f"asta{lato}")
            segmento(tela, tuple(z - d * 1), tuple(z + d * 2), 3.2, 3.2, R["ottone"], f"pugno{lato}", tappi=False)
            L.riga(tela, tuple(z + d * 1.2 + np.array([-d[1], d[0]]) * 2), tuple(z + d * 1.2 - np.array([-d[1], d[0]]) * 2), 0.5, "brown_d", f"pugno{lato}")
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 1.6, 2.3, f)


EXTRA = (_quadrante, _petto, _pugni)
_B = dict(piega=0, gamba_l=(3, 5, 4), gamba_r=(-3, 5, 4), braccio_l=(10, 14, 20), braccio_r=(10, 14, 20), arma=(60, 0), ora=0.83, minuti=0.17)


def _tic(i, n):
    return dict(pendolo=26 * np.sin(i / n * 2 * np.pi), minuti=0.17 + (i // 2) * 0.02, scatto=(0, 0, 1, 1, -1, -1, 0, 0)[i % 8])


ANIM = {
    "idle": _mosse.serie(_B, [dict(_tic(i, 6), braccio_r=(10 + (40 if i in (2, 3) else 0), 14, 20 + (50 if i in (2, 3) else 0))) for i in range(6)], True),
    # cammina a scatti: ogni passo un tic
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.66, 0, 0.9, 5), [dict(_tic(i, 8), scatto=0, inclina=5 * (1 if i < 4 else -1), braccio_l=(26 if i < 4 else -16, 12, 16), braccio_r=(-16 if i < 4 else 26, 12, 16)) for i in range(8)]), True),
    # le lancette corrono a mezzogiorno, si carica come una molla
    "anticipo": _mosse.serie(_B, [dict(ora=0.9, minuti=0.5, pendolo=30, lampo=True, piega=4, braccio_r=(-10, 16, 60)), dict(ora=0.96, minuti=0.8, pendolo=40, lampo=True, piega=10, gira=16, braccio_r=(-34, 16, 90), carica=0.2, gamba_l=(20, 6, 30)), dict(ora=1.0, minuti=1.0, pendolo=50, lampo=True, piega=12, gira=26, braccio_r=(-44, 16, 104), carica=0.4, gamba_l=(26, 6, 38), avanti=-1.5), dict(ora=1.0, minuti=1.0, pendolo=54, lampo=True, piega=13, gira=30, braccio_r=(-48, 16, 110), carica=0.5, gamba_l=(28, 6, 42), avanti=-2)], False),
    "attack": _mosse.serie(_B, [dict(ora=0.0, minuti=0.1, pendolo=-20, piega=14, gira=6, braccio_r=(30, 8, 60), avanti=0, gamba_l=(30, 6, 34), gamba_r=(-18, 6, 8)), dict(ora=0.0, minuti=0.2, pendolo=-50, piega=18, gira=-16, braccio_r=(90, 0, 4), pistone=5, avanti=2, gamba_l=(34, 6, 36), gamba_r=(-26, 6, 6)), dict(ora=0.02, minuti=0.3, pendolo=-60, piega=20, gira=-22, braccio_r=(92, 0, 0), pistone=9, avanti=2.5, gamba_l=(36, 6, 38), gamba_r=(-28, 6, 6)),
        dict(ora=0.02, minuti=0.35, pendolo=-40, piega=18, gira=-20, braccio_r=(90, 0, 2), pistone=7, avanti=2.5, gamba_l=(36, 6, 38), gamba_r=(-28, 6, 6)), dict(ora=0.03, minuti=0.4, pendolo=0, piega=8, gira=-8, braccio_r=(60, 6, 20), pistone=2, avanti=1), dict(pendolo=20)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-10, avanti=-2, ora=0.3, minuti=0.7, pendolo=70, braccio_l=(50, 40, 20), braccio_r=(50, 40, 20), sangue=0.8, scatto=-2), dict(piega=14, avanti=-3, ora=0.6, minuti=0.2, pendolo=-70, gamba_l=(20, 6, 40), gamba_r=(0, 6, 32), sangue=1.3, molla=0.3, scatto=2), dict(piega=12, avanti=-2.5, ora=0.1, minuti=0.9, pendolo=50, gamba_l=(20, 6, 40), gamba_r=(0, 6, 32), molla=0.2, scatto=-1), dict(piega=4, avanti=-1, pendolo=-20)], False),
    "death": _mosse.serie(_B, [dict(piega=-10, ora=0.3, minuti=0.7, pendolo=70, sangue=1.2, molla=0.3, braccio_l=(60, 50, 10), braccio_r=(60, 50, 10)), dict(piega=8, ora=0.7, minuti=0.1, pendolo=-70, sangue=1.4, molla=0.7, scatto=2), dict(piega=16, ora=0.2, minuti=0.5, pendolo=40, molla=0.94, gamba_l=(26, 6, 56), gamba_r=(10, 6, 54), scatto=-2), dict(piega=20, ora=0.9, minuti=0.95, pendolo=-24, molla=1.04, gamba_l=(50, 7, 98), gamba_r=(14, 7, 100)),
        dict(piega=24, ora=0.95, minuti=0.98, pendolo=12, molla=1.11, gamba_l=(50, 7, 100), gamba_r=(14, 7, 102), braccio_l=(16, 10, 16), braccio_r=(16, 10, 16)), *[dict(piega=q, ora=0.97, minuti=0.99, pendolo=w, molla=1.15, gamba_l=(50, 7, 100), gamba_r=(14, 7, 102), braccio_l=(24, 8, 10), braccio_r=(24, 8, 10)) for q, w in ((28, -5), (30, 2), (31, 0), (31, 0), (31, 0))]], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
