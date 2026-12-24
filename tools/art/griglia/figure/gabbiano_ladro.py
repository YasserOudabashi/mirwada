"""Il gabbiano ladro (nemico_base, aspetto gabbiano_ladro), a griglia: ruba quello che luccica e lo porta in mare aperto, a
qualcuno che ringrazia con una campana. Un gabbiano reale coi piedi arancioni, una mascherina nera di piume sugli occhi, un
sacchetto di rete da pesca al collo pieno di monete e un anello infilato alla zampa. Da fermo plana sul posto e guarda di
lato, facendo finta di niente; quando vede luccicare qualcosa gli si accende l'occhio, chiude le ali e si tuffa di becco. Muore
a zampe all'aria, il sacchetto si rompe e le monete rotolano; una campanella resta sua."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"bianco": Rampa("grey_l", "white", "white"), "ala": Rampa("slate", "grey", "grey_l"), "punta": Rampa("ink", "navy", "slate_d"), "becco": Rampa("orange_d", "amber", "yellow"), "zampe": Rampa("rust", "orange", "amber"), "rete": Rampa("brown_d", "brown", "tan"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "sangue": Rampa("grey", "grey_l", "white")}
_P = dict(ala=0.0, su=0.0, x=0.0, picchia=0.0, becco=0.0, lampo=False, sguardo=0.0, chiuse=0.0, a_terra=0.0, monete=0.0, sangue=0.0, zampe=0.0, bottino=0)


def _ala(tela, x, y, k, a, largo, nome):
    """L'ala lunga e stretta dei gabbiani, a gomito, con la punta nera."""
    d = np.radians(a * 50)
    g = (x + k * 10 * largo * np.cos(d), y - 10 * np.sin(d) - 1.5)
    d2 = np.radians(a * 28 - 16)
    p = (g[0] + k * 13 * largo * np.cos(d2), g[1] - 13 * np.sin(d2))
    L.pezza(tela, [(x, y - 2), g, p, (g[0] + k * 6 * largo, g[1] + 5), (x + k * 4, y + 5)], R["ala"], nome)
    m = (g[0] + (p[0] - g[0]) * 0.55, g[1] + (p[1] - g[1]) * 0.55)
    segmento(tela, m, p, 2.0, 0.7, R["punta"], nome, uniti=(nome,))
    segmento(tela, (x, y - 2), g, 1.1, 1.0, R["bianco"], nome, uniti=(nome,))
    segmento(tela, g, m, 1.0, 0.8, R["bianco"], nome, uniti=(nome,))


