"""Il pipistrello cieco (nemico_base, aspetto pipistrello_cieco), a griglia: vola dove sente battere un cuore, perche' nelle
catacombe e' un rumore raro. Un pipistrello rosso-bruno dalle orecchie enormi e gli occhi cuciti; sul petto il pelo bianco fa
una macchia a forma di cuore che batte insieme al tuo. Da fermo gira un orecchio per volta; prima di colpire le ali si
chiudono, il cuore si accende e parte un cerchio di suono; poi si butta coi denti. Quando muore si avvolge nelle sue ali come
in un lenzuolo, e il cuore da' un ultimo colpo."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"pelo": Rampa("brown_dd", "brown_d", "brown"), "ala": Rampa("ink", "purple_d", "red_d"), "dito": Rampa("brown_dd", "brown_d", "brown"), "orecchio": Rampa("brown_d", "rust", "skin_m"), "cuore": Rampa("red_d", "red", "pink"), "bianco": Rampa("grey_l", "white", "white"), "suono": Rampa("grey", "grey_l", "white"), "sangue": Rampa("red_d", "red_d", "red")}
_P = dict(ala=0.0, su=0.0, x=0.0, picchia=0.0, bocca=0.0, batte=0.0, lampo=False, orecchi=(0, 0), chiuse=0.0, suono=0.0, a_terra=0.0, sangue=0.0)


def _ala(tela, x, y, k, a, chiusa, largo, nome):
    """Un'ala di pelle: tre dita e la membrana a festoni; `a` 1 su, -1 giu'."""
    w = 21 * largo * (1 - 0.72 * chiusa)
    d = np.radians(a * 46)
    gom = (x + k * w * 0.42 * np.cos(d * 0.6), y - 8 * np.sin(d) - 3)
    dita = []
    for i, (l, q) in enumerate(((1.0, 0.0), (0.82, 0.55), (0.52, 0.95))):
        b = d - q * (0.9 + 0.2 * a)
        dita.append((x + k * w * l * max(np.cos(b * 0.8), 0.2), y - w * 0.62 * l * np.sin(b) + 3 * i * (1 + chiusa)))
    orlo = [(x, y - 2), gom, dita[0]]
    for i in range(2):                                 # i festoni fra un dito e l'altro
        m = ((dita[i][0] + dita[i + 1][0]) / 2 - k * 1.5, (dita[i][1] + dita[i + 1][1]) / 2 - 1.6)
        orlo += [m, dita[i + 1]]
    orlo += [(x + k * 2, y + 6)]
    L.pezza(tela, orlo, R["ala"], nome)
    for z in dita:
        segmento(tela, gom, z, 0.8, 0.5, R["dito"], nome, uniti=(nome,))
    segmento(tela, (x, y - 1), gom, 1.4, 1.0, R["dito"], nome, uniti=(nome,))
    segmento(tela, gom, (gom[0] + k * 0.5, gom[1] - 2.4), 0.7, 0.3, R["bianco"], nome + "u")


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y = v.cx + p["x"] * u[0], v.piedi - 19 - p["su"] + p["x"] * u[1] * 0.6
    if p["a_terra"]:                                   # avvolto nelle sue ali come in un lenzuolo
        y0, k = v.piedi - 3, p["a_terra"]
        L.pezza(tela, [(cx - 13, y0 + 2), (cx - 9, y0 - 5), (cx + 2, y0 - 7), (cx + 11, y0 - 4), (cx + 14, y0 + 1), (cx + 4, y0 + 3)], R["ala"], "lenzuolo")
        for a, b in (((-9, -4), (3, 2)), ((-1, -6), (8, 1)), ((5, -5), (12, 0))):
            L.riga(tela, (cx + a[0], y0 + a[1]), (cx + b[0], y0 + b[1]), 0.6, "brown", "lenzuolo")
        L.punto(tela, cx - 12, y0 - 1, 3.4, R["pelo"], "testa")
        for e in (0, 1):
            segmento(tela, (cx - 13 + e * 2, y0 - 3), (cx - 19 + e * 6, y0 - 9 + 3 * k), 2.0, 0.6, R["orecchio"], f"or{e}")
        L.riga(tela, (cx - 14, y0 - 1), (cx - 12.4, y0 - 0.6), 0.5, "ink", "testa")
        if p["batte"]:
            r = 1.1 + 1.0 * p["batte"]
            for e in (-1, 1):
                L.punto(tela, cx + 1 + e * r * 0.7, y0 - 3, r, R["cuore"], "cuore", uniti=("cuore",))
            segmento(tela, (cx + 1, y0 - 2.4), (cx + 1, y0 - 2 + r * 1.6), r, 0.4, R["cuore"], "cuore", uniti=("cuore",))
        return
    inc = p["picchia"]
    tx, ty = cx + u[0] * (4 + 3 * inc), y - 6 + (4 * inc if s else (5 * inc if v.dir == "down" else 0))
    ali = ((-1, 1) if not s else (u[0] * -1,))
    if s:                                              # di profilo: l'ala lontana dietro
        _ala(tela, cx + u[0] * 1, y - 1, -u[0] * 1, p["ala"] * 0.9 + 0.15, p["chiuse"], 0.62, "ala2")
    else:
        for k in ali:
            _ala(tela, cx + k * 3, y - 1, k, p["ala"], p["chiuse"], 1.0, f"ala{k}")
    for k in (-1, 1):                                  # zampine coi ganci
        q = (cx + k * (2.4 if not s else 1) - u[0] * 4 * (0.5 + inc), y + 8 - 2 * inc)
        segmento(tela, (cx + k * (2 if not s else 1) - u[0] * 2, y + 5), q, 0.9, 0.7, R["dito"], f"zampa{k}")
    segmento(tela, (tx, ty + 3), (cx - u[0] * 2 * (1 + inc), y + 5 - 3 * inc), 4.2, 3.4, R["pelo"], "corpo")
    if v.dir != "up":                                  # il cuore bianco che batte
        c = (cx + u[0] * 2, y + 1.6)
        r = 1.3 + 0.8 * p["batte"]
        ramp = R["cuore"] if p["batte"] > 0.45 else R["bianco"]
        for e in (-1, 1):
            L.punto(tela, c[0] + e * r * (0.75 if not s else 0.4), c[1], r, ramp, "cuore", uniti=("cuore",), separa=False)
        segmento(tela, (c[0], c[1] + 0.5), (c[0], c[1] + r * 1.7), r, 0.4, ramp, "cuore", uniti=("cuore",), separa=False)
    L.punto(tela, tx, ty, 4.3, R["pelo"], "testa", uniti=("corpo",))
    for i, k in enumerate((-1, 1)):                    # le orecchie enormi
        o = p["orecchi"][i]
        b = (tx + k * (2.4 if not s else 1.4) - u[0] * 1, ty - 3)
        z = (b[0] + k * (3.4 if not s else 1.0) + o * 2.4 - u[0] * 3 * inc, b[1] - 9 + abs(o) * 2 + 2 * inc)
        segmento(tela, b, z, 2.9, 0.7, R["pelo"], f"or{k}")
        if v.dir != "up":
            segmento(tela, (b[0], b[1] - 0.6), (b[0] + (z[0] - b[0]) * 0.75, b[1] + (z[1] - b[1]) * 0.75), 1.5, 0.4, R["orecchio"], f"or{k}", separa=False)
    if v.dir != "up":
        for k in ((-1, 1) if not s else (0.4,)):       # gli occhi cuciti: una croce di filo
            e = (tx + k * 2 + u[0] * 1.8, ty - 0.4)
            L.riga(tela, (e[0] - 0.9, e[1]), (e[0] + 0.9, e[1]), 0.5, "ink", f"occhio{k}")
            L.riga(tela, (e[0], e[1] - 0.7), (e[0], e[1] + 0.7), 0.3, "cream", f"occhio{k}")
            if p["lampo"]:
                L.lampo(tela, e[0], e[1], f"lampo{k}", 0.75)
        m = (tx + u[0] * 4, ty + 2 + (0.6 if not s else 0))
        L.punto(tela, m[0], m[1] - 0.8, 1.2, R["orecchio"], "naso", separa=False)
        if p["bocca"]:
            b = p["bocca"]
            segmento(tela, (m[0] - (1.6 if not s else 0.4), m[1] + 1.4 + b), (m[0] + (1.6 if not s else 0.4), m[1] + 1.4 + b), 0.8 + b, 0.8 + b, None, "gola", colore_fisso=R["cuore"].toni[0])
            for e in (-1, 1):
                segmento(tela, (m[0] + e * (1.6 if not s else 0.9), m[1] + 0.6), (m[0] + e * (1.6 if not s else 0.9), m[1] + 2.6 + b), 0.7, 0.3, R["bianco"], f"dente{e}", separa=False)
    if s:
        _ala(tela, cx - u[0] * 0.5, y, -u[0], p["ala"], p["chiuse"], 0.9, "ala1")
    if p["suono"]:                                     # il cerchio di suono: archi davanti alla bocca
        for i in range(2):
            r = 6 + 9 * p["suono"] + i * 4.5
            for j in range(7):
                a = np.arctan2(u[1], u[0]) + (j - 3) * 0.24
                q = (tx + np.cos(a) * r, ty + 2 + np.sin(a) * r)
                if 3 < q[0] < tela.w - 4 and 3 < q[1] < tela.h - 4:
                    L.punto(tela, q[0], q[1], 0.8, R["suono"], f"suono{i}", separa=False, uniti=(f"suono{i}",))
    L.gocce(tela, cx, y, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(ala=a, su=q, orecchi=o, batte=b) for a, q, o, b in ((0.9, 0, (0, 0), 0), (0.1, 1.5, (-1, 0), 0.7), (-0.8, 2.6, (-1, 0), 0), (0.8, 1.4, (0, 1), 0.7), (0.0, 0.8, (0, 1), 0), (-0.8, 1.8, (0, 0), 0))], True),
    # a scatti, come chi conosce la strada a memoria ma non i sassi
    "walk": _mosse.serie(_B, [dict(ala=a, su=q, picchia=0.3, orecchi=o, x=z, batte=b) for a, q, o, z, b in ((1, 0, (0, 0), 0, 0), (0, 2.4, (0.3, 0), 1, 0.7), (-1, 4, (0.6, 0), 1, 0), (0.6, 1, (0, 0), 0, 0), (1, -1, (0, -0.4), -1, 0), (0, 1.6, (0, -0.6), 0, 0.7), (-1, 3.4, (0, 0), 1, 0), (0.5, 1.2, (0, 0), 0.6, 0))], True),
    "anticipo": _mosse.serie(_B, [dict(chiuse=0.5, ala=0.4, su=3, batte=0.7, lampo=True), dict(chiuse=0.9, ala=0.2, su=5, batte=1.0, lampo=True, orecchi=(-0.6, 0.6)), dict(chiuse=0.8, ala=0.2, su=6, batte=0.5, bocca=0.8, suono=0.3, lampo=True, x=-2, orecchi=(-1, 1)), dict(chiuse=0.7, ala=0.3, su=6.5, batte=1.0, bocca=1.0, suono=0.8, lampo=True, x=-3, orecchi=(-1, 1))], False),
    "attack": _mosse.serie(_B, [dict(ala=1.2, su=6, picchia=0.5, bocca=1.0, x=1, batte=1), dict(ala=1.1, su=1, picchia=1.0, bocca=1.2, x=6, batte=0.5), dict(ala=0.8, su=-4, picchia=1.1, bocca=0.8, x=9, batte=1), dict(ala=0.4, su=-5, picchia=1.0, bocca=0.2, x=9), dict(ala=-0.8, su=0, picchia=0.4, x=5), dict(ala=0.8, su=1, x=1)], False),
    "stagger": _mosse.serie(_B, [dict(ala=-0.4, su=-1, picchia=-0.4, x=-3, bocca=0.9, sangue=0.9, orecchi=(1, -1), batte=1), dict(ala=1.1, su=-5, picchia=-0.5, x=-5, bocca=0.6, sangue=1.4, orecchi=(1, -1)), dict(ala=-0.7, su=-4, x=-4, orecchi=(0.6, -0.6), batte=1), dict(ala=0.6, su=-1, x=-2)], False),
    "death": _mosse.serie(_B, [dict(ala=1.2, su=0, bocca=1, sangue=1.2, orecchi=(1, -1), batte=1), dict(ala=0.5, su=-3, bocca=0.6, sangue=1.5, orecchi=(1, -1), chiuse=0.2), dict(ala=0.1, su=-7, chiuse=0.6, orecchi=(0.6, -0.6), batte=0.7), dict(ala=-0.2, su=-10, chiuse=0.95, orecchi=(0.4, -0.4)), dict(a_terra=0.2, batte=0.9), dict(a_terra=0.5), dict(a_terra=0.8, batte=1.0), dict(a_terra=1.0), dict(a_terra=1.0, batte=0.5), dict(a_terra=1.0)], False),
}
