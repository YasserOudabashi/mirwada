"""Il glifo vivente (nemico_base, aspetto glifo_vivente), a griglia: una parola che nessuno ha piu' pronunciato e che si e' offesa.
Un segno d'inchiostro alto come un bambino, fatto di aste e uncini che brillano d'ambra ai bordi; si regge in punta di piedi,
un occhio nel tratto piu' grosso, e gocciola. Da fermo si riscrive da solo, un pezzo per volta; cammina saltellando sulle
stanghette; per colpire si riscrive in forma di ascia, e si abbatte. Muore cancellato: si scolorisce riga per
riga, e a terra resta una macchia a forma di virgola."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
INCH, ORO, SANGUE = Rampa("ink", "navy", "purple_d"), Rampa("orange_d", "amber", "yellow"), Rampa("ink", "navy", "purple_d")
_P = dict(forma=0.0, stira=0.0, piega=0.0, passo=0.0, bob=0.0, lampo=False, x=0.0, sangue=0.0, cancella=0.0, brilla=0.5)
# ogni forma: aste (x0, y0, x1, y1, r) in una griglia larga 20 e alta 40 con l'origine ai piedi al centro
FORME = (
    ((0, 4, 0, 34, 2.8), (-9, 30, 9, 33, 2.4), (-8, 18, 8, 21, 2.2), (-9, 30, -10, 23, 1.8), (9, 33, 10, 27, 1.8), (0, 4, -6, 0, 2.0), (0, 4, 7, 1, 2.0), (8, 21, 9, 14, 1.8)),
    ((0, 6, 1, 33, 2.8), (-9, 27, 10, 34, 2.4), (-9, 15, 7, 18, 2.2), (-9, 27, -11, 34, 1.8), (10, 34, 9, 25, 1.8), (0, 6, -7, 0, 2.0), (0, 6, 6, 0, 2.0), (-9, 15, -10, 9, 1.8)),
    ((-1, 5, 0, 34, 2.8), (-10, 33, 8, 28, 2.4), (-7, 21, 9, 17, 2.2), (-10, 33, -8, 25, 1.8), (8, 28, 11, 33, 1.8), (-1, 5, -5, 0, 2.0), (-1, 5, 8, 0, 2.0), (9, 17, 11, 22, 1.8)),
)
ASCIA = ((0, 3, 0, 33, 1.9), (1, 33, 12, 37, 2.6), (1, 25, 12, 20, 2.6), (12, 37, 15, 28, 2.4), (15, 29, 12, 20, 2.4), (0, 3, -5, 0, 1.8), (0, 3, 5, 0, 1.8), (3, 29, 11, 29, 4.0))   # un'ascia


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi + p["x"] * u[1] * 0.4
    if p["cancella"] >= 1:                             # la macchia a virgola
        segmento(tela, (cx - 3, y0 - 3), (cx + 3, y0 - 3), 4.0, 4.0, INCH, "macchia")
        segmento(tela, (cx + 4, y0 - 1), (cx - 2, y0 + 3), 2.6, 0.6, INCH, "macchia", uniti=("macchia",))
        return
    i0 = int(p["forma"]) % 3
    t = p["forma"] - int(p["forma"])
    a, b = FORME[i0], FORME[(i0 + 1) % 3]
    k = 0.5 + 0.4 * p["stira"] if s else 1.0            # di profilo il segno e' piu' stretto (l'ascia no)
    if s:
        k *= s                                         # la lama verso chi colpisce
        cx -= u[0] * 14 * max(p["piega"], 0)
    ang = p["piega"] * (s or 0) * 1.35
    schiaccia = 1 - (0.45 * p["piega"] if not s and p["piega"] > 0 else 0)
    ca, sa = np.cos(ang), np.sin(ang)

    def pt(x, h):
        x, h = x * k, h * schiaccia
        return (cx + x * ca + h * sa, y0 - p["bob"] + x * sa * 0.5 - h * ca + (u[1] * p["piega"] * h * 0.42 if not s else 0))
    aste = []
    for n, (q, w, e) in enumerate(zip(a, b, ASCIA)):
        z = [q[i] * (1 - t) + w[i] * t for i in range(5)]
        z = [z[i] * (1 - p["stira"]) + e[i] * p["stira"] for i in range(5)]
        if n in (5, 6) and not p["stira"]:             # le stanghette dei piedi saltellano
            al = max(0, np.sin(p["passo"] * 2 * np.pi + (0 if n == 5 else np.pi))) * 4
            z[3] += al
            z[2] += (al * 0.4 if s else 0)
        aste.append(z)
    visibili = int(np.ceil(len(aste) * (1 - p["cancella"])))
    for n, z in enumerate(aste[:max(visibili, 0)]):    # prima l'alone d'ambra, poi l'inchiostro
        r = z[4] * (0.8 if s else 1)
        segmento(tela, pt(z[0], z[1]), pt(z[2], z[3]), r + 1.1 * p["brilla"], r + 0.9 * p["brilla"], ORO, "alone", uniti=("alone",))
    for n, z in enumerate(aste[:max(visibili, 0)]):
        r = z[4] * (0.8 if s else 1)
        segmento(tela, pt(z[0], z[1]), pt(z[2], z[3]), r, r * 0.8, INCH, "segno", uniti=("segno", "alone"), separa=False)
    if v.dir != "up" and p["cancella"] < 0.5:          # l'occhio nel tratto grosso
        o = pt(6 * p["stira"], 27 + 2 * p["stira"])
        o = (o[0] + u[0] * 1.2, o[1])
        L.punto(tela, o[0], o[1], 2.6, None, "occhio", "white", separa=False)
        L.riga(tela, (o[0] + u[0] * 0.8, o[1] + 0.4), (o[0] + u[0] * 0.8, o[1] + 0.8), 1.0, "ink" if not p["lampo"] else "red", "occhio")
        L.riga(tela, (o[0] - 3, o[1] - 2.6), (o[0] + 3, o[1] - 1.8 - (0.8 if not s else 0)), 0.8, "ink", "ciglio")
        if p["lampo"]:
            L.lampo(tela, o[0], o[1], "lampo", 1.1)
    for i in range(3):                                 # gocciola
        q = pt((-9, 9, 0)[i], (22, 13, 4)[i])
        d = (p["passo"] * 3 + p["forma"] * 1.7 + i * 0.33) % 1
        if visibili > 4 and not p["stira"]:
            segmento(tela, (q[0], q[1] + d * 6), (q[0], q[1] + d * 6 + 2), 0.6, 1.0 * (1 - d) + 0.3, INCH, f"goccia{i}", separa=False)
    for i in range(6 if p["cancella"] else 0):         # le briciole di gomma
        z = (cx - 13 + i * 5, y0 - 2 - (i * 7 % 5) - 14 * (1 - p["cancella"]) * (i % 2))
        segmento(tela, z, (z[0] + 2, z[1] + 0.6), 0.9, 0.7, ORO if i % 2 else INCH, f"briciola{i}")
    L.gocce(tela, cx, y0 - 18, p["sangue"], SANGUE)


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(forma=f, bob=b, brilla=w) for f, b, w in ((0, 0, 0.4), (0.5, 0.6, 0.7), (1.0, 1, 1.0), (1.5, 0.6, 0.7), (2.0, 0, 0.4), (2.5, 0.4, 0.7))], True),
    "walk": _mosse.serie(_B, [dict(passo=i / 8, bob=2.2 * abs(np.sin(i * np.pi / 4)), forma=0.3 * np.sin(i * np.pi / 4) + 0.3, piega=0.12, brilla=0.5) for i in range(8)], True),
    # si riscrive in forma di ascia
    "anticipo": _mosse.serie(_B, [dict(stira=0.35, brilla=0.8, lampo=True), dict(stira=0.75, brilla=1.0, lampo=True, piega=-0.1), dict(stira=1.0, brilla=1.2, lampo=True, piega=-0.22, bob=2), dict(stira=1.0, brilla=1.4, lampo=True, piega=-0.28, bob=3)], False),
    "attack": _mosse.serie(_B, [dict(stira=1.0, piega=0.1, brilla=1.4, bob=1), dict(stira=0.95, piega=0.55, brilla=1.4), dict(stira=0.85, piega=0.88, brilla=1.0), dict(stira=0.8, piega=0.92, brilla=0.8), dict(stira=0.4, piega=0.4, brilla=0.5), dict(stira=0.1, piega=0.1)], False),
    "stagger": _mosse.serie(_B, [dict(forma=0.5, piega=-0.4, x=-2, sangue=0.9, brilla=0.1), dict(forma=1.4, piega=-0.5, x=-3, sangue=1.4, brilla=0.0, bob=-1), dict(forma=2.2, piega=-0.3, x=-2, brilla=0.2), dict(forma=2.8, piega=-0.1, brilla=0.4)], False),
    "death": _mosse.serie(_B, [dict(forma=0.6, piega=-0.4, sangue=1.2, brilla=0.2), dict(forma=1.3, sangue=1.5, brilla=1.2), dict(forma=1.8, cancella=0.15, brilla=0.8), dict(forma=2.1, cancella=0.3, brilla=0.6), dict(forma=2.3, cancella=0.45, brilla=0.4), dict(forma=2.4, cancella=0.6, brilla=0.3), dict(forma=2.5, cancella=0.78, brilla=0.2), dict(cancella=1), dict(cancella=1), dict(cancella=1)], False),
}
