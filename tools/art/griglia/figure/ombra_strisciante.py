"""L'ombra strisciante (nemico_base, aspetto ombra_strisciante), a griglia: un pezzo dell'Ombra di Nessuno, troppo piccolo per
stare in piedi. Una pozza di buio viola che scivola a terra, con due fessure bianche e le dita lunghe che cercano i piedi
degli altri per attaccarcisi. Da ferma si increspa e sbircia da una parte e dall'altra; per colpire prova a drizzarsi, storta,
in una colonna con le mani in alto, e si abbatte con gli artigli. Muore restringendosi, e l'ultimo a chiudersi e' un occhio."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
BUIO, ORLO = Rampa("ink", "ink", "navy"), Rampa("ink", "navy", "purple_d")
SANGUE = Rampa("navy", "purple_d", "purple")
_P = dict(alta=0.0, larga=1.0, fase=0.0, x=0.0, mani=0.0, occhi=0.0, apre=1.0, lampo=False, piega=0.0, sangue=0.0, chiude=0.0)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s, f = L.lato(v), p["fase"] * 2 * np.pi
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -0.6), "down": (0, 0.6)}[v.dir]
    cx, y = v.cx + p["x"] * dx, v.piedi - 2 + min(p["x"] * dy, 0.5)
    lar = 17 * p["larga"] * (1 - 0.45 * p["alta"]) * (1 - p["chiude"])
    if lar > 1.2:
        for i in range(9):                             # il bordo sfrangiato che si increspa
            a = i * 2 * np.pi / 9 + 0.2
            r = lar * (1.0 + 0.16 * np.sin(f + i * 1.9))
            segmento(tela, (cx, y), (cx + np.cos(a) * r, y + np.sin(a) * r * 0.36), 4.0 * min(1, lar / 9), 1.2, ORLO if i % 3 == 0 else BUIO, "pozza", uniti=("pozza",))
        segmento(tela, (cx - lar * 0.5, y), (cx + lar * 0.5, y), lar * 0.3, lar * 0.3, BUIO, "pozza", uniti=("pozza",))
    h = 34 * p["alta"]
    storta = np.sin(f) * 1.5 + p["piega"] * 14
    cima = (cx + (dx * storta if s else np.sin(f) * 2), y - h - 2 + abs(p["piega"]) * 9 + (dy * p["piega"] * 14 if not s else 0))
    if p["alta"] > 0.05:
        m = ((cx + cima[0]) / 2 - dx * 3 * p["alta"], (y + cima[1]) / 2)
        segmento(tela, (cx, y), m, 8.5, 5.5, BUIO, "colonna", uniti=("pozza",))
        segmento(tela, m, cima, 5.5, 5.8, BUIO, "colonna", uniti=("colonna",))
        for i in range(4):
            t = (p["fase"] + i * 0.25) % 1
            q = (m[0] + (-1) ** i * 6, y - h * t)
            segmento(tela, q, (q[0] + (-1) ** i * 1.4, q[1] - 5), 1.6 * (1 - t) + 0.4, 0.4, ORLO, f"fumo{i}")
    for k in (-1, 1):                                  # le braccia: a terra strisciano avanti, in piedi si alzano e calano
        if p["mani"] <= 0:
            continue
        if p["alta"] > 0.3:
            a = np.radians(150 - 190 * max(0, p["mani"] - 1))
            sp = (cima[0] + k * 4, cima[1] + 6)
            if s:
                z = (sp[0] + dx * np.sin(a) * 17 + k * 2, sp[1] + np.cos(a) * 15)
            else:
                z = (sp[0] + k * (9 - 5 * max(0, p["mani"] - 1)), sp[1] + np.cos(a) * 15 + dy * np.sin(a) * 9)
        else:
            sp = (cx + (dx * lar * 0.6 if s else k * lar * 0.5), y)
            z = (sp[0] + (dx * 10 * p["mani"] if s else k * 2), sp[1] + (k * 3 if s else dy * 14 * p["mani"]))
        z = (min(max(z[0], 8), tela.w - 8), min(z[1], v.piedi - 1))        # le dita restano nella cella
        segmento(tela, sp, z, 2.4, 1.6, BUIO, f"braccio{k}", uniti=("colonna", "pozza"))
        ux, uy = z[0] - sp[0], z[1] - sp[1]
        n = max(np.hypot(ux, uy), 1e-6)
        ux, uy = ux / n, uy / n
        for e in (-1, 0, 1):
            segmento(tela, z, (z[0] + ux * 5 - uy * e * 3, z[1] + uy * 5 + ux * e * 3), 1.0, 0.3, ORLO, f"braccio{k}", uniti=(f"braccio{k}",))
    if v.dir != "up" or p["alta"] < 0.3:               # gli occhi: sulla cima, o a pelo della pozza
        ox, oy = (cima[0], cima[1] + 1) if p["alta"] > 0.15 else (cx + dx * lar * 0.35 + p["occhi"] * 5, y - 1 + dy * 2)
        for k in ((-1, 1) if p["chiude"] < 0.7 else (1,)):
            q = (ox + k * (3.4 if not s else 2.7) + dx * 1.5, oy)
            r = 0.9 * p["apre"]
            if r > 0.15:
                L.riga(tela, (q[0] - 1.2, q[1] + k * 0.7), (q[0] + 1.2, q[1] - k * 0.7), r, "white", f"occhio{k}")
            if p["lampo"]:
                L.lampo(tela, q[0], q[1], f"lampo{k}", 0.8)
    L.gocce(tela, cx, y - h * 0.6 - 4, p["sangue"], SANGUE)


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(fase=i / 6, occhi=o, larga=l, apre=a, alta=al, mani=0.3) for i, (o, l, a, al) in enumerate(((0, 1, 1, 0), (-0.8, 1.06, 1, 0.05), (-1, 1.0, 1, 0.1), (0, 0.95, 0.1, 0.05), (1, 1.0, 1, 0.1), (0.8, 1.06, 1, 0.05)))], True),
    "walk": _mosse.serie(_B, [dict(fase=i / 8, larga=1.1 - 0.25 * abs(np.sin(i * np.pi / 4)), mani=0.4 + 0.7 * max(0, np.sin(i * np.pi / 4)), x=2.5 * np.sin(i * np.pi / 4), occhi=0.2) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(fase=0.1, larga=0.8, alta=0.25, mani=0.6, lampo=True), dict(fase=0.3, alta=0.65, mani=1.0, lampo=True, piega=-0.1), dict(fase=0.5, alta=0.95, mani=1.0, lampo=True, piega=-0.22), dict(fase=0.7, alta=1.0, mani=1.0, lampo=True, piega=-0.28)], False),
    "attack": _mosse.serie(_B, [dict(fase=0.8, alta=0.95, mani=1.2, piega=0.1), dict(fase=0.9, alta=0.8, mani=1.6, piega=0.6, x=2), dict(fase=0.0, alta=0.55, mani=1.95, piega=0.95, x=3), dict(fase=0.1, alta=0.45, mani=2.0, piega=1.0, x=3, larga=1.05), dict(fase=0.3, alta=0.15, mani=0.9, x=2, larga=1.25), dict(fase=0.5, mani=0.4, larga=1.1)], False),
    "stagger": _mosse.serie(_B, [dict(fase=0.1, alta=0.4, piega=-0.8, mani=1.0, larga=0.7, sangue=0.8, x=-2), dict(fase=0.3, alta=0.1, larga=1.2, sangue=1.3, x=-3, apre=0.2, mani=0.3), dict(fase=0.5, larga=1.1, x=-2, apre=0.4, mani=0.2), dict(fase=0.8, larga=1.05, x=-1)], False),
    "death": _mosse.serie(_B, [dict(fase=0.1, alta=0.7, piega=-0.6, mani=1.0, sangue=1.2), dict(fase=0.25, alta=0.9, piega=-0.2, mani=1.0, apre=1.4, sangue=0.8), dict(fase=0.4, alta=0.5, piega=0.4, mani=1.4), dict(fase=0.5, alta=0.15, larga=1.3, apre=0.8), dict(fase=0.6, larga=1.2, chiude=0.2), dict(fase=0.7, chiude=0.45), dict(fase=0.8, chiude=0.62, apre=1.0),
        dict(fase=0.9, chiude=0.75, apre=0.7), dict(fase=0.0, chiude=0.82, apre=0.3), dict(fase=0.1, chiude=0.86, apre=0.0)], False),
}
