"""La marionetta del teatro (nemico_base, aspetto marionetta_del_teatro), a griglia: comparse. Se tagli i fili ti ringraziano, un
attimo prima di cadere. Un burattino di legno chiaro alto come un uomo, i giunti a perno, la mascella che si apre, le guance
rosse dipinte, il costume da soldatino a meta', la spada di legno; quattro fili salgono e finiscono nel niente. Si muove a
scatti, un arto per volta, e mai quello che ti aspetti; per colpire i fili la tirano su, a braccia larghe, e la buttano addosso.
Quando muore i fili si spezzano, fa un inchino col capo, e cade a pezzi."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"legno": Rampa("brown", "tan", "cream"), "scuro": Rampa("brown_d", "brown", "tan"), "giacca": Rampa("red_d", "red", "pink"), "braghe": Rampa("blue_d", "blue", "cyan"), "oro": Rampa("orange_d", "amber", "yellow"), "cappello": Rampa("ink", "navy", "slate_d"), "spada": Rampa("brown_d", "brown", "tan"), "sangue": Rampa("brown_d", "brown", "tan")}
_P = dict(su=0.0, ball=(0, 0, 0, 0), testa=0.0, bocca=0.0, piega=0.0, lampo=False, x=0.0, spada=70, fili=1.0, sangue=0.0, pezzi=0.0, gamba=(0, 0), gin=(0, 0))


def _arto(tela, a, ang, l1, piega, l2, r, rampa, nome, punta=None):
    """Un arto a due pezzi coi perni: `ang` da 0 (giu') a 180 (su), verso destra positivo."""
    t1, t2 = np.radians(ang), np.radians(ang + piega)
    m = (a[0] + np.sin(t1) * l1, a[1] + np.cos(t1) * l1)
    z = (m[0] + np.sin(t2) * l2, m[1] + np.cos(t2) * l2)
    segmento(tela, a, m, r, r * 0.85, rampa, nome)
    segmento(tela, m, z, r * 0.85, r * 0.75, R["legno"], nome + "b")
    L.punto(tela, m[0], m[1], r * 0.75, R["scuro"], nome + "p")
    return z


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1
    if p["pezzi"]:                                     # smontata: i pezzi a terra, la testa guarda in su
        k = p["pezzi"]
        for i, (dx, r, rampa, l) in enumerate(((-15, 2.4, "giacca", 7), (13, 2.2, "legno", 8), (-6, 2.4, "braghe", 8), (17, 2.0, "legno", 5), (4, 3.6, "giacca", 5))):
            z = (cx + dx * (0.5 + 0.5 * k), y0 - 1 - (1 - k) * (14 - i * 2))
            segmento(tela, z, (z[0] + l * np.cos(i), z[1] + 1.5 * np.sin(i * 2)), r, r * 0.8, R[rampa], f"pz{i}")
            L.punto(tela, z[0], z[1], 1.2, R["scuro"], f"pp{i}")
        hx, hy = cx - 1, y0 - 6 - (1 - k) * 12
        L.punto(tela, hx, hy, 5.2, R["legno"], "testa")
        for e in (-1, 1):
            L.riga(tela, (hx + e * 2 - 0.8, hy - 1), (hx + e * 2 + 0.8, hy - 1), 0.6, "ink", "testa")
            L.punto(tela, hx + e * 3.2, hy + 1, 0.9, None, "testa", "red", separa=False)
        L.riga(tela, (hx - 1.6, hy + 2.4), (hx + 1.6, hy + 2.4), 0.6, "red_d", "testa")
        segmento(tela, (cx + 8, y0 + 1), (cx + 21, y0 + 1), 1.0, 0.6, R["spada"], "spada")
        for i in range(4):                             # i fili che ricadono
            L.riga(tela, (cx - 14 + i * 9, y0 - 2 - (1 - k) * 26), (cx - 10 + i * 9, y0 + 1 - (1 - k) * 12), 0.4, "grey_l", f"filo{i}", separa=False)
        return
    bac = np.array([cx, y0 - 13 - p["su"]])
    inc = p["piega"] * (s or 0) * 8
    giu = p["piega"] * (3 if not s else abs(p["piega"]) * 1.5)
    spa = bac + np.array([inc, -13 + giu])
    capo = spa + np.array([inc * 0.4 + u[0] * 0.8, -7.5 + giu * 0.6])
    w = 5.4 if not s else 3.2
    dietro = v.dir == "up"
    # i fili, dal niente ai polsi, alla testa e alle ginocchia
    b = [p["ball"][i] for i in range(4)]
    mani = {}
    for k in ((-1, 1) if not s else (-u[0], u[0])):    # gambe
        i = 0 if k < 0 else 1
        z = _arto(tela, (cx + k * (2.6 if not s else 0.8), bac[1]), p["gamba"][i] * (u[0] if s else k), 6.4, p["gin"][i] * (-u[0] if s else -k), 6.0, 2.0, R["braghe"], f"gamba{k}")
        segmento(tela, z, (z[0] + (u[0] * 2.6 if s else k * 0.8), z[1] + 0.6), 1.7, 1.4, R["cappello"], f"piede{k}")
    segmento(tela, tuple(bac), tuple(spa), w * 0.86, w, R["giacca"], "busto", tappi=False)
    segmento(tela, (bac[0] - w * 0.8, bac[1]), (bac[0] + w * 0.8, bac[1]), 1.6, 1.6, R["cappello"], "cintura")
    if not dietro:
        for i in range(3):
            t = 0.25 + i * 0.25
            q = bac * (1 - t) + spa * t + np.array([u[0] * 1.2, 0])
            L.riga(tela, (q[0] - (3 if not s else 0.8), q[1]), (q[0] + (3 if not s else 0.8), q[1]), 0.6, "yellow", "busto")
    for k in ((-1, 1) if not s else (-u[0], u[0])):    # braccia
        i = 2 if k < 0 else 3
        z = _arto(tela, (spa[0] + k * (w + 0.4 if not s else 0.6), spa[1] + 1.5), b[i] * (u[0] if s else k), 6.0, (18 + 0.25 * b[i]) * (u[0] if s else k), 5.6, 1.9, R["giacca"], f"braccio{k}")
        L.punto(tela, z[0], z[1], 1.9, R["legno"], f"mano{k}")
        mani[k] = z
    km = u[0] if s else -1
    m = mani[km]
    a = np.radians(p["spada"])
    d = (np.cos(a) * (u[0] if s else -0.5), -np.sin(a) if v.dir != "down" or p["spada"] > 0 else -np.sin(a))
    n = max(np.hypot(*d), 1e-6)
    d = (d[0] / n, d[1] / n)
    fine = (min(max(m[0] + d[0] * 17, 4), tela.w - 5), min(max(m[1] + d[1] * 17, 4), tela.h - 5))
    segmento(tela, m, fine, 1.5, 0.7, R["spada"], "spada")
    e = (m[0] + d[0] * 3, m[1] + d[1] * 3)
    segmento(tela, (e[0] - d[1] * 3, e[1] + d[0] * 3), (e[0] + d[1] * 3, e[1] - d[0] * 3), 0.9, 0.9, R["oro"], "elsa")
    tx = capo[0] + np.sin(np.radians(p["testa"])) * 3  # la testa col cappello da soldatino
    ty = capo[1]
    L.punto(tela, tx, ty, 5.4, R["legno"], "testa")
    if not dietro:
        if s:
            segmento(tela, (tx + u[0] * 4.4, ty + 0.4), (tx + u[0] * 7, ty + 1), 1.4, 0.8, R["legno"], "naso")
        for q in ((-1, 1) if not s else (0.6 * u[0],)):
            L.punto(tela, tx + q * 2.2, ty - 0.6, 1.1, None, "testa", "ink" if not p["lampo"] else "yellow", separa=False)
            L.punto(tela, tx + q * 3.4, ty + 1.8, 1.0, None, "testa", "red", separa=False)
            if p["lampo"]:
                L.lampo(tela, tx + q * 2.2, ty - 0.6, f"lampo{q}", 0.8)
        L.riga(tela, (tx - (2 if not s else 0) + u[0], ty + 2.6), (tx + 2 * (1 if not s else 0) + u[0] * 3, ty + 2.6), 0.5, "brown_d", "testa")
        if p["bocca"]:
            segmento(tela, (tx - (1.8 if not s else -u[0]), ty + 4.6 + 2 * p["bocca"]), (tx + (1.8 if not s else u[0] * 3), ty + 4.6 + 2 * p["bocca"]), 1.4, 1.4, R["legno"], "mascella")
            L.riga(tela, (tx - (1.6 if not s else -u[0]), ty + 3.2 + p["bocca"]), (tx + (1.6 if not s else u[0] * 2.6), ty + 3.2 + p["bocca"]), 0.6 + 0.6 * p["bocca"], "ink", "gola")
    segmento(tela, (tx - 4, ty - 4), (tx + 4, ty - 4), 1.6, 1.6, R["cappello"], "cappello")
    segmento(tela, (tx, ty - 5), (tx, ty - 9), 3.6, 3.0, R["cappello"], "cappello", uniti=("cappello",), tappi=False)
    segmento(tela, (tx, ty - 9), (tx + 1, ty - 12), 1.3, 0.6, R["giacca"], "pennacchio")
    if p["fili"] > 0:
        for i, q in enumerate(((tx, ty - 8), mani[-1 if not s else -u[0]], mani[1 if not s else u[0]])):
            L.riga(tela, q, (q[0] + (cx - q[0]) * 0.5 * p["fili"], q[1] + (3 - q[1]) * p["fili"]), 0.35, "grey_l", f"filo{i}", separa=False)
    L.gocce(tela, spa[0], spa[1] + 6, p["sangue"], R["sangue"])


_B = dict(_P, ball=(0, 0, 14, 14), gamba=(6, 6))
ANIM = {
    # un arto per volta, a scatti
    "idle": _mosse.serie(_B, [dict(ball=b, testa=t, gamba=q, bocca=m) for b, t, q, m in (((0, 0, 14, 14), 0, (6, 6), 0), ((0, 0, 14, 80), 0, (6, 6), 0), ((0, 0, 14, 80), 40, (6, 6), 0.6), ((0, 0, 60, 14), 40, (30, 6), 0), ((0, 0, 60, 14), -30, (6, 6), 0.6), ((0, 0, 14, 14), -30, (6, 6), 0))], True),
    "walk": _mosse.serie(_B, [dict(su=2 + 1.6 * abs(np.sin(i * np.pi / 4)), gamba=(46 * np.sin(i * np.pi / 4) + 4, -46 * np.sin(i * np.pi / 4) + 4), gin=(40 * max(0, np.sin(i * np.pi / 4)), 40 * max(0, -np.sin(i * np.pi / 4))), ball=(0, 0, 30 + 40 * (i % 4 < 2), 30 + 40 * (i % 4 >= 2)), testa=30 * np.sin(i * np.pi / 2), piega=0.15) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(su=2, ball=(0, 0, 90, 90), spada=110, lampo=True, bocca=0.5), dict(su=3, ball=(0, 0, 130, 130), spada=120, lampo=True, bocca=1, gamba=(20, 20), gin=(40, 40)), dict(su=4, ball=(0, 0, 150, 150), spada=130, lampo=True, bocca=1.2, gamba=(30, 30), gin=(60, 60), piega=-0.3), dict(su=3.4, ball=(0, 0, 155, 155), spada=135, lampo=True, bocca=1.3, gamba=(34, 34), gin=(66, 66), piega=-0.35)], False),
    "attack": _mosse.serie(_B, [dict(su=4, ball=(0, 0, 120, 120), spada=60, bocca=1.2, piega=0.3, x=1, gamba=(20, -20)), dict(su=2, ball=(0, 0, 80, 80), spada=-10, bocca=1, piega=0.8, x=3, gamba=(40, -36)), dict(su=0, ball=(0, 0, 60, 60), spada=-40, bocca=0.6, piega=1.0, x=4, gamba=(44, -40), gin=(10, 0)), dict(su=0, ball=(0, 0, 54, 54), spada=-46, piega=1.0, x=4, gamba=(44, -40), gin=(10, 0)), dict(su=0, ball=(0, 0, 40, 30), spada=20, piega=0.4, x=2, gamba=(20, -10)), dict()], False),
    "stagger": _mosse.serie(_B, [dict(piega=-0.8, x=-2, ball=(0, 0, 120, 60), sangue=0.9, bocca=1.2, testa=60), dict(piega=-0.6, x=-3, su=-2, ball=(0, 0, 10, 130), sangue=1.4, bocca=1.0, testa=-70, gamba=(50, 10), gin=(80, 20)), dict(piega=-0.4, x=-2, su=-2, ball=(0, 0, 90, 10), testa=50, gamba=(40, 10), gin=(70, 20), bocca=0.6), dict(piega=-0.1, x=-1, ball=(0, 0, 20, 20))], False),
    # i fili si spezzano: ringrazia, e cade a pezzi
    "death": _mosse.serie(_B, [dict(piega=-0.8, ball=(0, 0, 130, 130), sangue=1.3, bocca=1.3), dict(piega=-0.2, ball=(0, 0, 40, 40), fili=0.6, bocca=0.4, su=-1), dict(piega=0.2, ball=(0, 0, 14, 14), fili=0.25, testa=0), dict(piega=0.7, ball=(0, 0, -10, 60), fili=0.0, bocca=0.4), dict(piega=0.9, ball=(0, 0, -16, 66), fili=0.0, bocca=0.4), dict(pezzi=0.15), dict(pezzi=0.55), dict(pezzi=0.85), dict(pezzi=1.0), dict(pezzi=1.0)], False),
}
