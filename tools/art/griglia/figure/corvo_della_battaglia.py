"""Il corvo della battaglia (nemico_base, aspetto corvo_della_battaglia), a griglia: ha mangiato tanti soldati da ricordarne gli
ordini. Un corvo grosso come un cane, nero coi riflessi blu, un elmetto ammaccato da fante calato sugli occhi e una medaglia
al petto. Vola a scatti come se marciasse; sull'attenti si impenna ad ali spalancate, grida l'ordine e piomba di becco.
Quando cade perde le penne, e l'elmetto gli rotola via."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"penne": Rampa("ink", "navy", "slate_d"), "ala": Rampa("ink", "navy", "blue_d"), "becco": Rampa("slate_d", "slate", "grey"),
     "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "oro": Rampa("orange_d", "amber", "yellow"), "nastro": Rampa("red_d", "red", "red"),
     "zampe": Rampa("brown_dd", "slate_d", "slate"), "sangue": Rampa("red_d", "red_d", "red")}
_P = dict(ala=0.0, su=0.0, x=0.0, picchia=0.0, becco=0, lampo=False, a_terra=0.0, elmo=0, penne=0, sangue=0.0, testa=0.0)


def _ala(tela, x, y, s, a, ap, nome, dietro=False):
    """Un'ala aperta: `a` l'angolo (1 su, -1 giu'), `ap` quanto e' larga."""
    r = R["penne"] if dietro else R["ala"]
    d = np.radians(a * 58)
    g = (x + s * 9 * ap * np.cos(d), y - 9 * np.sin(d))
    p = (g[0] + s * 11 * ap * np.cos(d * 0.7 - 0.2), g[1] - 11 * np.sin(d * 0.7 - 0.2))
    segmento(tela, (x, y), g, 3.0, 2.4, r, nome)
    segmento(tela, g, p, 2.4, 1.2, r, nome, uniti=(nome,))
    for i in range(6):                                 # le remiganti
        t = i / 5
        b = (g[0] + (p[0] - g[0]) * t, g[1] + (p[1] - g[1]) * t) if i > 1 else (x + (g[0] - x) * (0.4 + 0.5 * i), y + (g[1] - y) * (0.4 + 0.5 * i))
        l = 7.5 + 2 * np.sin(t * 3)
        segmento(tela, b, (b[0] + s * 2.4 * t, b[1] + l * (0.75 + 0.25 * np.cos(d))), 1.5, 0.6, r, nome, uniti=(nome,))


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s, cx, y = L.lato(v), v.cx + p["x"] * (L.lato(v) or 0), v.piedi - 17 - p["su"]
    if v.dir == "down":
        y += p["x"] * 0.6
    if v.dir == "up":
        y -= p["x"] * 0.6
    if p["a_terra"]:                                   # steso su un fianco, un'ala aperta
        y0 = v.piedi - 4
        segmento(tela, (cx - 8, y0), (cx + 7, y0 + 1), 4.4, 5.4, R["penne"], "corpo")
        segmento(tela, (cx - 2, y0), (cx - 14, y0 - 6 + 5 * p["a_terra"]), 3.0, 1.2, R["ala"], "ala")
        for i in range(4):
            segmento(tela, (cx - 5 - i * 3, y0 - 2), (cx - 7 - i * 3.4, y0 + 5), 1.4, 0.6, R["ala"], "ala", uniti=("ala",))
        L.punto(tela, cx + 11, y0, 3.8, R["penne"], "testa")
        segmento(tela, (cx + 13, y0 + 1), (cx + 19, y0 + 3), 1.8, 0.6, R["becco"], "becco")
        L.riga(tela, (cx + 11, y0 - 1), (cx + 12.4, y0), 0.5, "grey", "occhio")
        for dx in (-3, 0):
            segmento(tela, (cx + dx, y0 - 4), (cx + dx + 2, y0 - 9), 0.7, 0.6, R["zampe"], f"z{dx}")
        ex = cx + 15 + 5 * p["a_terra"]
        L.punto(tela, ex, y0 - 5 + 6 * p["a_terra"], 3.2, R["ferro"], "elmo")
    else:
        inc = p["picchia"]                             # 0 orizzontale, 1 in picchiata
        if s:
            u = np.array([s * np.cos(inc * 1.0), np.sin(inc * 1.0)])
            n = np.array([-u[1] * s, u[0] * s])
            A = lambda a, b: tuple(np.array([cx, y]) + u * a + n * b)
            _ala(tela, *A(1, -2), -s * 0.35, p["ala"], 0.9, "ala2", True)
            for i in range(3):
                segmento(tela, A(-7, 0), A(-15, 1 + (i - 1) * 2.6), 2.0, 0.9, R["penne"], f"coda{i}")
            segmento(tela, A(-7, 0), A(6, 0), 4.6, 5.6, R["penne"], "corpo")
            segmento(tela, A(6, -1), A(10, -4 + p["testa"]), 4.4, 4.0, R["penne"], "testa", uniti=("corpo",))
            q = A(13, -3.5 + p["testa"])
            segmento(tela, q, tuple(np.array(q) + u * 7 + n * (1.5 - 1.5 * p["becco"])), 2.0, 0.6, R["becco"], "becco")
            if p["becco"]:
                segmento(tela, tuple(np.array(q) + n * 1.5), tuple(np.array(q) + u * 6 + n * 4.5), 1.3, 0.5, R["becco"], "becco2")
            o = A(11.5, -5 + p["testa"])
            for k in (0, 1):
                z = A(1 + k * 3, 5)
                segmento(tela, z, (z[0] + s * (1 + 3 * inc), z[1] + 4), 0.8, 0.7, R["zampe"], f"zampa{k}")
                for e in (-1, 1):
                    segmento(tela, (z[0] + s * (1 + 3 * inc), z[1] + 4), (z[0] + s * (1 + 3 * inc) + e * 2.0, z[1] + 6), 0.6, 0.4, R["zampe"], f"zampa{k}", uniti=(f"zampa{k}",))
            c = A(5, 4.4)
            L.punto(tela, c[0], c[1] + 2.4, 1.4, R["oro"], "medaglia")
            segmento(tela, c, (c[0], c[1] + 1), 0.8, 0.8, R["nastro"], "medaglia", uniti=("medaglia",))
            if not p["elmo"]:
                e0, e1 = A(8, -7.6 + p["testa"]), A(11, -8.6 + p["testa"])
                segmento(tela, e0, e1, 3.4, 3.2, R["ferro"], "elmo")
                segmento(tela, A(5.4, -5.6 + p["testa"]), A(15, -6.6 + p["testa"]), 0.9, 0.9, R["ferro"], "elmo", uniti=("elmo",))
            L.riga(tela, o, (o[0] + s, o[1] + 0.4), 0.8, "red", "occhio")
            _ala(tela, *A(0, -1.5), -s * 0.75, p["ala"], 1.0, "ala1")
            if p["lampo"]:
                L.lampo(tela, *o)
        else:
            su = v.dir == "up"
            for k in (-1, 1):
                _ala(tela, cx + k * 4, y - 1, k, p["ala"], 1.0, f"ala{k}", dietro=su)
            for k in (-1, 0, 1):
                segmento(tela, (cx + k * 1.5, y + 4), (cx + k * 3.4, y + (12 if su else 9)), 1.8, 0.8, R["penne"], f"coda{k}")
            segmento(tela, (cx, y - 2), (cx, y + 4 - 2 * inc), 5.6, 4.6, R["penne"], "corpo")
            hy = y - 7 + (6 * inc if not su else -2 * inc) + p["testa"]
            if not su:
                for k in (-1, 1):
                    segmento(tela, (cx + k * 2.4, y + 7), (cx + k * 2.6, y + 11), 0.8, 0.7, R["zampe"], f"zampa{k}")
                    for e in (-1, 0, 1):
                        segmento(tela, (cx + k * 2.6, y + 11), (cx + k * 2.6 + e * 1.8, y + 13), 0.6, 0.4, R["zampe"], f"zampa{k}", uniti=(f"zampa{k}",))
                L.punto(tela, cx + 2.4, y + 3.2, 1.4, R["oro"], "medaglia")
            L.punto(tela, cx, hy, 4.6, R["penne"], "testa", uniti=("corpo",))
            if not su:
                segmento(tela, (cx, hy + 1), (cx, hy + 6 + 2 * inc), 2.0, 0.6, R["becco"], "becco")
                if p["becco"]:
                    segmento(tela, (cx, hy + 4), (cx, hy + 6), 1.3, 1.1, None, "gola", separa=False, colore_fisso=R["nastro"].toni[0])
                for k in (-1, 1):
                    L.riga(tela, (cx + k * 2.6, hy), (cx + k * 2.6, hy + 0.4), 0.8, "red", f"occhio{k}")
            if not p["elmo"]:
                segmento(tela, (cx - 1, hy - 4), (cx + 1, hy - 4.4), 4.0, 3.8, R["ferro"], "elmo")
                segmento(tela, (cx - 5.6, hy - 1.8), (cx + 5.6, hy - 2.2), 0.9, 0.9, R["ferro"], "elmo", uniti=("elmo",))
            if p["lampo"] and not su:
                for k in (-1, 1):
                    L.lampo(tela, cx + k * 2.6, hy, f"lampo{k}", 0.7)
    if p["penne"]:                                     # le penne che gli volano via
        for i in range(5):
            a = i * 1.3 + p["penne"]
            q = (v.cx + np.cos(a) * (9 + 4 * p["penne"]), v.piedi - 22 + 7 * p["penne"] + np.sin(a * 2) * 5)
            segmento(tela, q, (q[0] + 3, q[1] + 1.6), 1.0, 0.4, R["ala"], f"penna{i}")
    L.gocce(tela, cx, y, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    # batte le ali a scatti e gira la testa come una sentinella
    "idle": _mosse.serie(_B, [dict(ala=a, su=s, testa=t) for a, s, t in ((1, 0, 0), (0.1, 1.5, 0), (-0.8, 2.5, -0.6), (0.6, 1.5, -1), (0.0, 1, 0.6), (-0.9, 2, 0))], True),
    "walk": _mosse.serie(_B, [dict(ala=a, su=s, picchia=0.16) for a, s in ((1, 0), (0.4, 1), (-0.5, 2.6), (-1, 3), (1, 1), (0.3, 1.6), (-0.6, 2.8), (-0.9, 2.2))], True),
    # sull'attenti: ali spalancate in alto, il grido
    "anticipo": _mosse.serie(_B, [dict(ala=0.8, su=3, picchia=-0.25, lampo=True), dict(ala=1.25, su=7, picchia=-0.5, becco=1, lampo=True, x=-2), dict(ala=1.35, su=9, picchia=-0.6, becco=1, lampo=True, x=-3), dict(ala=1.4, su=10, picchia=-0.65, becco=1, lampo=True, x=-3.5)], False),
    "attack": _mosse.serie(_B, [dict(ala=1.2, su=8, picchia=0.5, x=0, becco=1), dict(ala=0.9, su=3, picchia=0.95, x=5, becco=1), dict(ala=0.5, su=-3, picchia=1.0, x=9), dict(ala=0.2, su=-4, picchia=0.9, x=10), dict(ala=-0.7, su=0, picchia=0.3, x=6), dict(ala=0.8, su=1, x=2)], False),
    "stagger": _mosse.serie(_B, [dict(ala=-0.2, su=-1, picchia=-0.5, x=-3, sangue=0.8, penne=0.4, becco=1), dict(ala=1.0, su=-4, picchia=-0.8, x=-5, sangue=1.3, penne=0.9), dict(ala=-0.6, su=-4, picchia=-0.4, x=-5, penne=1.4), dict(ala=0.6, su=-1, x=-2)], False),
    "death": _mosse.serie(_B, [dict(ala=1.2, su=0, picchia=-0.7, x=-3, sangue=1.0, becco=1, penne=0.3), dict(ala=0.6, su=-3, picchia=0.6, x=-3, sangue=1.4, penne=0.8), dict(ala=1.3, su=-7, picchia=1.0, x=-2, penne=1.3), dict(ala=1.4, su=-8, picchia=1.0, x=-1, penne=1.8), dict(a_terra=0.2, penne=2.2), dict(a_terra=0.6, penne=2.6), dict(a_terra=0.8), dict(a_terra=1.0), dict(a_terra=1.0), dict(a_terra=1.0)], False),
}
