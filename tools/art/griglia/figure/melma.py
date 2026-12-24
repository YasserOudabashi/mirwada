"""La melma (nemico_base, aspetto melma), a griglia: quello che resta delle pozioni sbagliate versate nei tombini; ricorda di
essere stata cinque persone. Una colata verde veleno coi bordi viola, dentro ci galleggiano una fiala e un osso, e sulla
superficie affiorano cinque facce che si danno il cambio per parlare. Da ferma ogni faccia sale, guarda e torna giu'; cammina
allungandosi e raccogliendosi; per colpire le cinque facce si uniscono in una bocca sola e la melma si alza come un'onda. Quando
muore si divide in cinque gocce, ognuna con la sua faccia, che finalmente sorridono e svaniscono."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"melma": Rampa("teal_d", "green_m", "green"), "orlo": Rampa("purple_d", "purple", "pink"), "faccia": Rampa("green_m", "green", "yellow"), "vetro": Rampa("blue", "cyan", "white"), "osso": Rampa("tan", "cream", "white"), "sangue": Rampa("teal_d", "green_m", "green"), "gola": Rampa("ink", "purple_d", "purple")}
_P = dict(largo=0.0, onda=0.0, faccia=0, sale=0.6, bocca=0.0, lampo=False, x=0.0, sangue=0.0, divisa=0.0, trema=0.0)
POSTI = ((-7, 9, 0), (1, 15, 1), (8, 8, 2), (-2, 6, 3), (5, 13, 4))   # dove affiora ogni faccia


def _faccia(tela, x, y, tipo, nome, s=1.0, ride=False):
    L.punto(tela, x, y, 3.5 * s, R["faccia"], nome, separa=False, uniti=("corpo",))
    for e in (-1, 1):
        L.riga(tela, (x + e * 1.5 * s, y - 0.8 * s), (x + e * 1.5 * s, y + (0.4 if tipo % 2 else -0.6) * s), 0.7 * s, "ink", nome)
    if ride:
        L.riga(tela, (x - 1.4 * s, y + 1.4 * s), (x, y + 2.2 * s), 0.5, "ink", nome)
        L.riga(tela, (x, y + 2.2 * s), (x + 1.4 * s, y + 1.4 * s), 0.5, "ink", nome)
    elif tipo in (0, 3):
        L.riga(tela, (x, y + 1.8 * s), (x, y + 2 * s), 0.9 * s, "ink", nome)
    else:
        L.riga(tela, (x - 1 * s, y + 2 * s), (x + 1 * s, y + (1.6 if tipo == 1 else 2.2) * s), 0.5 * s, "ink", nome)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1 + (p["x"] * 0.3 if v.dir == "down" else 0)
    if p["divisa"]:                                    # cinque gocce, ognuna con la sua faccia
        k = p["divisa"]
        sciolta = max(0.0, (k - 1.0))
        L.pezza(tela, [(cx - 12 - 5 * min(k, 1), y0 - 1), (cx - 4, y0 - 3), (cx + 5, y0 - 2.6), (cx + 12 + 5 * min(k, 1), y0), (cx + 5, y0 + 2), (cx - 7, y0 + 2)], R["melma"], "pozza")
        segmento(tela, (cx - 3, y0 - 1), (cx + 3, y0 - 2), 1.3, 1.3, R["vetro"], "fiala")
        segmento(tela, (cx + 6, y0), (cx + 11, y0 - 1), 0.8, 0.8, R["osso"], "osso")
        for i in range(5):
            if sciolta * 5 > i + 0.5:
                continue
            a = np.pi * (0.1 + 0.2 * i)
            q = (cx + np.cos(a) * 17 * min(k, 1), y0 - 4 - np.sin(a) * 13 * min(k, 1) - sciolta * 14)
            r = 4.6 * (1 - 0.35 * sciolta)
            segmento(tela, (q[0], q[1] - r * 0.9), q, 1.0, r, R["melma"], f"goccia{i}")
            _faccia(tela, q[0], q[1], i, f"goccia{i}", 0.95 * (1 - 0.35 * sciolta), ride=k > 0.6)
        return
    w = 14 + 5 * p["largo"]
    h = 19 - 6 * p["largo"] + 14 * max(p["onda"], 0) - 10 * max(-p["onda"], 0)
    av = u[0] * (6 * max(p["onda"], 0) + 4 * p["largo"]) + u[0] * 9 * max(-p["onda"], 0)
    n = 13
    pti, alone = [], []
    for i in range(n):
        t = i / (n - 1)
        a = np.pi * (1 - t)
        tr = np.sin(i * 2.3 + p["trema"] * 6.28) * 1.2
        k = np.sin(a) ** 0.8
        pti.append((cx + np.cos(a) * (w + tr * 0.4) + av * k * (0.6 + 0.6 * k), y0 - k * (h + tr)))
    base = [(cx + w + 2, y0 + 1), (cx + w * 0.4, y0 + 2.4), (cx - w * 0.4, y0 + 2.4), (cx - w - 2, y0 + 1)]
    alone = [(x + (x - cx) * 0.06 + (1.4 if x > cx else -1.4), y - (1.6 if y < y0 - 3 else 0)) for x, y in pti]
    L.pezza(tela, alone + base, R["orlo"], "orlo")
    L.pezza(tela, pti + [(cx + w, y0), (cx, y0 + 1.6), (cx - w, y0)], R["melma"], "corpo", uniti=("orlo",))
    C = lambda dx, dy: (cx + dx * (w / 14) + av * (dy / 20), y0 - dy * h / 19)
    segmento(tela, C(9, 4), C(9.6, 8), 1.6, 1.2, R["vetro"], "fiala", separa=False)
    segmento(tela, C(-11, 3), C(-7, 4.4), 0.8, 0.8, R["osso"], "osso", separa=False)
    for i in range(3):                                 # colature e bolle
        q = C((-12, 12, 4)[i], 1)
        segmento(tela, q, (q[0] + (-2, 2, 0)[i], y0 + 2 + (i + int(p["trema"] * 6)) % 3 * 0.5), 1.5, 1.2, R["melma"], "corpo", uniti=("corpo", "orlo"))
    b = C(-4 + 6 * p["trema"], 12 + 5 * p["trema"])
    L.punto(tela, b[0], b[1], 1.0, None, "bolla", "yellow", separa=False)
    if v.dir == "up":
        return
    if p["bocca"]:                                     # le cinque facce in una bocca sola
        m = C(u[0] * 2, 10)
        k = p["bocca"]
        L.punto(tela, m[0], m[1], 4.8 * k + 1, R["gola"], "gola", separa=True)
        for i in range(5):
            a = i * 1.257 - 1.57
            q = (m[0] + np.cos(a) * (6.2 * k + 1), m[1] + np.sin(a) * (6.2 * k + 1))
            for e in (-1, 1):
                L.riga(tela, (q[0] + e * 1.1, q[1]), (q[0] + e * 1.1, q[1]), 0.7, "ink", f"occ{i}")
            if p["lampo"] and i % 2 == 0:
                L.lampo(tela, q[0], q[1], f"lampo{i}", 0.7)
        for i in range(4):
            a = i * 1.57 + 0.78
            q = (m[0] + np.cos(a) * 4.4 * k, m[1] + np.sin(a) * 4.4 * k)
            segmento(tela, q, (m[0] + np.cos(a) * 1.8, m[1] + np.sin(a) * 1.8), 0.9, 0.4, R["osso"], f"dente{i}", separa=False)
    else:
        for dx, dy, t in POSTI:
            su = p["sale"] if t == p["faccia"] else 0.0
            q = C(dx * (0.6 if s else 1) + u[0] * 2, dy + 5 * su)
            if su > 0.2:
                _faccia(tela, q[0], q[1], t, f"faccia{t}", 0.8 + 0.5 * su)
            elif (t + p["faccia"]) % 2 == 0:           # le altre sono solo due occhi chiusi
                for e in (-1, 1):
                    L.riga(tela, (q[0] + e * 1.5 - 0.5, q[1]), (q[0] + e * 1.5 + 0.5, q[1]), 0.5, "teal_d", f"dorme{t}")
        if p["lampo"]:
            q = C(POSTI[p["faccia"]][0], POSTI[p["faccia"]][1] + 5)
            L.lampo(tela, q[0], q[1], "lampo", 0.9)
    L.gocce(tela, cx, y0 - h * 0.6, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(faccia=f, sale=q, trema=i / 6, largo=l) for i, (f, q, l) in enumerate(((0, 0.5, 0), (0, 1, 0.1), (1, 0.6, 0.2), (1, 1, 0.1), (4, 0.6, 0), (4, 1, -0.1)))], True),
    "walk": _mosse.serie(_B, [dict(faccia=2 + (i > 3), sale=0.8, trema=i / 8, largo=l, x=q) for i, (l, q) in enumerate(((0, 0), (0.5, 1), (1.0, 2), (0.8, 2.6), (0.2, 2), (-0.3, 1), (-0.5, 0), (-0.2, -0.4)))], True),
    "anticipo": _mosse.serie(_B, [dict(bocca=0.3, lampo=True, largo=0.4), dict(bocca=0.6, lampo=True, onda=0.4, trema=0.3), dict(bocca=0.85, lampo=True, onda=0.8, trema=0.6, x=-1), dict(bocca=0.95, lampo=True, onda=0.95, trema=0.9, x=-1.5)], False),
    "attack": _mosse.serie(_B, [dict(bocca=1.1, onda=0.7, x=2, trema=0.2), dict(bocca=1.2, onda=0.1, largo=0.6, x=4, trema=0.4), dict(bocca=1.0, onda=-0.5, largo=0.9, x=4, trema=0.6), dict(bocca=0.6, onda=-0.6, largo=1.0, x=4, trema=0.8), dict(faccia=3, sale=0.4, largo=0.5, x=2), dict(faccia=0, sale=0.5)], False),
    "stagger": _mosse.serie(_B, [dict(faccia=3, sale=1, largo=-0.6, onda=0.2, x=-3, sangue=1.0, trema=0.2), dict(faccia=0, sale=1.1, largo=0.9, x=-4, sangue=1.5, trema=0.6), dict(faccia=3, sale=0.8, largo=0.5, x=-3, trema=0.9), dict(faccia=1, sale=0.4, x=-1)], False),
    "death": _mosse.serie(_B, [dict(faccia=3, sale=1, largo=-0.6, onda=0.3, sangue=1.2), dict(faccia=0, sale=1.1, largo=0.6, sangue=1.7, trema=0.5), dict(divisa=0.35), dict(divisa=0.7), dict(divisa=1.0), dict(divisa=1.12), dict(divisa=1.4), dict(divisa=1.7), dict(divisa=1.95), dict(divisa=2.2)], False),
}
