"""Il brigante (nemico_base, aspetto brigante), a griglia: gente che la nebbia ha lasciato senza casa; non tutti i nemici di
Mirwada sono mostri. Un contadino col cappuccio di lana, la coperta sulle spalle al posto del mantello e il fagotto legato al
bastone; per scudo tiene la porta di casa sua, col numero ancora sopra, e per arma la roncola. La chiave gli pende al collo.
Da fermo guarda la chiave e la rimette dentro; per colpire si copre con la porta, poi esce di lato e cala la roncola. Quando
cade si siede contro la sua porta, e tiene la chiave in mano."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=12.0, busto=12.0, spalle=5.6, fianchi=2.8, braccio=5.8, avambraccio=5.6, coscia=6.0, stinco=6.0, piede=2.6, collo=0.9)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "camicia": Rampa("brown_d", "brown", "tan"), "coperta": Rampa("red_d", "rust", "orange"), "righe": Rampa("tan", "cream", "white"), "braghe": Rampa("slate_d", "slate", "grey"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "porta": Rampa("blue_d", "slate", "grey"),
     "lama": Rampa("slate", "grey_l", "white", riflesso="white"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "fagotto": Rampa("grey", "cream", "white"), "sangue": Rampa("red_d", "red_d", "red"), "luce": Rampa("orange", "yellow", "white")}
M = {"L": colore("slate"), "l": colore("slate_d"), "g": colore("grey"), "S": colore("skin_l"), "s": colore("skin_m"), "d": colore("rust"), "K": colore("ink"), "W": colore("white"), "B": colore("brown_d"), "b": colore("brown")}
TESTA = {
    "down": ["....LLLLLL....", "..LLgLLLLLLL..", ".LLgLLLLLLLLL.", ".LLLLllllLLLL.", ".LLlSSSSSSlLL.", ".LlSBBSSBBSlL.", ".LlSWKSSKWSlL.", ".LlSSSssSSSlL.", "..lBBBBBBBBl..", "..lbBBKKBBbl..", "...lBBBBBBl...", "....bBBBBb...."],
    "up": ["....LLLLLL....", "..LLgLLLLLLL..", ".LLgLLLLLLLLL.", ".LLLLLLLLLLLL.", ".LLLLLLLLLLLL.", ".LLLLLLLLLLLL.", ".LLLLLLLLLLLL.", ".lLLLLLLLLLLl.", "..lLLLLLLLLl..", "...lLLLLLLl...", "....llllll....", ".............."],
    "left": ["....LLLLLL....", "...LgLLLLLLL..", "..LgLLLLLLLLL.", "..LLLLLLLLLLL.", "..lSSSlLLLLLL.", "..BBSSSlLLLLL.", "..WKSSSlLLLLL.", ".SSSSSSlLLLL..", "..BBBBBBlLLl..", "..KBBBBblLl...", "..BBBBBb......", "...bBBb......."],
}
S = dict(P.S, falde=2.0, sciarpa=False, fiale=False, busto="camicia", braccio="camicia", avambraccio="pelle", gamba="braghe", piede="cuoio", camicia=None, larghezza=(4.8, 5.2),
         arma=dict(manico=8.0, guardia=0, lama=0, spessa=(1.0, 1.0), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _porta(tela, v, g, posa):
    """La porta di casa sul braccio sinistro: pannelli, il numero di ottone, la buca per il gatto (`alza` 0..1 la mette davanti)."""
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]

    def f():
        m = v.xy(g["mano_l"])
        k = posa.get("alza") or 0
        w = (3.0 + 1.2 * k) if s else 6.4
        x, y = m[0] + u[0] * (2 + 2 * k), m[1] - 2 + (1 if not s else 0)
        x, y = min(max(x, w + 3), tela.w - w - 4), min(y, v.piedi - 12)
        t = np.radians((posa.get("inclina_porta") or 0) * (1 if u[0] >= 0 else -1))
        Q = lambda a, b: (x + a * np.cos(t) - b * np.sin(t), y + a * np.sin(t) + b * np.cos(t))
        L.pezza(tela, [Q(-w, 12), Q(w, 12), Q(w, -11), Q(-w, -11)], R["porta"], "porta")
        for h in (-6, 4.5):
            a, b = Q(-w * 0.55, h - 3), Q(w * 0.55, h + 3)
            for z0, z1 in ((Q(-w * 0.55, h - 3), Q(w * 0.55, h - 3)), (Q(-w * 0.55, h - 3), Q(-w * 0.55, h + 3))):
                L.riga(tela, z0, z1, 0.45, "blue_d", "porta")
            L.riga(tela, Q(w * 0.55, h - 3), Q(w * 0.55, h + 3), 0.45, "grey_l", "porta")
        q = Q(0, -6)
        L.riga(tela, (q[0] - (0.8 if not s else 0), q[1] - 1), (q[0], q[1] + 1), 0.6, "yellow", "numero")
        q = Q(w * 0.6, 0)
        L.punto(tela, q[0], q[1], 1.1, R["ottone"], "pomolo")
    return (v.prof(g["mano_l"]) + (3.5 if v.dir != "up" else -3.0), 2.4, f)


def _roncola(tela, v, g, posa):
    """La lama a uncino in cima al manico."""
    def f():
        d = g["arma_dir"] if "arma_dir" in g else None
        a = np.array(v.xy(g["mano_r"]))
        pp, tt = np.array(v.xy(g["arma_pomo"])), None
        w = (a - pp)
        n = np.linalg.norm(w)
        w = w / n if n > 0.5 else np.array([0, -1.0])
        q = np.array([-w[1], w[0]]) * (1 if v.dir in ("right", "up") else -1)
        z = a + w * 9
        pti = [z - w * 1, z + w * 4 + q * 0.5, z + w * 8 + q * 4.5, z + w * 6 + q * 8.5, z + w * 5.4 + q * 5, z + w * 2 + q * 2.8]
        pti = [(min(max(x, 3), tela.w - 4), min(max(y, 3), tela.h - 4)) for x, y in pti]
        segmento(tela, tuple(a), tuple(z), 1.0, 1.0, R["cuoio"], "asta")
        L.pezza(tela, pti, R["lama"], "roncola", luce=0.5)
    return (v.prof(g["mano_r"]) + 1.0, 2.2, f)


def _addosso(tela, v, g, posa):
    """La coperta a righe sulle spalle, il fagotto sulla schiena, la chiave (al collo, o in mano: `chiave`)."""
    avanti = np.cross(g["su"], g["destra"])
    s = L.lato(v)

    def f():
        a, b = g["spalle_c"] - avanti * 2.6, g["bacino"] - avanti * 5 - np.array([0, 0, 1.0])
        q = v.xy(g["spalle_c"] - avanti * 5 - g["su"] * 1 + g["destra"] * (3 if not s else 0))
        L.punto(tela, q[0] + (1 if not s else 0), q[1], 4.6, R["fagotto"], "fagotto")
        L.riga(tela, (q[0] - 1.4, q[1] - 4), (q[0] + 2, q[1] - 5.4), 0.9, "cream", "nodo")
        segmento(tela, v.xy(a), v.xy(b), 5.0 if not s else 3.6, 5.6 if not s else 4.0, R["coperta"], "coperta")
        for t in (0.4, 0.75):
            m = v.xy(a * (1 - t) + b * t)
            L.riga(tela, (m[0] - (4.6 if not s else 3), m[1]), (m[0] + (4.6 if not s else 3), m[1]), 0.7, "cream", "coperta")
    return (v.prof(g["spalle_c"]) - (3.4 if v.dir != "up" else -4.0), 1.3, f)


def _chiave(tela, v, g, posa):
    avanti = np.cross(g["su"], g["destra"])

    def f():
        segmento(tela, v.xy(g["spalle_c"] + g["destra"] * 4.6 - g["su"] * 1 + avanti * 1.5), v.xy(g["spalle_c"] - g["destra"] * 4.6 - g["su"] * 1 + avanti * 1.5), 2.3, 2.3, R["coperta"], "scialle")
        if v.dir == "up":
            return
        k = posa.get("chiave") or 0
        p = np.array(v.xy(g["collo"] - g["su"] * 5 + avanti * 4))
        if k:
            m = np.array(v.xy(g["mano_r"])) + np.array([0, -3.0])
            p = p * (1 - k) + m * k
        L.punto(tela, p[0], p[1], 1.6, R["ottone"], "chiave")
        L.riga(tela, (p[0], p[1]), (p[0], p[1]), 0.5, "ink", "chiave")
        segmento(tela, (p[0], p[1] + 1.4), (p[0], p[1] + 5), 0.7, 0.7, R["ottone"], "chiave", uniti=("chiave",))
        L.riga(tela, (p[0], p[1] + 4.6), (p[0] + 1.4, p[1] + 4.6), 0.6, "amber", "chiave")
    return (v.prof(g["collo"]) + (3.2 if not posa.get("chiave") else 9.0), 1.6, f)


EXTRA = (_addosso, _chiave, _porta, _roncola)
_B = dict(piega=8, gamba_l=(6, 5, 8), gamba_r=(-5, 5, 8), braccio_l=(30, 26, 50), braccio_r=(16, 20, 30), arma=(40, 20), presa=2.0)
_COPERTO = dict(alza=1, braccio_l=(66, -10, 50), braccio_r=(-20, 30, 70), arma=(110, 40), piega=20, gamba_l=(26, 5, 40), gamba_r=(-14, 5, 34))
ANIM = {
    # tira fuori la chiave, la guarda, la rimette dentro
    "idle": _mosse.serie(_B, [dict(respiro=r, chiave=c, braccio_r=b, testa=(0, t), arma=a) for r, c, b, t, a in ((0, 0, (16, 20, 30), 0, (40, 20)), (0.4, 0.6, (40, 6, 80), 0, (20, 60)), (0.7, 1, (56, -8, 96), 14, (10, 70)), (0.7, 1, (56, -8, 96), 14, (10, 70)), (0.4, 0.5, (40, 6, 80), 0, (20, 60)), (0, 0, (18, 18, 34), 0, (36, 24)))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.85, 4, 0.7, 4), [dict(piega=13, braccio_l=(34, 24, 54), braccio_r=(16 - 22 * np.cos(i * np.pi / 4), 18, 34), arma=(44, 20)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(alza=0.5, braccio_l=(50, 6, 50), lampo=True, piega=12), dict(_COPERTO, lampo=True), dict(_COPERTO, lampo=True, gira=20, braccio_r=(-34, 30, 90), avanti=-0.5), dict(_COPERTO, lampo=True, gira=28, braccio_r=(-40, 30, 96), avanti=-1, piega=22)], False),
    "attack": _mosse.serie(_B, [dict(alza=0.6, braccio_l=(40, 40, 40), braccio_r=(120, 24, 40), arma=(110, 10), piega=6, avanti=1, gamba_l=(26, 5, 24), gamba_r=(-18, 5, 8)), dict(braccio_l=(10, 44, 40), braccio_r=(100, 6, 10), arma=(30, 0), piega=20, gira=-14, avanti=2, gamba_l=(34, 5, 32), gamba_r=(-26, 5, 8)), dict(braccio_l=(0, 44, 40), braccio_r=(64, -6, 10), arma=(-24, -20), piega=28, gira=-26, avanti=2, gamba_l=(36, 5, 36), gamba_r=(-28, 5, 8)),
        dict(braccio_l=(0, 44, 40), braccio_r=(56, -8, 12), arma=(-30, -24), piega=28, gira=-28, avanti=2, gamba_l=(36, 5, 36), gamba_r=(-28, 5, 8)), dict(braccio_r=(34, 10, 30), arma=(10, 10), piega=16, gira=-10, avanti=1), dict()], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_l=(50, 50, 30), braccio_r=(50, 44, 20), sangue=0.9, inclina_porta=20), dict(piega=20, avanti=-3, gamba_l=(22, 5, 44), gamba_r=(0, 5, 36), sangue=1.4, alza=0.6, inclina_porta=10), dict(piega=18, avanti=-2.5, gamba_l=(22, 5, 44), gamba_r=(0, 5, 36), alza=0.6), dict(piega=12, avanti=-1)], False),
    # si siede contro la sua porta, con la chiave in mano
    "death": _mosse.serie(_B, [dict(piega=-8, sangue=1.3, braccio_l=(50, 50, 30), braccio_r=(50, 44, 20), inclina_porta=20), dict(piega=16, sangue=1.5, gamba_l=(24, 5, 50), gamba_r=(6, 5, 44), alza=0.5), dict(seduto=0.2), dict(seduto=0.5), dict(seduto=0.8), dict(seduto=1.0), dict(seduto=1.2), dict(seduto=1.4), dict(seduto=1.5), dict(seduto=1.5)], False),
}


def _seduto(tela, v, k):
    """Seduto a terra con la schiena alla porta; `k` 0..1 scivola giu', oltre 1 alza la chiave e la testa cala."""
    x, y = v.cx, v.piedi - 1
    q = min(k, 1.0)
    L.pezza(tela, [(x - 3, y + 1), (x + 12, y + 1), (x + 13, y - 27), (x - 2, y - 28)], R["porta"], "porta")
    for h in (-20, -9):
        for a, b, c in (((1, h - 3), (9, h - 3), "blue_d"), ((1, h - 3), (1, h + 4), "blue_d"), ((9, h - 3), (9, h + 4), "grey_l")):
            L.riga(tela, (x + a[0], y + a[1]), (x + b[0], y + b[1]), 0.5, c, "porta")
    L.riga(tela, (x + 5, y - 25), (x + 5, y - 22.6), 0.7, "yellow", "numero")
    L.punto(tela, x + 10.6, y - 14, 1.1, R["ottone"], "pomolo")
    bx, by = x + 1 - 3 * (1 - q), y - 4 - 7 * (1 - q)
    segmento(tela, (bx, by), (bx + 1, by - 9), 4.8, 4.6, R["camicia"], "busto")
    segmento(tela, (bx - 4, by - 8), (bx + 5, by - 9), 2.3, 2.3, R["coperta"], "scialle")
    for i, (dx, r) in enumerate(((-9, 5.5), (-6, 2))):  # le gambe: una stesa, una piegata
        m = (bx - 5, by - r * q) if i == 0 else (bx - 7, by + 1)
        segmento(tela, (bx - 1, by), m, 2.4, 2.1, R["braghe"], f"gamba{i}")
        z = (bx - 9 - 5 * i, y - 1)
        segmento(tela, m, z, 2.1, 1.8, R["braghe"], f"gamba{i}", uniti=(f"gamba{i}",))
        segmento(tela, z, (z[0] - 2, z[1] - 1.6), 1.8, 1.5, R["cuoio"], f"piede{i}")
    t = max(0.0, k - 1) * 2                            # la testa cala
    hx, hy = bx - 1 - 2 * t, by - 14 + 3 * t
    L.punto(tela, hx + 0.6, hy, 5.2, Rampa("slate_d", "slate", "grey"), "cappuccio")
    L.punto(tela, hx - 2, hy + 1, 3.2, R["pelle"], "viso")
    segmento(tela, (hx - 3.6, hy + 3.4), (hx - 0.6, hy + 4), 1.6, 1.6, R["cuoio"], "barba")
    L.riga(tela, (hx - 3.8, hy + 0.6), (hx - 2.8, hy + 0.8), 0.5, "ink", "viso")
    m = (bx - 8, by - 5 + 2 * t)                       # la mano con la chiave
    segmento(tela, (bx - 2, by - 7), m, 1.7, 1.5, R["camicia"], "braccio")
    L.punto(tela, m[0] - 1, m[1], 1.7, R["pelle"], "mano")
    L.punto(tela, m[0] - 2, m[1] - 4, 1.7, R["ottone"], "chiave")
    segmento(tela, (m[0] - 2, m[1] - 3), (m[0] - 2, m[1] + 0.6), 0.7, 0.7, R["ottone"], "chiave", uniti=("chiave",))
    L.riga(tela, (x + 14, y), (x + 20, y - 1), 0.9, "brown_d", "asta")
    L.pezza(tela, [(x + 19, y + 1), (x + 24, y - 1), (x + 25, y - 6), (x + 21, y - 3)], R["lama"], "roncola")


def disegna(tela, v, g, posa):
    if posa.get("seduto"):
        _seduto(tela, v, posa["seduto"])
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
