"""Alberi, rocce e resti del mondo (US-8C19), a griglia, 64 px per casella: prendono il posto dei disegni 3D del generatore con le
stesse chiavi di mondo.json (tree_oak_leaf_3_1p1, rock_stone_light_2, ...), cosi' la mappa non cambia. Sei piante per specie, ognuna
col suo portamento e qualche sorpresa (un nido, un cuore inciso, un corvo, i funghi che fanno luce); nella modalita' cupa le
chiome sono piu' rade e pendono i licheni. L'ombra a terra e' l'unica cosa trasparente."""
import re

import numpy as np
from PIL import Image

from .case import K, Casa
from .figure import _libera as L
from .pixel import LUCE, Rampa, colore, segmento

VERDI = {"leaf": Rampa("green_d", "green_m", "green"), "leaf_dark": Rampa("teal_d", "green_d", "green_m"), "leaf_olive": Rampa("teal_d", "green_d", "grey"), "leaf_light": Rampa("green_m", "green", "yellow")}
TRONCO = Rampa("brown_dd", "brown_d", "brown")
SECCO = Rampa("brown_d", "brown", "tan")
CHIARO = Rampa("slate_d", "slate", "grey")


def _d(larg, alto, seme):
    d = Casa(larg, 1, muro=int(alto), sopra=0, seme=seme * 13 + 5)
    d.r = np.random.RandomState(seme * 31 + 7)
    return d