def _moneta(tela, x, y, nome):
    L.punto(tela, x, y, 1.7, R["oro"], nome)
    L.riga(tela, (x, y - 0.4), (x, y + 0.4), 0.4, "orange_d", nome)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y = v.cx + p["x"] * u[0], v.piedi - 18 - p["su"] + p["x"] * u[1] * 0.6
    if p["a_terra"]:                                   # a zampe all'aria, il sacchetto rotto
        y0, k = v.piedi - 4, p["a_terra"]
        L.pezza(tela, [(cx - 4, y0 - 2), (cx - 21, y0 + 1), (cx - 16, y0 + 4), (cx + 2, y0 + 4)], R["ala"], "ala1")
        segmento(tela, (cx - 14, y0 + 2), (cx - 21, y0 + 1.5), 1.6, 0.7, R["punta"], "ala1", uniti=("ala1",))
        segmento(tela, (cx - 6, y0), (cx + 6, y0), 4.6, 5.0, R["bianco"], "corpo")
        for e in (0, 1):
            z = (cx - 3 + e * 5, y0 - 11 + 2 * (e == int(k * 4) % 2))
            segmento(tela, (cx - 2 + e * 3, y0 - 4), z, 0.8, 0.7, R["zampe"], f"z{e}")
            segmento(tela, (z[0] - 1.6, z[1]), (z[0] + 1.8, z[1] - 1), 0.9, 1.1, R["zampe"], f"z{e}", uniti=(f"z{e}",))
        L.punto(tela, cx + 11, y0 + 1, 3.6, R["bianco"], "testa")
        segmento(tela, (cx + 14, y0 + 2), (cx + 19, y0 + 3), 1.4, 0.6, R["becco"], "becco")
        L.riga(tela, (cx + 10, y0), (cx + 13, y0 + 0.6), 1.2, "ink", "maschera")
        L.riga(tela, (cx + 11.4, y0), (cx + 11.6, y0 + 0.6), 0.5, "white", "maschera")
        for i in range(5):
            q = (cx + 4 + (i * 4 - 14) * k, y0 + 4 - 5 * np.sin(min(k, 1) * 3.14) * (i % 2 + 0.5))
            _moneta(tela, q[0], q[1], f"m{i}")
        segmento(tela, (cx + 1, y0 + 2), (cx + 1, y0 + 3), 1.0, 2.0, R["oro"], "campana")
        return
    inc = p["picchia"]
    ch = p["chiuse"]
    if s:
        uu = np.array([s * np.cos(inc), np.sin(inc)])
        n = np.array([-uu[1] * s, uu[0] * s])
        A = lambda a, b: tuple(np.array([cx, y]) + uu * a + n * b)
        if ch < 0.5:
            _ala(tela, *A(1, -2), -s * 0.4, p["ala"], 0.9, "ala2")
        L.pezza(tela, [A(-6, -2), A(-15, -3), A(-14, 1.5), A(-6, 3)], R["bianco"], "coda")
        segmento(tela, A(-7, 0), A(5, 0), 3.8, 4.8, R["bianco"], "corpo", uniti=("coda",))
        for k in (0, 1):
            z = A(-3 + k * 3 - 4 * inc, 5)
            f = (z[0] - s * 3 * (1 - p["zampe"]) * (0.5 + inc), z[1] + 3 + 2 * p["zampe"])
            segmento(tela, z, f, 0.8, 0.7, R["zampe"], f"zampa{k}")
            segmento(tela, f, (f[0] + s * 2.4, f[1] + 0.4), 0.7, 0.9, R["zampe"], f"zampa{k}", uniti=(f"zampa{k}",))
        L.punto(tela, *A(9, -4), 3.9, R["bianco"], "testa", uniti=("corpo",))
        t = A(9 - 1.4 * p["sguardo"], -4)
        b0, b1 = A(12, -3.4), A(18.5, -2.4)
        segmento(tela, b0, b1, 1.7, 0.9, R["becco"], "becco")
        L.punto(tela, *A(18.4, -1.6), 0.8, R["becco"], "becco", uniti=("becco",))
        if p["becco"]:
            segmento(tela, A(12, -1.8), A(17, 0.4 + 1.6 * p["becco"]), 1.1, 0.6, R["becco"], "becco2")
        if p["bottino"]:
            _moneta(tela, *A(19, -0.4), "bottino")
        L.riga(tela, A(7, -4.6), A(12, -4.4), 1.4, "ink", "maschera")
        o = A(10.4 - 1.4 * p["sguardo"], -4.6)
        L.riga(tela, o, o, 0.6, "yellow", "occhio")
        c = A(5, 5)
        segmento(tela, (c[0], c[1] - 1), (c[0], c[1] + 3), 1.4, 2.8, R["rete"], "sacco")
        L.riga(tela, (c[0] - 1, c[1] + 3), (c[0] - 1, c[1] + 3), 0.8, "yellow", "sacco")
        L.riga(tela, (c[0] + 1.2, c[1] + 2), (c[0] + 1.2, c[1] + 2), 0.7, "amber", "sacco")
        if ch < 0.5:
            _ala(tela, *A(0, -1.5), -s * 0.8, p["ala"], 1.0, "ala1")
        else:                                          # le ali chiuse lungo il corpo
            segmento(tela, A(4, -2), A(-12, -4), 3.0, 1.2, R["ala"], "ala1")
            segmento(tela, A(-8, -3.4), A(-15, -4.4), 1.6, 0.6, R["punta"], "ala1", uniti=("ala1",))
        if p["lampo"]:
            L.lampo(tela, *o)
    else:
        su = v.dir == "up"
        for k in (-1, 1):
            if ch < 0.5:
                _ala(tela, cx + k * 3, y - 1, k, p["ala"], 1.0, f"ala{k}")
            else:
                segmento(tela, (cx + k * 4.4, y - 3), (cx + k * 3, y + 9), 2.4, 0.9, R["ala"], f"ala{k}")
        L.pezza(tela, [(cx - 2, y + 3), (cx + 2, y + 3), (cx + 4, y + 10 - (0 if su else 3)), (cx - 4, y + 10 - (0 if su else 3))], R["bianco"], "coda")
        for k in (-1, 1):
            if not su:
                f = (cx + k * 2.6, y + 9 + 2 * p["zampe"])
                segmento(tela, (cx + k * 2, y + 5), f, 0.8, 0.7, R["zampe"], f"zampa{k}")
                segmento(tela, (f[0] - 1.4, f[1] + 0.6), (f[0] + 1.4, f[1] + 0.6), 0.8, 0.8, R["zampe"], f"zampa{k}", uniti=(f"zampa{k}",))
        segmento(tela, (cx, y - 2), (cx, y + 4 - 2 * inc), 4.8, 4.0, R["bianco"], "corpo", uniti=("coda",))
        hy = y - 6 + (7 * inc if not su else -2 * inc)
        if not su:
            segmento(tela, (cx, y + 1 + 3 * inc), (cx, y + 4 + 3 * inc), 1.6, 2.8, R["rete"], "sacco")
            L.riga(tela, (cx - 1, y + 4 + 3 * inc), (cx - 1, y + 4 + 3 * inc), 0.8, "yellow", "sacco")
        L.punto(tela, cx, hy, 4.1, R["bianco"], "testa", uniti=("corpo",))
        if not su:
            L.riga(tela, (cx - 3, hy - 0.6), (cx + 3, hy - 0.6), 1.3, "ink", "maschera")
            for k in (-1, 1):
                q = (cx + k * 1.8 + p["sguardo"] * 1.0, hy - 0.6)
                L.riga(tela, q, q, 0.6, "yellow", f"occhio{k}")
                if p["lampo"]:
                    L.lampo(tela, q[0], q[1], f"lampo{k}", 0.75)
            segmento(tela, (cx, hy + 1.6), (cx, hy + 5 + 1.5 * inc), 1.6, 0.8, R["becco"], "becco")
            if p["becco"]:
                L.riga(tela, (cx, hy + 3.4), (cx, hy + 4.4), 0.8, "red_d", "becco")
            if p["bottino"]:
                _moneta(tela, cx, hy + 7, "bottino")
    for i in range(4 if p["monete"] else 0):           # le monete che gli cadono
        q = (cx - 9 + i * 6, y + 7 + 9 * p["monete"] - 3 * (i % 2))
        if q[1] < tela.h - 4:
            _moneta(tela, q[0], q[1], f"moneta{i}")
    L.gocce(tela, cx, y, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    # plana sul posto e fa finta di niente
    "idle": _mosse.serie(_B, [dict(ala=a, su=q, sguardo=w, zampe=z) for a, q, w, z in ((0.35, 0, 0, 0), (0.45, 1, -1, 0), (0.3, 1.8, -1, 0.5), (0.4, 1.6, 1, 1), (0.5, 0.8, 1, 0.5), (0.2, 0.3, 0, 0))], True),
    "walk": _mosse.serie(_B, [dict(ala=a, su=q, picchia=0.1) for a, q in ((1, 0), (0.5, 1), (-0.3, 2.6), (-0.8, 3.4), (0.2, 2.6), (0.5, 2.2), (0.45, 1.6), (0.7, 0.8))], True),
    "anticipo": _mosse.serie(_B, [dict(ala=0.6, su=3, sguardo=0.6, lampo=True), dict(ala=1.1, su=7, picchia=-0.3, becco=1, lampo=True, zampe=1), dict(ala=1.35, su=10, picchia=-0.2, becco=1, lampo=True, x=-2, zampe=1), dict(ala=1.4, su=11, picchia=0.3, becco=0.6, lampo=True, x=-3)], False),
    # chiude le ali e si tuffa; risale con la moneta nel becco
    "attack": _mosse.serie(_B, [dict(chiuse=1, su=8, picchia=0.8, x=0), dict(chiuse=1, su=1, picchia=1.05, x=5), dict(chiuse=1, su=-5, picchia=1.1, x=8, becco=1), dict(chiuse=1, su=-6, picchia=0.9, x=8, bottino=1), dict(ala=-0.8, su=-1, picchia=-0.1, x=5, bottino=1), dict(ala=0.8, su=2, picchia=-0.1, x=1, bottino=1)], False),
    "stagger": _mosse.serie(_B, [dict(ala=-0.4, su=-1, picchia=-0.5, x=-3, becco=1, sangue=0.9, monete=0.2), dict(ala=1.2, su=-3, picchia=-0.7, x=-5, becco=1, sangue=1.4, monete=0.7, zampe=1), dict(ala=-0.6, su=-3, picchia=-0.3, x=-4, monete=1.2, zampe=1), dict(ala=0.6, su=-1, x=-2)], False),
    "death": _mosse.serie(_B, [dict(ala=1.2, su=0, picchia=-0.6, becco=1, sangue=1.2, monete=0.3), dict(ala=-0.6, su=-2, picchia=-1.0, becco=1, sangue=1.6, monete=0.8, zampe=1), dict(ala=1.3, su=-6, picchia=-1.2, becco=1, monete=1.3, zampe=1), dict(a_terra=0.1), dict(a_terra=0.3), dict(a_terra=0.5), dict(a_terra=0.7), dict(a_terra=0.85), dict(a_terra=1.0), dict(a_terra=1.0)], False),
}
