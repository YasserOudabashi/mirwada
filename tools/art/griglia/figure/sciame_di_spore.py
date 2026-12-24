"""Lo sciame di spore (nemico_base, aspetto sciame_di_spore), a griglia: e' la Valle che respira, e quando ti sente trattiene il
fiato. Una nuvola di spore gialle e verdi attorno a un fungo luminoso con due occhietti; si allarga e si stringe come un
polmone. Prima di colpire si ferma e diventa piccola, muta; poi soffia tutto addosso in un colpo. Muore come un sospiro, e le
spore cadono a terra e fanno nascere tre funghetti."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"cappella": Rampa("red_d", "orange", "amber"), "gambo": Rampa("tan", "cream", "white"), "spora": Rampa("orange_d", "amber", "yellow"), "verde": Rampa("green_d", "green_m", "green"), "velo": Rampa("green_m", "green", "yellow"), "sangue": Rampa("orange_d", "amber", "yellow")}
_P = dict(respiro=0.5, fase=0.0, su=0.0, x=0.0, soffio=0.0, lampo=False, occhi=1.0, sangue=0.0, posa=0.0)


def _fungo(tela, x, y, s, nome, occhi=0.0, lampo=False, d=0):
    segmento(tela, (x, y + 1 * s), (x, y + 6 * s), 2.6 * s, 3.2 * s, R["gambo"], nome + "g")
    arco = [(x + np.cos(a) * 8.4 * s, y + 2.4 * s - np.sin(a) * (9.4 if 0.7 < a < 2.4 else 8.2) * s) for a in np.linspace(0, np.pi, 12)]
    L.pezza(tela, arco + [(x - 5 * s, y + 4 * s), (x + 5 * s, y + 4 * s)], R["cappella"], nome)      # il cappello a cupola
    for dx, dy in ((-3.6, -0.6), (2.8, -1.8), (-0.4, -4.0), (4.6, 1.2)):
        L.riga(tela, (x + dx * s, y + dy * s), (x + dx * s + 0.6, y + dy * s), 0.9 * s, "cream", nome)
    if occhi:
        for k in (-1, 1):
            q = (x + k * 1.6 * s + d * 0.9, y + 4.6 * s)
            L.riga(tela, q, (q[0], q[1] + 0.8 * occhi), 0.6, "ink", f"{nome}o{k}")
            if lampo:
                L.lampo(tela, q[0], q[1], f"{nome}l{k}", 0.7)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    s = L.lato(v)
    if p["posa"]:                                      # cadono, e dove cadono nasce qualcosa
        k = p["posa"]
        for i in range(14):
            a = i * 0.45
            z = (v.cx + np.cos(a * 3) * (6 + i), v.piedi - 1 - max(0, (1 - k) * 22 * (0.5 + 0.5 * np.sin(i * 2.2))))
            L.punto(tela, z[0], z[1], 1.1, R["spora"] if i % 3 else R["verde"], f"s{i}")
        for i, (dx, sc) in enumerate(((-9, 0.55), (2, 0.8), (11, 0.5))):
            if k > 0.45:
                _fungo(tela, v.cx + dx, v.piedi - 6 * sc * min(1, (k - 0.4) * 1.8), sc * min(1, (k - 0.4) * 1.8), f"n{i}")
        return
    cx, cy = v.cx + u[0] * p["x"], v.piedi - 20 - p["su"] + u[1] * p["x"] * 0.7
    r = 8 + 11 * p["respiro"]
    n = 22
    for i in range(n):                                 # la nuvola: anelli di spore che girano a velocita' diverse
        a = i * 2.399 + p["fase"] * 2 * np.pi * (1 if i % 2 else -0.6)
        q = r * (0.45 + 0.55 * ((i * 7) % n) / n)
        z = [cx + np.cos(a) * q, cy + np.sin(a) * q * 0.72]
        if p["soffio"]:                                # soffiate in avanti
            t = p["soffio"] * (0.5 + 0.6 * ((i * 5) % n) / n)
            z = [z[0] + u[0] * 22 * t, z[1] + u[1] * 15 * t]
        z = (min(max(z[0], 4), tela.w - 5), min(max(z[1], 4), tela.h - 5))
        rr = (2.6, 1.7, 1.2, 2.0)[i % 4]
        L.punto(tela, z[0], z[1], rr, (R["spora"], R["verde"], R["velo"], R["spora"])[i % 4], f"spora{i}")
    _fungo(tela, cx, cy - 2, 1.0 + 0.15 * p["respiro"], "fungo", p["occhi"] if v.dir != "up" else 0, p["lampo"], s)
    L.gocce(tela, cx, cy, p["sangue"], R["sangue"], n=8)


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(fase=i / 6, respiro=r, su=q, occhi=o) for i, (r, q, o) in enumerate(((0.3, 0, 1), (0.6, 1, 1), (0.9, 2, 1), (1.0, 2.4, 0.1), (0.7, 1.4, 1), (0.4, 0.4, 1)))], True),
    "walk": _mosse.serie(_B, [dict(fase=i / 8, respiro=0.55 + 0.25 * np.sin(i * np.pi / 4), su=1.5 + 1.5 * np.sin(i * np.pi / 2), x=1.5 * np.sin(i * np.pi / 4), soffio=-0.14) for i in range(8)], True),
    # trattiene il fiato: piccola, ferma, muta
    "anticipo": _mosse.serie(_B, [dict(fase=0.1, respiro=1.0, su=2, lampo=True, occhi=1.5), dict(fase=0.14, respiro=0.3, su=1, lampo=True, occhi=1.5, x=-2), dict(fase=0.15, respiro=-0.15, su=0, lampo=True, occhi=1.8, x=-3), dict(fase=0.15, respiro=-0.3, su=0, lampo=True, occhi=2.0, x=-3.5)], False),
    "attack": _mosse.serie(_B, [dict(fase=0.3, respiro=0.2, soffio=0.3, x=1), dict(fase=0.45, respiro=0.5, soffio=0.75, x=1.5), dict(fase=0.6, respiro=0.7, soffio=0.9, x=1.5), dict(fase=0.75, respiro=0.9, soffio=0.65, x=0), dict(fase=0.9, respiro=0.8, soffio=0.35, x=1), dict(fase=1.0, respiro=0.6)], False),
    "stagger": _mosse.serie(_B, [dict(fase=0.2, respiro=1.2, x=-3, sangue=1.0, occhi=0.2), dict(fase=0.45, respiro=1.35, x=-5, su=-3, sangue=1.6, occhi=0.2), dict(fase=0.6, respiro=1.0, x=-4, su=-3, occhi=0.2), dict(fase=0.8, respiro=0.7, x=-1)], False),
    "death": _mosse.serie(_B, [dict(fase=0.2, respiro=1.2, sangue=1.4, occhi=0.2), dict(fase=0.4, respiro=0.5, su=-2, occhi=1.4), dict(fase=0.5, respiro=1.0, su=-4, occhi=0.6), dict(fase=0.6, respiro=1.4, su=-6, occhi=0.1), dict(posa=0.15), dict(posa=0.4), dict(posa=0.65), dict(posa=0.85), dict(posa=1.0), dict(posa=1.0)], False),
}
