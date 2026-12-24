"""Il coccodrillo di strada (nemico_base, aspetto coccodrillo_rapper), a griglia, cella 64: la battuta rimasta a meta' l'hanno
sentita in tanti, e ognuno che la ripete la fa camminare un poco. E' il piccolo del Coccodrillo che rima: stesso verde
bottiglia, il cappello di traverso invece del cilindro, la catena d'oro di una taglia sbagliata, gli occhialini, e un imbuto di
latta per farsi sentire. Batte il tempo col piede; per colpire riempie il petto e spara tre note; quando cade si inchina, e
il cappello gli scivola sugli occhi."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"pelle": Rampa("teal_d", "green_d", "green_m"), "scaglie": Rampa("teal_d", "green_m", "green"), "pancia": Rampa("orange_d", "amber", "yellow"), "gile": Rampa("ink", "purple_d", "purple"), "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "cappello": Rampa("red_d", "red", "pink"), "denti": Rampa("tan", "cream", "white"), "latta": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "gola": Rampa("brown_dd", "red_d", "red"), "nota": Rampa("purple_d", "purple", "pink"), "sangue": Rampa("red_d", "red", "pink")}
_P = dict(bob=0.0, piega=0.0, bocca=0.0, coda=0.0, passo=0.0, batte=0.0, imbuto=0.2, braccio=0.0, lampo=False, x=0.0, note=0.0, petto=0.0, sangue=0.0, giu=0.0)


def _nota(tela, x, y, nome):
    if 5 < x < tela.w - 6 and 9 < y < tela.h - 4:
        L.punto(tela, x, y, 1.9, R["nota"], nome)
        L.riga(tela, (x + 1.4, y), (x + 1.4, y - 5), 0.6, "ink", nome)
        L.riga(tela, (x + 1.4, y - 5), (x + 3.4, y - 4), 0.7, "ink", nome)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1
    k = p["giu"]                                       # 1: in ginocchio, inchinato fino a terra
    inc = p["piega"] * (s or 0) * 8
    basso = p["piega"] * (0 if s else 4)
    bac = np.array([cx - u[0] * (2 - 4 * k), y0 - 10 - p["bob"] + 6 * k])
    pet = bac + np.array([inc + u[0] * (2 + 3 * k), -11 + basso + 6 * k])
    tes = pet + np.array([u[0] * (3 - 1 * k) + inc * (0.4 - 0.4 * k), -8 + basso * 0.8 + 8 * k - (2 * k if not s else 0)])
    # la coda
    c0 = bac + np.array([-u[0] * 3, 3])
    lato = p["coda"]
    pti = [c0]
    for i in range(1, 5):
        dx = -u[0] * 4.4 if s else (3.6 * lato + 1.2 * i * (1 if lato >= 0 else -1)) * 0.9
        q = pti[-1] + np.array([dx, (2.0 if i < 3 else -0.6 - 2.2 * abs(lato) * (1 if s else 0.4)) + (-1.8 if v.dir == "down" and i > 2 else 0)])
        q[1] = min(q[1], y0 - 1)
        pti.append(q)

    def coda():
        for i in range(4):
            segmento(tela, tuple(pti[i]), tuple(pti[i + 1]), 4.2 - i * 0.85, 3.4 - i * 0.8, R["pelle"], "coda", uniti=("coda",))
            segmento(tela, (pti[i + 1][0], pti[i + 1][1] - 2.6 + i * 0.5), (pti[i + 1][0] - u[0] * 0.8, pti[i + 1][1] - 5 + i * 0.6), 1.1, 0.4, R["scaglie"], f"cresta{i}")
    if v.dir != "up":
        coda()
    for j, e in enumerate((-1, 1)):                    # le zampe corte; una batte il tempo
        a = np.sin(p["passo"] * 2 * np.pi + (0 if e > 0 else np.pi)) if p["passo"] or p["passo"] == 0 else 0
        f = np.array([cx + e * (4 if not s else 1.6) + (u[0] * a * 5 if s else 0), y0 - max(0, a) * 3 - (2.6 * p["batte"] if e > 0 else 0)])
        an = bac + np.array([e * (3.4 if not s else 1), 2])
        segmento(tela, tuple(an), tuple(f), 3.0, 2.3, R["pelle"], f"gamba{e}")
        segmento(tela, tuple(f), (f[0] + (u[0] * 3.4 if s else e * 0.8), f[1] + 0.4), 1.9, 1.5, R["pelle"], f"piede{e}", uniti=(f"gamba{e}",))
        for z in (0, 1):
            L.riga(tela, (f[0] + (u[0] * 4.6 if s else e * 0.4 - 1 + z * 2), f[1] + 0.8), (f[0] + (u[0] * 5 if s else e * 0.4 - 1 + z * 2), f[1] + 0.9), 0.5, "cream", f"piede{e}")
    gonf = 1.4 * p["petto"]
    segmento(tela, tuple(bac), tuple(pet), 5.4 + gonf * 0.6, 5.2 + gonf, R["gile"], "busto")
    if v.dir != "up":
        d = np.array([u[0] * 2.0, 0.6])
        segmento(tela, tuple(bac + d), tuple(pet + d), 3.6 if not s else 3.0, 2.8 + gonf * 0.6, R["pancia"], "pancia", separa=False)
        for t in (0.15, 0.45, 0.75):
            q = bac * (1 - t) + pet * t + d
            L.riga(tela, (q[0] - 2.6, q[1]), (q[0] + 2.6, q[1]), 0.35, "orange_d", "pancia")
    for i in range(7):                                 # la catena d'oro
        a = i / 6
        q = (pet[0] - 5 + 10 * a + u[0], pet[1] - 2 + 6 * np.sin(a * np.pi))
        if v.dir != "up" or i in (0, 6):
            L.punto(tela, q[0], q[1], 1.1, R["oro"], "catena", uniti=("catena",))
    if v.dir != "up":
        L.punto(tela, pet[0] + u[0], pet[1] + 6, 2.0, R["oro"], "ciondolo")
    b1 = pet + np.array([(-5.5 if not s else -u[0] * 0.5), 0])                                   # il braccio libero segue le parole
    a = np.radians(-60 + 130 * p["braccio"])
    m1 = b1 + np.array([np.cos(a) * 6.5 * (-1 if not s else u[0] * 0.8), -np.sin(a) * 6.5])
    segmento(tela, tuple(b1), tuple(m1), 2.0, 1.8, R["pelle"], "braccio1")
    L.punto(tela, m1[0], m1[1], 1.9, R["scaglie"], "mano1")
    if v.dir == "up":
        coda()
    # la testa: muso lungo
    b = p["bocca"]
    if s:
        nu = np.array([u[0], 0.1 + 0.35 * k])
        segmento(tela, tuple(tes + nu * 1), tuple(tes + nu * 13 + np.array([0, 3 + 4.5 * b])), 2.6, 1.7, R["pelle"], "mascella")
        if b > 0.1:
            segmento(tela, tuple(tes + nu * 3 + np.array([0, 1.4])), tuple(tes + nu * 10 + np.array([0, 1.6 + 2 * b])), 1.0, 0.6 + 1.6 * b, R["gola"], "gola", separa=False)
        segmento(tela, tuple(tes), tuple(tes + nu * 13 + np.array([0, -1.6 * b])), 4.0, 2.3, R["pelle"], "testa")
        for i in range(4):
            q = tes + nu * (5 + i * 2.4) + np.array([0, 1.8 - 1.2 * b * (i / 4)])
            segmento(tela, tuple(q), (q[0], q[1] + 1.8), 0.7, 0.3, R["oro"] if i == 3 else R["denti"], f"dente{i}", separa=False)
        q = tes + nu * 14 + np.array([0, -2.4 - 1.6 * b])
        L.punto(tela, q[0], q[1], 1.1, R["scaglie"], "narice", separa=False)
        o = tes + np.array([u[0] * 3.4, -2.6])
        segmento(tela, (o[0] - 1.4, o[1]), (o[0] + 1.4, o[1]), 1.5, 1.5, None, "lente", colore_fisso=L.INK)
        L.riga(tela, (o[0] - 0.6, o[1] - 0.6), (o[0], o[1] - 0.6), 0.5, "white" if not p["lampo"] else "yellow", "lente")
        occhi = (o,)
    elif v.dir == "down":
        L.punto(tela, tes[0], tes[1], 5.2, R["pelle"], "testa")
        mu = tes + np.array([0, 5.5 + 1.5 * k])
        if b > 0.1:
            segmento(tela, (mu[0], mu[1] + 1.4), (mu[0], mu[1] + 1.8 + 3.4 * b), 2.8, 2.4, R["pelle"], "mascella")
            segmento(tela, (mu[0], mu[1] + 0.6), (mu[0], mu[1] + 0.8 + 2.6 * b), 2.0, 1.6, R["gola"], "gola", separa=False)
        segmento(tela, tuple(tes + np.array([0, 1.4])), tuple(mu), 4.2, 3.4, R["pelle"], "muso", uniti=("testa",))
        for e in (-1, 1):
            L.punto(tela, mu[0] + e * 1.6, mu[1] - 0.6, 0.7, None, "muso", "ink", separa=False)
            segmento(tela, (mu[0] + e * 2.4, mu[1] + 2.4), (mu[0] + e * 2.4, mu[1] + 4), 0.7, 0.3, R["oro"] if e > 0 else R["denti"], f"dente{e}", separa=False)
        occhi = tuple(tes + np.array([e * 2.6, -1.2]) for e in (-1, 1))
        for i, o in enumerate(occhi):
            L.punto(tela, o[0], o[1], 1.9, None, f"lente{i}", "ink")
            L.riga(tela, (o[0] - 0.7, o[1] - 0.6), (o[0] - 0.2, o[1] - 0.6), 0.5, "white" if not p["lampo"] else "yellow", f"lente{i}")
        L.riga(tela, tuple(occhi[0]), tuple(occhi[1]), 0.4, "amber", "ponte")
    else:
        L.punto(tela, tes[0], tes[1], 5.0, R["pelle"], "testa")
        for i in range(3):
            segmento(tela, (tes[0], tes[1] + i * 4), (tes[0], tes[1] - 2 + i * 4), 1.4, 0.5, R["scaglie"], f"dorso{i}")
        occhi = ()
    if p["lampo"]:
        for i, o in enumerate(occhi):
            L.lampo(tela, o[0], o[1], f"lampo{i}", 0.9)
    h = tes + np.array([-u[0] * 1.5, -4.4 + 2.5 * k * (1 if not s else 0.4)])                     # il cappello di traverso
    segmento(tela, (h[0] - 3, h[1] + 0.6), (h[0] + 3, h[1] - 0.6), 3.0, 2.8, R["cappello"], "cappello")
    d = -u[0] if s else 1
    segmento(tela, (h[0] + d * 3, h[1] + 1.2), (h[0] + d * 8, h[1] + 0.6), 1.2, 0.9, R["cappello"], "visiera")
    L.riga(tela, (h[0] - 0.6, h[1] - 0.6), (h[0] + 0.6, h[1] - 0.6), 0.7, "yellow", "cappello")
    t = p["imbuto"]                                    # il braccio con l'imbuto di latta: dal fianco alla bocca
    b2 = pet + np.array([(5.5 if not s else u[0] * 1.5), 0.5])
    boc = tes + (np.array([u[0] * 15, 2 + 2 * b]) if s else np.array([3.5, 7.5 + basso]))
    fia = b2 + np.array([(3 if not s else u[0] * 4), 7])
    m2 = fia * (1 - t) + (boc - np.array([u[0] * 2, -1.5])) * t
    segmento(tela, tuple(b2), tuple(m2), 2.0, 1.8, R["pelle"], "braccio2")
    w = np.array([u[0], u[1]], float) if t > 0.4 else np.array([0.3 * (u[0] or 1), 1.0])
    w = w / np.linalg.norm(w)
    n = np.array([-w[1], w[0]])
    fine = m2 + w * 6.5
    fine = np.array([min(max(fine[0], 7), tela.w - 8), min(fine[1], tela.h - 6)])
    if v.dir != "up":
        L.pezza(tela, [tuple(m2 - n * 1 - w), tuple(m2 + n * 1 - w), tuple(fine + n * 4.4), tuple(fine - n * 4.4)], R["latta"], "imbuto")
        L.punto(tela, m2[0], m2[1], 1.9, R["scaglie"], "mano2")
    if p["note"]:
        for i in range(3):
            r = 5 + 9 * p["note"] - i * 5
            if r > 3:
                q = (fine[0] + u[0] * r + (0 if s else (i - 1) * 7), fine[1] + u[1] * r * 0.8 + ((i - 1) * 8 - 4 if s else 0))
                _nota(tela, min(max(q[0], 6), tela.w - 7), min(q[1], tela.h - 5), f"nota{i}")
    L.gocce(tela, pet[0], pet[1], p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    # batte il tempo: piede, coda, mano
    "idle": _mosse.serie(_B, [dict(batte=t, bob=b, coda=c, braccio=m, bocca=o) for t, b, c, m, o in ((0, 0, 0.6, 0, 0), (1, 0.6, 0.2, 0.3, 0.3), (0, 1.2, -0.4, 0.5, 0), (1, 0.6, -0.7, 0.3, 0.3), (0, 0, -0.3, 0.1, 0), (0.6, 0.5, 0.3, 0.6, 0.5))], True),
    # camminata molleggiata
    "walk": _mosse.serie(_B, [dict(passo=i / 8, bob=2.0 * abs(np.sin(i * np.pi / 4)), coda=0.8 * np.sin(i * np.pi / 4), braccio=0.3 + 0.4 * np.sin(i * np.pi / 4), piega=0.12 * np.sin(i * np.pi / 2), imbuto=0.2) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(imbuto=0.5, petto=0.4, lampo=True, braccio=0.4), dict(imbuto=0.8, petto=0.9, lampo=True, braccio=0.8, piega=-0.2, bob=0.6), dict(imbuto=1.0, petto=1.4, lampo=True, braccio=1.0, piega=-0.35, bob=1.2, batte=1), dict(x=-2, imbuto=1.0, petto=1.6, lampo=True, braccio=1.1, piega=-0.4, bob=1.4, batte=1)], False),
    "attack": _mosse.serie(_B, [dict(x=-4, imbuto=1.0, bocca=0.8, petto=0.6, note=0.1, braccio=0.8), dict(x=-4, imbuto=1.0, bocca=1.2, piega=0.2, note=0.6, braccio=0.4, coda=0.8), dict(x=-4.5, imbuto=1.0, bocca=1.0, piega=0.2, note=1.1, braccio=0.2, coda=1.0), dict(x=-4, imbuto=1.0, bocca=0.5, piega=0.2, note=1.5, braccio=0.4, coda=0.6), dict(x=-3, imbuto=0.6, bocca=0.2, piega=0.1, braccio=0.6), dict(batte=0.6)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-0.8, x=-2, bocca=1.0, sangue=0.9, braccio=1.0, coda=0.8), dict(piega=-0.7, x=-3, bob=-2, bocca=0.7, sangue=1.4, braccio=0.8, coda=-0.8), dict(piega=-0.4, x=-2, bob=-1, braccio=0.4, coda=0.4), dict(piega=-0.1, x=-1)], False),
    # l'inchino, l'applauso che non arriva
    "death": _mosse.serie(_B, [dict(piega=-0.8, bocca=1.0, sangue=1.2, braccio=1.0), dict(piega=0.2, bocca=0.4, sangue=1.5, braccio=0.9, imbuto=0.3), dict(piega=0.6, braccio=0.8, giu=0.2), dict(piega=0.7, braccio=0.6, giu=0.45), dict(piega=0.7, braccio=0.3, giu=0.7), dict(piega=0.7, giu=0.9), dict(piega=0.7, giu=1.0, bocca=0.3), dict(piega=0.7, giu=1.0), dict(piega=0.7, giu=1.0, coda=0.4), dict(piega=0.7, giu=1.0)], False),
}