def _ciuffo(d, cx, cy, r, k, nome, sch=0.86, grana=0.55, uniti=()):
    """Una massa di foglie: tonda col bordo frastagliato, tre toni a macchie di foglia, luce in alto a sinistra."""
    X, Y = d.X + 0.5 - cx, (d.Y + 0.5 - cy) / sch
    a = np.arctan2(Y, X)
    f = d.r.rand(3) * 6.28
    bordo = r * (1 + 0.07 * np.sin(5 * a + f[0]) + 0.05 * np.sin(9 * a + f[1]) + 0.035 * np.sin(17 * a + f[2]))
    q = np.hypot(X, Y)
    m = q <= bordo + (d._dado(d.X // 3, d.Y // 3) - 0.5) * 3
    n = np.clip(q / np.maximum(bordo, 1), 0, 1)
    nx, ny = X / max(r, 1), Y / max(r, 1)
    l = nx * LUCE[0] + ny * LUCE[1] + np.sqrt(np.clip(1 - n * n, 0, 1)) * LUCE[2]
    l = l + (d._dado(d.X // 4 + d.Y // 9, d.Y // 3) - 0.5) * grana + (d._dado(d.X // 2, d.Y // 2) - 0.5) * 0.2
    d.posa(m, d._tre(k, l < 0.02, l > 0.62), nome, uniti=uniti)
    for _ in range(int(r / 4)):                        # foglie singole: piccole virgole chiare e scure
        t, z = d.r.rand() * 6.28, np.sqrt(d.r.rand()) * r * 0.86
        x, y = cx + np.cos(t) * z, cy + np.sin(t) * z * sch
        i = 2 if y < cy else 0
        segmento(d.t, (x, y), (x + 2.6, y + 1.2), 0.9, 0.5, None, nome, separa=False, colore_fisso=k.toni[i])


def _tronco(d, pts, w0, w1, k, nome="tronco", radici=3):
    """Il fusto lungo `pts` (dal basso), largo da w0 a w1, con la corteccia a solchi e le radici."""
    n = len(pts) - 1
    terra = pts[0][1]
    pts = [(pts[0][0], terra - w0 * 0.75), *pts[1:]]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        segmento(d.t, p, q, w0 + (w1 - w0) * i / n, w0 + (w1 - w0) * (i + 1) / n, k, nome, uniti=(nome,))
    for i in range(radici):
        e = (i - (radici - 1) / 2) / max(1, (radici - 1) / 2) if radici > 1 else 0
        segmento(d.t, (pts[0][0] + e * w0 * 0.5, terra - w0 * 0.8), (pts[0][0] + e * w0 * 1.9, terra + 1 - abs(e)), w0 * 0.55, w0 * 0.2, k, nome, uniti=(nome,))
    for i, (p, q) in enumerate(zip(pts, pts[1:])):     # i solchi
        for j in range(3):
            t0 = d.r.rand() * 0.6
            o = (j - 1) * (w0 + (w1 - w0) * i / n) * 0.5
            a = (p[0] + (q[0] - p[0]) * t0 + o, p[1] + (q[1] - p[1]) * t0)
            b = (p[0] + (q[0] - p[0]) * (t0 + 0.35) + o, p[1] + (q[1] - p[1]) * (t0 + 0.35))
            segmento(d.t, a, b, 0.7, 0.6, None, nome, separa=False, colore_fisso=k.toni[0])


def _ramo(d, p, a, l, w, k, nome, giri=3):
    """Un ramo che si biforca, per gli alberi secchi."""
    q = (p[0] + np.cos(a) * l, p[1] - np.sin(a) * l)
    segmento(d.t, p, q, w, w * 0.62, k, nome, uniti=(nome,))
    if giri and l > 7:
        for e in (-1, 1):
            if d.r.rand() < 0.88:
                _ramo(d, q, a + e * d.r.uniform(0.3, 0.75), l * d.r.uniform(0.58, 0.8), w * 0.64, k, nome, giri - 1)
    return q


def _fungo(d, x, y, s, luce=False):
    segmento(d.t, (x, y), (x, y - 5 * s), 1.6 * s, 1.4 * s, K["calce"], f"gf{x:.0f}{y:.0f}")
    segmento(d.t, (x - 2.4 * s, y - 6 * s), (x + 2.4 * s, y - 6 * s), 2.6 * s, 2.6 * s, K["azzurro"] if luce else K["rosso"], f"cf{x:.0f}{y:.0f}")
    L.riga(d.t, (x - 1 * s, y - 7 * s), (x - 1 * s, y - 7 * s), 0.8, "white", f"cf{x:.0f}{y:.0f}")


def oak(seme, s, k, cupo):
    d = _d(4, 190 * s, seme)
    b, cx = d.terra_y, d.cx
    piega = (d.r.rand() - 0.5) * 22
    top = b - 74 * s
    _tronco(d, [(cx, b - 3), (cx + piega * 0.3, b - 36 * s), (cx + piega, top)], 11 * s, 7.5 * s, TRONCO)
    for e in (-1, 1):
        segmento(d.t, (cx + piega * 0.6, b - 54 * s), (cx + e * 34 * s, b - 88 * s), 5 * s, 3 * s, TRONCO, "tronco", uniti=("tronco",))
    cy = b - 112 * s
    posti = [(-38, 14, 30), (38, 12, 31), (-20, -22, 33), (24, -26, 32), (0, 20, 32), (-2, -4, 34)]
    if cupo:
        posti = [q for i, q in enumerate(posti) if (i + seme) % 3 != 0]
        for e in (-1, 1):
            _ramo(d, (cx + piega, top), 1.57 + e * 0.6, 40 * s, 4 * s, TRONCO, "tronco", 3)
    for i, (dx, dy, r) in enumerate(posti):
        _ciuffo(d, cx + piega * 0.6 + (dx + d.r.randint(-6, 7)) * s, cy + (dy + d.r.randint(-5, 6)) * s, r * s * d.r.uniform(0.92, 1.1), k, f"c{i}")
    if cupo:
        _licheni(d, cx, cy, 46 * s, 5)
    elif seme == 1:                                    # mele
        for i in range(7):
            L.punto(d.t, cx - 44 * s + i * 14 * s, cy - 14 * s + (i * 17 % 40) * s, 3.6, K["rosso"], f"mela{i}")
    elif seme == 3:                                    # un nido con le uova
        x, y = cx + 30 * s, cy + 32 * s
        segmento(d.t, (x - 7, y), (x + 7, y), 4.4, 4.4, K["legno_c"], "nido")
        for e in (-4, 0, 4):
            L.punto(d.t, x + e, y - 4, 2.4, K["azzurro"], f"uovo{e}")
    elif seme == 5:                                    # un cuore inciso nella corteccia
        d.foto(["#.#", "###", ".#."], int(cx - 3), int(b - 32 * s), {"#": "tan"}, "cuore", k=2, separa=False)
    elif seme == 4:                                    # fiori bianchi
        for i in range(16):
            t, z = d.r.rand() * 6.28, np.sqrt(d.r.rand())
            L.punto(d.t, cx + np.cos(t) * z * 50 * s, cy + np.sin(t) * z * 38 * s, 2.0, None, f"c{i % 6}", "white" if i % 3 else "pink", separa=False)
    return d, 46 * s


def _licheni(d, cx, cy, r, n):
    for i in range(n):
        x = cx - r + 2 * r * (i + 0.5) / n
        y = cy + 14 + d.r.randint(0, 16)
        for j in range(3):
            segmento(d.t, (x + j * 2.4, y), (x + j * 2.4 + d.r.randint(-1, 2), y + 14 + d.r.randint(0, 14)), 1.2, 0.5, K["grigio"], f"lic{i}", uniti=(f"lic{i}",))


def gigante(seme, s, k, cupo):
    """Un albero vecchio come la Valle: radici come muri, una cavita', liane, funghi che fanno luce."""
    d = _d(5, 230 * s, seme)
    b, cx = d.terra_y, d.cx
    _tronco(d, [(cx, b - 4), (cx + (seme % 3 - 1) * 4, b - 40 * s), (cx + (seme % 2) * 6 - 3, b - 124 * s)], 21 * s, 12 * s, TRONCO, radici=5)
    for e in (-1, 1):
        segmento(d.t, (cx, b - 86 * s), (cx + e * 52 * s, b - 122 * s), 8 * s, 4 * s, TRONCO, "tronco", uniti=("tronco",))
    if seme % 2 == 0:                                  # la cavita', con due occhi se e' notte da sempre
        L.punto(d.t, cx + 2, b - 40 * s, 8 * s, None, "tronco", "ink", separa=False)
        segmento(d.t, (cx + 2, b - 48 * s), (cx + 2, b - 30 * s), 6 * s, 7 * s, None, "tronco", separa=False, colore_fisso=colore("ink"))
        for e in (-3, 3):
            L.riga(d.t, (cx + 2 + e * s, b - 41 * s), (cx + 2 + e * s, b - 41 * s), 1.3, "yellow", "tronco")
    cy = b - 142 * s
    posti = [(-62, 24, 34), (62, 22, 35), (-46, -10, 40), (48, -14, 40), (-14, -38, 42), (22, -36, 40), (-24, 33, 38), (26, 35, 38), (0, 0, 42)]
    if cupo:
        posti = [q for i, q in enumerate(posti) if (i * 2 + seme) % 5 > 1]
        for e in (-0.7, 0, 0.7):
            _ramo(d, (cx, b - 94 * s), 1.57 + e, 58 * s, 6.5 * s, TRONCO, "tronco", 3)
    for i, (dx, dy, r) in enumerate(posti):
        _ciuffo(d, cx + (dx + d.r.randint(-7, 8)) * s, cy + (dy + d.r.randint(-6, 7)) * s, r * s * d.r.uniform(0.94, 1.08), k, f"c{i}")
    for i in range(4 + seme % 3):                      # le liane
        x = cx + (-66 + i * 26 + d.r.randint(-6, 7)) * s
        y, l = cy + 40 * s, (26 + d.r.randint(0, 44)) * s
        for j in range(int(l // 6)):
            q = (x + np.sin(j * 0.9 + i) * 2, y + j * 6)
            segmento(d.t, q, (x + np.sin((j + 1) * 0.9 + i) * 2, y + j * 6 + 6), 1.1, 1.1, K["foglia"] if not cupo else K["grigio"], f"liana{i}", uniti=(f"liana{i}",))
            if j % 2:
                segmento(d.t, q, (q[0] + (4 if j % 4 == 1 else -4), q[1] + 2), 1.6, 0.6, K["foglia"] if not cupo else K["grigio"], f"liana{i}", uniti=(f"liana{i}",))
    if seme in (1, 4) or cupo:
        for i, (dx, dy) in enumerate(((-24, -2), (-31, -1), (26, -3), (20, -26))):
            _fungo(d, cx + dx * s, b + dy * s, 1.1 - 0.15 * (i % 2), luce=True)
    return d, 70 * s


def pine(seme, s, k, cupo):
    d = _d(3, 200 * s, seme)
    b, cx = d.terra_y, d.cx
    _tronco(d, [(cx, b - 3), (cx, b - 30 * s), (cx, b - 150 * s)], 7 * s, 3 * s, TRONCO)
    n = 6 + seme % 2
    for i in range(n):                                 # i palchi, dal basso
        t = i / (n - 1)
        y = b - (24 + t * 128) * s
        w = (50 - 38 * t + d.r.randint(-4, 5)) * s
        h = (40 - 12 * t) * s
        if cupo and (i + seme) % 4 == 1:
            for e in (-1, 1):
                segmento(d.t, (cx, y - 8), (cx + e * w * 0.8, y + 2), 2.2, 0.7, TRONCO, f"p{i}", uniti=(f"p{i}",))
            continue
        punte = int(5 + (1 - t) * 6)
        orlo = []
        for j in range(punte * 2 + 1):
            u = -1 + j / punte
            orlo.append((cx + u * w, y + (4 - 7 * abs(u) if j % 2 == 0 else -5 - 7 * abs(u)) + 6 * (1 - u * u)))
        m = d.poli((cx, y - h), *orlo[::-1])
        q = (d.X - cx) / max(w, 1)
        aghi = d._dado(d.X // 2, (d.Y + np.abs(d.X - cx) // 2) // 5)
        d.posa(m, d._tre(k, (q > 0.35) & (aghi < 0.75) | (aghi < 0.2) | (d.Y > y - 3), (q < -0.1) & (aghi > 0.5) | (aghi > 0.93)), f"p{i}")
    segmento(d.t, (cx, b - 162 * s), (cx, b - 180 * s), 2.6, 0.7, k, "cima")
    if seme in (0, 3) and not cupo:                    # le pigne
        for i in range(5):
            L.punto(d.t, cx + (-24 + i * 12) * s, b - (38 + (i * 37 % 70)) * s, 2.8, SECCO, f"pigna{i}")
    if seme == 5:                                      # un gufo
        x, y = cx + 8 * s, b - 96 * s
        segmento(d.t, (x, y), (x, y - 9), 7, 6.4, TRONCO, "gufo")
        segmento(d.t, (x, y + 1), (x, y - 5), 3.6, 3.4, K["carta"], "gufo", separa=False)
        L.punto(d.t, x, y - 15, 8, TRONCO, "gufo", uniti=("gufo",))
        for e in (-1, 1):
            segmento(d.t, (x + e * 5, y - 20), (x + e * 8, y - 27), 2.6, 0.7, TRONCO, "gufo", uniti=("gufo",))
            L.punto(d.t, x + e * 3.4, y - 16, 3, None, "gufo", "yellow", separa=False)
            L.punto(d.t, x + e * 3.4, y - 16, 1.2, None, "gufo", "ink", separa=False)
        L.riga(d.t, (x, y - 13), (x, y - 11), 0.9, "amber", "gufo")
    return d, 40 * s


def cipresso(seme, s, k, cupo):
    d = _d(2, 200 * s, seme)
    b, cx = d.terra_y, d.cx
    _tronco(d, [(cx, b - 2), (cx, b - 24 * s)], 6 * s, 5 * s, TRONCO)
    h, w = (158 + d.r.randint(-8, 12)) * s, (19 + seme % 3) * s
    t = np.clip((b - 16 * s - d.Y) / h, 0, 1)
    mezza = w * np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.8 * (1 + 0.1 * np.sin(d.Y / 5.0 + seme)) + (d._dado(d.X // 2, d.Y // 4) - 0.5) * 3
    pend = np.sin(t * 2.2) * (seme % 3 - 1) * 6
    u = (d.X - cx - pend) / np.maximum(mezza, 1)
    m = (np.abs(u) <= 1) & (d.Y < b - 14 * s) & (d.Y > b - 16 * s - h)
    fiamme = np.sin((d.Y + d.X * 1.6) / 6.0 + np.sin(d.Y / 17.0) * 2)
    d.posa(m, d._tre(k, (u > 0.35) & (fiamme < 0.6) | (fiamme < -0.7), (u < 0.1) & (fiamme > 0.45)), "chioma")
    if cupo:
        for i in range(3):
            segmento(d.t, (cx, b - (60 + i * 30) * s), (cx + (14 if i % 2 else -14) * s, b - (72 + i * 30) * s), 1.8, 0.6, SECCO, f"r{i}")
    elif seme % 2:
        for i in range(7):
            L.punto(d.t, cx + ((i * 11 % 24) - 12) * s, b - (40 + i * 17) * s, 2.2, SECCO, f"coc{i}")
    return d, 22 * s


def ulivo(seme, s, k, cupo):
    """Tronco che si attorciglia su se stesso, foglie d'argento."""
    k = Rampa("green_d", "green_m", "grey_l") if seme % 2 else Rampa("teal_d", "green_d", "grey")
    d = _d(4, 150 * s, seme)
    b, cx = d.terra_y, d.cx
    v = 1 if seme % 2 else -1
    _tronco(d, [(cx, b - 3), (cx + v * 7 * s, b - 22 * s), (cx - v * 4 * s, b - 42 * s), (cx + v * 9 * s, b - 62 * s)], 12 * s, 6 * s, CHIARO if cupo else SECCO, radici=4)
    segmento(d.t, (cx - v * 3 * s, b - 38 * s), (cx - v * 30 * s, b - 68 * s), 5.6 * s, 3 * s, CHIARO if cupo else SECCO, "tronco", uniti=("tronco",))
    segmento(d.t, (cx + v * 3 * s, b - 40 * s), (cx - v * 2 * s, b - 14 * s), 1.4, 1.2, None, "tronco", separa=False, colore_fisso=(CHIARO if cupo else SECCO).toni[0])
    cy = b - 86 * s
    for i, (dx, dy, r) in enumerate(((-34, 8, 21), (32, 6, 22), (-14, -10, 24), (16, -12, 23), (0, 10, 20))):
        if cupo and (i + seme) % 3 == 0:
            continue
        _ciuffo(d, cx + (dx + d.r.randint(-5, 6)) * s, cy + (dy + d.r.randint(-4, 5)) * s, r * s, k, f"c{i}", sch=0.72, grana=0.9)
    if not cupo and seme != 2:
        for i in range(12):
            t, z = d.r.rand() * 6.28, np.sqrt(d.r.rand())
            segmento(d.t, (cx + np.cos(t) * z * 44 * s, cy + np.sin(t) * z * 20 * s), (cx + np.cos(t) * z * 44 * s, cy + np.sin(t) * z * 20 * s + 1.4), 1.5, 1.5, None, f"c{i % 5}", separa=False, colore_fisso=colore("purple_d"))
    return d, 42 * s


def _fronda(d, x, y, a, l, k, nome, cade=0.9, folte=9, seghe=True):
    """Una foglia lunga ad arco con le fogliette ai lati."""
    pts = []
    for i in range(folte + 1):
        t = i / folte
        pts.append((x + np.cos(a) * l * t, y - np.sin(a) * l * t * (1 - 0.2 * t) + cade * l * 0.55 * t * t))
    for p, q in zip(pts, pts[1:]):
        segmento(d.t, p, q, 1.8, 1.4, k, nome, uniti=(nome,))
    for i in range(1, folte + 1):
        p, q = pts[i - 1], pts[i]
        u = np.array([q[0] - p[0], q[1] - p[1]])
        u = u / max(np.linalg.norm(u), 1e-6)
        n = np.array([-u[1], u[0]])
        t = i / folte
        w = l * 0.24 * np.sin(np.pi * (0.12 + 0.86 * t) ** 0.8)
        for e in (-1, 1):
            z = np.array(q) + (n * e * 0.86 + u * 0.55) * w
            segmento(d.t, q, tuple(z), 2.2, 0.6, k, nome, uniti=(nome,))
    return pts[-1]


def palm(seme, s, k, cupo):
    d = _d(4, 190 * s, seme)
    b, cx = d.terra_y, d.cx
    v = (seme % 3 - 1) * 16 * s
    n = 9
    pts = [(cx + v * np.sin(i / n * 1.4), b - 3 - i * 11.5 * s) for i in range(n + 1)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        segmento(d.t, p, q, (8.4 - i * 0.34) * s, (6.6 - i * 0.34) * s, SECCO if not cupo else CHIARO, f"anello{i}")
    x, y = pts[-1]
    k = Rampa("green_d", "green_m", "green") if seme % 2 and not cupo else Rampa("green_m", "green", "yellow") if not cupo else Rampa("teal_d", "green_d", "brown")
    for i, a in enumerate((2.75, 0.4, 3.3, -0.15, 2.2, 0.95, 1.57)):
        if cupo and (i + seme) % 4 == 0:
            continue
        _fronda(d, x, y - 3, a + d.r.uniform(-0.15, 0.15), (58 + d.r.randint(-6, 8)) * s, k, f"fronda{i}", cade=1.15 if i < 4 else 0.7)
    if seme != 4 and not cupo:
        for i, (dx, dy) in enumerate(((-7, 6), (6, 7), (0, 10))):
            L.punto(d.t, x + dx * s, y + dy * s, 5.4 * s, TRONCO, f"cocco{i}")
    return d, 26 * s


def felce(seme, s, k, cupo):
    """La felce arborea: un fusto peloso e una corona di fronde ad arco, col pastorale che si srotola in mezzo."""
    s *= 1.35
    d = _d(5, 130 * s, seme)
    b, cx = d.terra_y, d.cx
    h = (18 + (seme * 7) % 26) * s
    _tronco(d, [(cx, b - 2), (cx + (seme % 3 - 1) * 2, b - 8 - h)], 7.4 * s, 6 * s, TRONCO, radici=3)
    x, y = cx + (seme % 3 - 1) * 2, b - 10 - h
    k = VERDI["leaf"] if (seme % 3) and not cupo else VERDI["leaf_dark"]
    ang = [3.0, 0.14, 2.62, 0.52, 2.25, 0.9, 1.9, 1.24]
    for i, a in enumerate(ang[: 6 + seme % 3]):
        _fronda(d, x, y, a + d.r.uniform(-0.12, 0.12), (50 + d.r.randint(-7, 9)) * s, k if not (cupo and i % 3 == 0) else Rampa("brown_dd", "brown_d", "brown"), f"fronda{i}", cade=1.05 if i < 2 else 0.85, folte=8)
    t = np.linspace(0, 4.4, 15)                        # il pastorale
    pa = [(x + (6 - q * 1.1) * np.cos(q + 1.4) + 1, y - 24 * s - (6 - q * 1.1) * np.sin(q + 1.4)) for q in t]
    segmento(d.t, (x, y), pa[0], 1.7, 1.5, K["erba"], "pastorale")
    for p, q in zip(pa, pa[1:]):
        segmento(d.t, p, q, 1.5, 1.4, K["erba"], "pastorale", uniti=("pastorale",))
    if seme == 2:
        for e in (-1, 1):
            _fungo(d, cx + e * 13 * s, b, 0.9, luce=cupo)
    return d, 30 * s


def dead(seme, s, k, cupo):
    d = _d(4, 170 * s, seme)
    b, cx = d.terra_y, d.cx
    kr = CHIARO if (cupo or seme % 3 == 2) else TRONCO
    v = (seme % 3 - 1) * 7 * s
    _tronco(d, [(cx, b - 3), (cx + v * 0.4, b - 34 * s), (cx + v, b - 66 * s)], 9 * s, 5.4 * s, kr, radici=4)
    punte = [_ramo(d, (cx + v, b - 64 * s), 1.57 + a, d.r.uniform(24, 34) * s, 4.8 * s, kr, "tronco", 3) for a in (-0.62, 0.05, 0.66)]
    _ramo(d, (cx + v * 0.4, b - 38 * s), 2.7 if seme % 2 else 0.5, 22 * s, 3.4 * s, kr, "tronco", 2)
    if seme in (0, 3):                                 # il corvo che aspetta
        x, y = punte[2][0], punte[2][1] - 5
        segmento(d.t, (x - 5, y + 2), (x + 3, y - 2), 3.6, 4.4, K["nero"], "corvo")
        L.punto(d.t, x + 6, y - 7, 3.4, K["nero"], "corvo", uniti=("corvo",))
        segmento(d.t, (x + 8, y - 7), (x + 13, y - 6), 1.4, 0.5, K["grigio"], "becco")
        L.riga(d.t, (x + 7, y - 8), (x + 7, y - 8), 0.7, "red", "corvo")
    elif seme == 4:                                    # una corda, tagliata
        x, y = punte[0]
        segmento(d.t, (x, y), (x, y + 26 * s), 1.1, 1.1, K["tela"], "corda")
        segmento(d.t, (x, y + 26 * s), (x + 3, y + 30 * s), 1.4, 0.5, K["tela"], "corda", uniti=("corda",))
    elif seme == 1:
        for i in range(4):
            segmento(d.t, (cx - 6 * s, b - (12 + i * 11) * s), (cx - 14 * s, b - (13 + i * 11) * s), 3.0, 1.4, K["ottone"], f"mensola{i}")
    if cupo:
        _licheni(d, cx, b - 96 * s, 34 * s, 4)
    return d, 20 * s


# --- rocce e resti ---------------------------------------------------------------------------------------------------------
def _masso(d, cx, b, w, h, k, nome, seme):
    """Un masso a facce: il profilo spezzato, tre piani di luce, qualche crepa."""
    r = np.random.RandomState(seme)
    n = 8
    pts = [(cx - w, b)]
    for i in range(n):
        t = (i + 0.5) / n
        pts.append((cx - w + 2 * w * t + r.uniform(-0.05, 0.05) * w, b - h * np.sin(np.pi * t) ** 0.6 * r.uniform(0.84, 1.06)))
    pts.append((cx + w, b))
    m = d.poli(*pts)
    px = cx + w * r.uniform(-0.1, 0.25)
    chiaro = d.poli(pts[0], *pts[1:5], (px, b - h * 0.55), (cx - w * 0.3, b - h * 0.18))
    scuro = d.poli((px, b - h * 0.55), *pts[6:], (px + w * 0.1, b))
    v = d._dado(d.X // 3, d.Y // 3)
    d.posa(m, d._tre(k, scuro & (v < 0.9) | (v < 0.06), chiaro & (v > 0.12)), nome)
    for _ in range(2):
        x, y = cx + r.uniform(-0.5, 0.5) * w, b - h * r.uniform(0.35, 0.8)
        for _ in range(3):
            q = (x + r.uniform(-5, 5), y + r.uniform(3, 7))
            if q[1] > b - 4 or not m[int(q[1]), int(np.clip(q[0], 0, d.w - 1))]:
                break
            segmento(d.t, (x, y), q, 0.6, 0.6, None, nome, separa=False, colore_fisso=k.toni[0])
            x, y = q


def rock(seme, s, k, cupo):
    d = _d(1, 50, seme)
    b, cx = d.terra_y, d.cx
    kr = K["pietra_c"] if seme % 2 else Rampa("slate_d", "slate", "grey")
    _masso(d, cx, b, 20 + seme, 24 + (seme * 5) % 13, kr, "masso", seme + 3)
    if seme % 3 != 1:
        _masso(d, cx + (17 if seme % 2 else -17), b + 1, 10, 11, kr, "masso2", seme + 40)
    for i in range(3 + seme % 3):                      # il muschio e un ciuffo d'erba
        _ciuffo(d, cx - 12 + i * 8, b - 20 - (i % 2) * 5, 4.4, K["foglia"] if not cupo else K["grigio"], f"mu{i}", sch=0.6) if seme % 2 == 0 else segmento(d.t, (cx - 18 + i * 9, b + 1), (cx - 20 + i * 9, b - 8), 1.8, 0.5, K["foglia"], f"er{i}")
    return d, 22


def scoglio(seme, s, k, cupo):
    d = _d(2, 70 * s, seme)
    b, cx = d.terra_y - 4, d.cx
    kr = Rampa("slate_d", "slate", "grey")
    _masso(d, cx + 4, b, 34 * s, (34 + seme * 4) * s, kr, "masso", seme + 60)
    _masso(d, cx - 26 * s, b + 2, 15 * s, 17 * s, kr, "masso2", seme + 80)
    m = (d.Y > b - 7) & d.t.a                          # la parte bagnata e le alghe
    d.ombra(m)
    for i in range(9):
        L.punto(d.t, cx - 42 * s + i * 10.5 * s, b + 1 + (i % 2) * 2, 4 + (i * 3 % 4), K["bianco"], f"schiuma{i % 2}", uniti=("schiuma0", "schiuma1"))
    if seme % 3 == 0:                                  # un cormorano ad asciugare
        x, y = cx + 6, b - (36 + seme * 4) * s
        segmento(d.t, (x, y), (x, y - 9), 4, 3, K["nero"], "uccello")
        for e in (-1, 1):
            segmento(d.t, (x, y - 8), (x + e * 13, y - 3), 2.8, 1.0, K["nero"], "uccello", uniti=("uccello",))
        segmento(d.t, (x, y - 10), (x + 2, y - 17), 1.8, 1.6, K["nero"], "uccello", uniti=("uccello",))
        segmento(d.t, (x + 2, y - 18), (x + 8, y - 18), 1.4, 0.6, K["ottone"], "becco")
    return d, 0


def ossa(seme, s, k, cupo):
    """La gabbia di una bestia grande, mezza sepolta; o il suo cranio."""
    d = _d(2, 60, seme)
    b, cx = d.terra_y, d.cx
    o = K["carta"]
    if seme % 3 == 2:
        _ciuffo(d, cx, b - 18, 19, o, "cranio", sch=0.8, grana=0.2)
        segmento(d.t, (cx + 12, b - 10), (cx + 30, b - 4), 9, 6, o, "cranio", uniti=("cranio",))
        for q, r in (((cx + 4, b - 20), 5.4), ((cx + 26, b - 8), 2.2)):
            L.punto(d.t, *q, r, None, "cranio", "ink", separa=False)
        for e, z in ((-14, -26), (4, -10)):
            segmento(d.t, (cx + e, b - 32), (cx + z - 8, b - 50), 4, 0.8, o, f"corno{e}")
    else:
        segmento(d.t, (cx - 34, b - 6), (cx + 34, b - 10), 2.6, 2.0, o, "spina")
        for i in range(6):
            x = cx - 30 + i * 11
            h = 34 - abs(i - 2) * 5
            p0 = None
            for t in np.linspace(0, 1, 8):
                q = (x + 11 * np.sin(t * np.pi * 0.9), b - 6 - h * t)
                if p0:
                    segmento(d.t, p0, q, 2.4 - t, 2.2 - t, o, f"cos{i}", uniti=(f"cos{i}",))
                p0 = q
        if seme % 2:
            for i in range(3):
                segmento(d.t, (cx - 20 + i * 18, b + 1), (cx - 22 + i * 18, b - 9), 1.8, 0.5, K["foglia"], f"er{i}")
    return d, 32


def spada(seme, s, k, cupo):
    """Una spada grande come un uomo, piantata: la ruggine e i fiori la tengono in piedi."""
    d = _d(1, 90, seme)
    b, x = d.terra_y, d.cx
    v = (-7, 5, 9, -4, 3, -9)[seme % 6]
    _masso(d, x, b + 1, 17, 11, K["pietra_c"], "zolla", seme + 5)
    segmento(d.t, (x, b - 8), (x + v, b - 58), 4.4, 4.2, K["ferro"], "lama")
    segmento(d.t, (x + v * 0.3, b - 16), (x + v * 0.96, b - 56), 0.9, 0.9, K["grigio"], "lama", separa=False)
    for i in range(3):
        L.punto(d.t, x + v * (0.3 + i * 0.22) + (i % 2) * 2 - 1, b - 22 - i * 11, 1.5, None, "lama", "rust", separa=False)
    segmento(d.t, (x + v - 13, b - 60), (x + v + 13, b - 59), 2.6, 2.6, K["rame"], "guardia")
    segmento(d.t, (x + v, b - 62), (x + v * 1.2, b - 78), 2.6, 2.4, K["legno"], "elsa")
    L.punto(d.t, x + v * 1.22, b - 81, 4, K["rame"], "pomo")
    for i in range(3):
        L.punto(d.t, x - 10 + i * 9, b - 9, 2.4, K["rosso"] if seme % 2 else K["ottone"], f"fiore{i}")
    return d, 18


def stendardo(seme, s, k, cupo):
    d = _d(2, 170, seme)
    b, x = d.terra_y, d.cx - 18
    _masso(d, x, b + 1, 20, 12, K["pietra_c"], "zolla", 9)
    segmento(d.t, (x, b - 6), (x + 5, b - 168), 3.6, 2.6, K["legno"], "asta")
    segmento(d.t, (x + 5, b - 168), (x + 5, b - 180), 3.4, 0.6, K["rame"], "punta")
    segmento(d.t, (x - 6, b - 156), (x + 66, b - 160), 2.4, 2.0, K["legno"], "traversa")
    L.pezza(d.t, [(x, b - 154), (x + 62, b - 158), (x + 60, b - 96), (x + 48, b - 112), (x + 42, b - 72), (x + 30, b - 98), (x + 18, b - 60), (x + 10, b - 90), (x + 2, b - 80)], K["mattone"], "drappo")
    d.posa(d.ell(x + 31, b - 130, 14, 14) & ~d.ell(x + 37, b - 134, 12, 12), d._tre(K["ottone"], d.X > x + 36, d.X < x + 26), "stemma")
    for q, r in (((x + 48, b - 142), 4), ((x + 14, b - 108), 3)):
        L.punto(d.t, *q, r, None, "drappo", "ink", separa=False)
    return d, 20


def trono(seme, s, k, cupo):
    """Il trono del Gigante: alto come una casa di tre piani, scolpito nella vetta. La spalliera e' spaccata, e dietro la crepa c'e'
    il tramonto che non finisce; sui gradini le spade dei cent'anni di guardia."""
    d = _d(11, 640, 3)
    b, cx = d.terra_y, d.cx
    p, ps = Rampa("slate_d", "slate", "grey"), Rampa("navy", "slate_d", "slate")
    for i, (w, h) in enumerate(((250, 40), (222, 38), (196, 36))):       # i gradoni
        y = b - sum(q for _, q in ((0, 40), (0, 38), (0, 36))[:i])
        d.muro(d.poli((cx - w, y), (cx + w, y), (cx + w - 10, y - h), (cx - w + 10, y - h)), p, f"grad{i}", bw=46, bh=20, varia=0.3)
        d.rett(cx - w + 10, y - h, 2 * w - 20, 5, colore("grey_l"), f"grad{i}", separa=False)
    y0 = b - 114
    schiena = d.poli((cx - 142, y0), (cx - 150, y0 - 330), (cx - 118, y0 - 430), (cx - 66, y0 - 470), (cx - 20, y0 - 430), (cx + 26, y0 - 476), (cx + 84, y0 - 452), (cx + 128, y0 - 380), (cx + 146, y0 - 300), (cx + 142, y0))
    d.muro(schiena, p, "schiena", bw=52, bh=28, varia=0.34)
    d.ombra(schiena & (d.X > cx + 70))
    crepa = [(cx - 20, y0 - 430, 15), (cx - 34, y0 - 392, 11), (cx - 8, y0 - 360, 12), (cx - 28, y0 - 322, 8), (cx - 2, y0 - 292, 9), (cx - 16, y0 - 258, 5), (cx + 2, y0 - 232, 4), (cx - 6, y0 - 206, 1.5)]
    for k0, c in ((1.0, "rust"), (0.62, "orange"), (0.28, "yellow")):   # il tramonto dietro la crepa
        for q, z in zip(crepa, crepa[1:]):
            segmento(d.t, q[:2], z[:2], q[2] * k0, z[2] * k0, None, "crepa", separa=k0 == 1.0, uniti=("crepa",), colore_fisso=colore(c))
    for i in (1, 2, 4):                                # le crepe piu' piccole che partono da quella
        q = crepa[i]
        for e in (-1, 1):
            segmento(d.t, q[:2], (q[0] + e * d.r.uniform(18, 36), q[1] + d.r.uniform(8, 26)), 2.2, 0.6, None, "schiena", separa=False, colore_fisso=colore("ink"))
    d.posa(d.ell(cx + 58, y0 - 330, 40, 40) & ~d.ell(cx + 58, y0 - 330, 30, 30), d._tre(K["rame"], d.X > cx + 78, d.X < cx + 38), "sole")
    for i in range(8):
        a = i * np.pi / 4
        segmento(d.t, (cx + 58 + np.cos(a) * 44, y0 - 330 + np.sin(a) * 44), (cx + 58 + np.cos(a) * 60, y0 - 330 + np.sin(a) * 60), 4, 1.4, K["rame"], f"raggio{i}")
    d.muro(d.poli((cx - 128, y0), (cx + 128, y0), (cx + 118, y0 - 96), (cx - 118, y0 - 96)), ps, "sedile_f", bw=58, bh=32, varia=0.2)
    d.lastre = None
    d.muro(d.poli((cx - 122, y0 - 94), (cx + 122, y0 - 94), (cx + 108, y0 - 170), (cx - 108, y0 - 170)), Rampa("slate", "grey", "grey_l"), "sedile", bw=70, bh=26, varia=0.2)
    for e in (-1, 1):                                  # i braccioli, consumati dalle mani; davanti, scolpito, uno scudo con la spada
        x = cx + e * 158
        d.muro(d.qua(int(x - 38), int(y0 - 206), 76, 206), p if e < 0 else ps, f"bracc{e}", bw=38, bh=26, varia=0.3)
        d.muro(d.poli((x - 44, y0 - 200), (x + 44, y0 - 200), (x + 36, y0 - 262), (x - 36, y0 - 262)), Rampa("slate", "grey", "grey_l"), f"poggia{e}", bw=40, bh=22, varia=0.2)
        d.rett(int(x - 46), int(y0 - 206), 92, 9, colore("grey_l" if e < 0 else "grey"), f"poggia{e}", separa=True)
        for i in range(4):                             # i solchi delle dita
            segmento(d.t, (x - 21 + i * 14, y0 - 252), (x - 23 + i * 15, y0 - 214), 2.6, 3.6, None, f"poggia{e}", separa=False, colore_fisso=colore("slate"))
        L.pezza(d.t, [(x - 27, y0 - 176), (x, y0 - 184), (x + 27, y0 - 176), (x + 25, y0 - 122), (x, y0 - 88), (x - 25, y0 - 122)], Rampa("slate_d", "slate", "grey"), f"scudo{e}")
        L.pezza(d.t, [(x - 20, y0 - 170), (x, y0 - 176), (x + 20, y0 - 170), (x + 18, y0 - 125), (x, y0 - 100), (x - 18, y0 - 125)], Rampa("slate", "grey", "grey_l"), f"scudo{e}", )
        segmento(d.t, (x, y0 - 168), (x, y0 - 112), 3, 2, K["rame"], f"spscudo{e}")
        segmento(d.t, (x - 11, y0 - 154), (x + 11, y0 - 154), 2.4, 2.4, K["rame"], f"spscudo{e}", uniti=(f"spscudo{e}",))
    kd = Rampa("brown_dd", "red_d", "red")             # il drappo, a pieghe, che scende dal sedile sui gradini
    bordo = lambda t: y0 + (-6 + 30 * np.sin(t * 9.0) + 16 * np.sin(t * 23.0 + 1))
    t = np.clip((d.X - (cx - 76)) / 152.0, 0, 1)
    lato = np.clip((d.Y - (y0 - 164)) / 170.0, 0, 1)
    m = (np.abs(d.X - cx) < 66 + 12 * lato) & (d.Y > y0 - 166) & (d.Y < bordo(t))
    pieghe = np.sin((d.X - cx) / (1 + 0.16 * lato) / 7.2 + 0.6 * np.sin(d.Y / 60.0))
    d.posa(m, d._tre(kd, (pieghe < -0.45) | (d.Y > y0 - 96) & (d.Y < y0 - 88), (pieghe > 0.55) & (d.X < cx + 40)), "drappo")
    d.posa(m & (d.Y > bordo(t) - 9) & (d.Y < bordo(t) - 4), d._tre(K["ottone"], pieghe < -0.4, pieghe > 0.5), "drappo", separa=False)
    for q, rr in (((cx - 34, y0 - 60), 5), ((cx + 30, y0 - 120), 4), ((cx + 44, y0 - 40), 6)):
        L.punto(d.t, *q, rr, None, "drappo", "brown_dd", separa=False)
    for i, (x, y, h, v) in enumerate(((-214, -4, 92, 8), (-176, -40, 74, -7), (-120, -2, 66, 5), (112, -3, 80, -8), (172, -42, 90, 6), (222, -4, 70, -5), (60, -78, 58, 6), (-88, -78, 62, -5))):
        q = (cx + x, b + y)                            # le spade piantate sui gradini
        segmento(d.t, q, (q[0] + v, q[1] - h), 4.4, 4.0, K["ferro"], f"sp{i}")
        segmento(d.t, (q[0] + v - 13, q[1] - h), (q[0] + v + 13, q[1] - h), 2.6, 2.6, K["rame"], f"gu{i}")
        segmento(d.t, (q[0] + v, q[1] - h - 2), (q[0] + v * 1.2, q[1] - h - 16), 2.4, 2.4, K["legno"], f"el{i}")
        L.punto(d.t, q[0] + v * 1.2, q[1] - h - 19, 3.6, K["rame"], f"po{i}")
    for i in range(16):                                # i sassi caduti
        r = d.r
        x = cx + r.uniform(-1, 1) * 262
        _masso(d, x, b + 4 + r.randint(0, 6), 8 + r.randint(0, 9), 9 + r.randint(0, 8), p, f"sasso{i}", i + 200)
    d.muschio(cx - 220, b - 118, 440, 100, 16, K["foglia"], "muschio")
    d.crepe(cx - 130, y0 - 420, 240, 380, 14, colore("navy"), "crepette")
    return d, 262


FAMIGLIE = {"tree_felce_leaf": (felce, "leaf"), "tree_pine_leaf_dark": (pine, "leaf_dark"), "tree_gigante_leaf_dark": (gigante, "leaf_dark"), "tree_gigante_leaf": (gigante, "leaf"), "tree_oak_leaf_dark": (oak, "leaf_dark"),
            "tree_oak_leaf": (oak, "leaf"), "tree_dead_leaf": (dead, "leaf"), "tree_ulivo_leaf_olive": (ulivo, "leaf_olive"), "tree_palm_leaf_light": (palm, "leaf_light"), "tree_cipresso_leaf_dark": (cipresso, "leaf_dark"),
            "rock_stone_light": (rock, "leaf"), "scoglio": (scoglio, "leaf"), "ossa": (ossa, "leaf"), "spada": (spada, "leaf"), "stendardo": (stendardo, "leaf"), "trono": (trono, "leaf")}


def leggi(chiave):
    """tree_oak_leaf_3_1p1 -> (famiglia, seme, misura), o None se non e' una cosa di natura."""
    m = re.fullmatch(r"(.+?)_(\d+)(?:_(\d+)p(\d+))?", chiave)
    if not m or m.group(1) not in FAMIGLIE:
        return None
    return m.group(1), int(m.group(2)), float(f"{m.group(3)}.{m.group(4)}") if m.group(3) else 1.0


def disegna(chiave, cupo=False):
    """(immagine, ancora x, ancora y) con l'ombra a terra."""
    fam, seme, s = leggi(chiave)
    f, foglia = FAMIGLIE[fam]
    d, ombra = f(seme, s, VERDI[foglia], cupo)
    im = d.fine()
    if ombra:
        a = np.zeros((d.h, d.w, 4), np.uint8)
        a[d.ell(d.cx + ombra * 0.25, d.terra_y + 1, ombra * 1.15, max(ombra * 0.42, 6))] = (24, 20, 37, 80)
        sotto = Image.fromarray(a)
        sotto.alpha_composite(im)
        im = sotto
    x0, y0, x1, y1 = im.getbbox()
    return im.crop((x0, y0, x1, y1)), d.cx - x0, d.terra_y - y0
