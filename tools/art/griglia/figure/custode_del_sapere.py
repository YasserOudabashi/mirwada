"""Il custode del sapere (nemico_base, aspetto custode_del_sapere), a griglia: e' l'ultima porta dell'Archivio, con le gambe. Un
portone di quercia ad arco alto quanto un uomo, borchie e bande di ferro, il battente ad anello che gli fa da naso, due spioncini
che si aprono sugli occhi gialli e la buca delle lettere per bocca; ai lati due braccia di pietra dello stipite, sotto due gambe
corte coi piedi di leone. Da fermo ti guarda da uno spioncino per volta; per colpire si spalanca, dentro c'e' solo buio e
scaffali, e ti sbatte in faccia l'anta. Quando muore resta una porta appoggiata per terra, socchiusa."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"quercia": Rampa("brown_dd", "brown_d", "brown"), "scura": Rampa("ink", "brown_dd", "brown_d"), "ferro": Rampa("ink", "slate_d", "slate"), "pietra": Rampa("slate_d", "slate", "grey"), "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"),
     "luce": Rampa("orange", "yellow", "white"), "sangue": Rampa("brown_d", "brown", "tan"), "libri": Rampa("red_d", "red", "pink"), "libri2": Rampa("green_d", "green_m", "green")}
_P = dict(piega=0.0, bob=0.0, passo=0.0, apre=0.0, occhio=0, lampo=False, braccia=0.2, bocca=0.0, x=0.0, sangue=0.0, stesa=0.0, batte=0.0)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1
    if p["stesa"]:                                     # una porta per terra, socchiusa
        k = p["stesa"]
        L.pezza(tela, [(cx - 20, y0 - 1), (cx + 16, y0 - 1), (cx + 21, y0 - 7), (cx - 13, y0 - 9 - 9 * (1 - k))], R["scura"], "telaio")
        L.pezza(tela, [(cx - 16, y0 - 2), (cx + 14, y0 - 2), (cx + 18, y0 - 11 - 13 * (1 - k)), (cx - 10, y0 - 13 - 15 * (1 - k))], R["quercia"], "anta")
        for t in (0.25, 0.7):
            L.riga(tela, (cx - 16 + 30 * t, y0 - 2), (cx - 10 + 28 * t, y0 - 12 - 14 * (1 - k)), 0.9, "slate_d", "anta")
        L.punto(tela, cx + 3, y0 - 6 - 6 * (1 - k), 1.8, R["ottone"], "battente")
        L.riga(tela, (cx - 14, y0 - 1), (cx + 12, y0 - 1), 0.8, "yellow" if k > 0.6 else "ink", "spiraglio")
        for i in range(3):
            segmento(tela, (cx - 24 + i * 22, y0), (cx - 22 + i * 22, y0 + 1), 2.2, 1.6, R["pietra"], f"sasso{i}")
        return
    base = y0 - 10 - p["bob"]
    inc = p["piega"] * (s if s else 0) * 9
    giu = p["piega"] * 4 if not s else abs(p["piega"]) * 2
    w = 4.6 if s else 12.5
    alto = 34 - giu
    for k in (-1, 1):                                  # gambe corte coi piedi di leone
        a = np.sin(p["passo"] * 2 * np.pi + (0 if k > 0 else np.pi))
        fx = cx + k * (1.5 if s else 7) + (u[0] * a * 5 if s else 0)
        fy = y0 - max(0, a) * 3.4
        segmento(tela, (cx + k * (1.5 if s else 7), base), (fx, fy - 2), 3.4, 2.8, R["pietra"], f"gamba{k}")
        for e in ((-1, 0, 1) if not s else (0, 1)):
            segmento(tela, (fx + e * 2 + u[0] * 2, fy), (fx + e * 2.2 + u[0] * 3, fy + 1), 1.7, 1.4, R["pietra"], f"piede{k}{e}")
    X = lambda h: cx + inc * h / 34
    arco = [(X(0) - w, base), (X(0) + w, base), (X(alto * 0.68) + w, base - alto * 0.68), (X(alto * 0.9) + w * 0.66, base - alto * 0.92), (X(alto), base - alto), (X(alto * 0.9) - w * 0.66, base - alto * 0.92), (X(alto * 0.68) - w, base - alto * 0.68)]
    fuori = [(cx + (x - cx) * 1.0 + np.sign(x - cx + 0.01) * 2.4 * (0.6 if s else 1), y - (2.4 if y < base - 4 else 0)) for x, y in arco]
    L.pezza(tela, fuori, R["pietra"], "stipite")
    L.pezza(tela, arco, R["scura"], "vano", uniti=("stipite",))
    if p["apre"] > 0.05 and v.dir != "up":             # dentro: buio, scaffali, e gli occhi in fondo
        for i in range(3):
            y = base - 8 - i * 7.5
            for j in range(5 if not s else 2):
                segmento(tela, (X(8 + i * 7) - w * 0.7 + j * (w * 0.34 if not s else 3), y), (X(8 + i * 7) - w * 0.7 + j * (w * 0.34 if not s else 3), y - 4), 1.2, 1.2, (R["libri"], R["libri2"], R["ottone"])[(i + j) % 3], f"lib{i}{j}", tappi=False)
            L.riga(tela, (X(8 + i * 7) - w * 0.9, y + 1), (X(8 + i * 7) + w * 0.9, y + 1), 0.7, "brown_d", "mensola")
    ap = p["apre"]
    if v.dir == "up":                                  # da dietro: le assi e i catenacci
        L.pezza(tela, arco, R["quercia"], "anta", uniti=("stipite", "vano"))
        for h in (8, 22):
            segmento(tela, (X(h) - w * 0.9, base - h), (X(h) + w * 0.9, base - h), 1.4, 1.4, R["ferro"], f"banda{h}")
        L.punto(tela, cx + 7, base - 15, 1.8, R["ottone"], "serratura")
    else:
        # l'anta: gira sul cardine sinistro (di fronte si stringe, di lato sporge in avanti)
        if s:
            z = ap * 16
            q = [(X(0) + s * 2, base), (X(0) + s * (4 + z), base + 2 * ap), (X(30) + s * (4 + z), base - alto * 0.9 + 3 * ap), (X(30) + s * 2, base - alto * 0.92)]
        else:
            k = 1 - 0.78 * ap
            q = [(x if x < cx else cx - w + (x - cx + w) * k, y + (4 * ap if x > cx else 0)) for x, y in arco]
            q = [((cx - w) + (x0 - (cx - w)) * k, y1) for (x0, _), (_, y1) in zip(arco, [(x, y + (4 * ap * (x - cx + w) / (2 * w))) for x, y in arco])]
        L.pezza(tela, q, R["quercia"], "anta")
        xs = [a for a, _ in q]
        l, r = min(xs), max(xs)
        lar = max(r - l, 1)
        for h in (7, 24):
            segmento(tela, (l + 1, base - h), (r - 1, base - h + (3 * ap if not s else 0)), 1.3, 1.3, R["ferro"], f"banda{h}", tappi=False)
            for t in (0.15, 0.5, 0.85):
                L.riga(tela, (l + lar * t, base - h), (l + lar * t, base - h), 0.6, "grey", f"banda{h}")
        c = (l + r) / 2 if not s else l + lar * 0.6
        if lar > 7:
            for k in (-1, 1):                          # gli spioncini
                if s and k < 0:
                    continue
                e = (c + (k * lar * 0.24 if not s else 0), base - 18.5)
                chiuso = p["occhio"] and p["occhio"] != k
                segmento(tela, (e[0] - 1.8, e[1]), (e[0] + 1.8, e[1]), 2.0, 2.0, R["ferro"], f"spioncino{k}", tappi=False)
                if not chiuso:
                    L.punto(tela, e[0], e[1], 1.4, None, f"iride{k}", "yellow", separa=False)
                    L.riga(tela, (e[0] + u[0] * 0.5, e[1]), (e[0] + u[0] * 0.5, e[1] + 0.4), 0.6, "ink", f"iride{k}")
                    if p["lampo"]:
                        L.lampo(tela, e[0], e[1], f"lampo{k}", 1.0)
            for i in range(8):                         # il battente
                a = i * np.pi / 4
                n = (c + np.cos(a) * 2.6, base - 12 + np.sin(a) * 2.8 + p["batte"])
                L.punto(tela, n[0], n[1], 0.9, R["ottone"], "battente", uniti=("battente",))
            segmento(tela, (c - 3.6, base - 5.6), (c + 3.6, base - 5.6), 1.0 + p["bocca"], 1.0 + p["bocca"], None, "buca", colore_fisso=L.INK)
            L.riga(tela, (c - 4, base - 7.2 - p["bocca"]), (c + 4, base - 7.2 - p["bocca"]), 0.7, "amber", "buca2")
    for k in (-1, 1):                                  # le braccia di pietra dello stipite
        sp = (X(24) + (k * (w + 2) if not s else 0), base - 22)
        a = np.radians(-75 + 130 * p["braccia"])
        d = (np.cos(a) * (k if not s else u[0]), -np.sin(a))
        m = (sp[0] + d[0] * 8, sp[1] + d[1] * 8)
        z = (min(max(m[0] + d[0] * 4 + (0 if s else k * 0.5), 5), tela.w - 6), min(m[1] + d[1] * 4 + 3, tela.h - 6))
        if s and k < 0:
            continue
        segmento(tela, sp, m, 2.8, 2.4, R["pietra"], f"braccio{k}")
        segmento(tela, m, z, 2.4, 3.0, R["pietra"], f"braccio{k}", uniti=(f"braccio{k}",))
    L.gocce(tela, cx, base - 16, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(occhio=o, bob=b, batte=t, braccia=0.2) for o, b, t in ((-1, 0, 0), (-1, 0.5, 0), (0, 0.9, 0), (1, 0.9, 0), (1, 0.5, 0.6), (0, 0, 0))], True),
    "walk": _mosse.serie(_B, [dict(passo=i / 8, bob=1.0 * abs(np.sin(i * np.pi / 4)), piega=0.12 * np.sin(i * np.pi / 4), batte=(i % 2) * 0.8, braccia=0.2 + 0.2 * np.sin(i * np.pi / 4)) for i in range(8)], True),
    "anticipo": _mosse.serie(_B, [dict(lampo=True, batte=0.8, braccia=0.5), dict(lampo=True, apre=0.2, bocca=1, piega=-0.2, braccia=0.8), dict(lampo=True, apre=0.5, bocca=1.2, piega=-0.4, braccia=1.0), dict(lampo=True, apre=0.7, bocca=1.2, piega=-0.5, braccia=1.1)], False),
    "attack": _mosse.serie(_B, [dict(apre=1.0, piega=0.0, x=1, braccia=1.0), dict(apre=0.95, piega=0.4, x=3, braccia=0.8), dict(apre=0.3, piega=0.7, x=4, braccia=0.5), dict(apre=0.0, piega=0.75, x=4, braccia=0.4, batte=1.4, bocca=1), dict(apre=0.0, piega=0.3, x=2, batte=0.6), dict()], False),
    "stagger": _mosse.serie(_B, [dict(apre=0.4, piega=-0.8, x=-2, sangue=0.9, bocca=1.4, braccia=0.9), dict(apre=0.7, piega=-0.9, x=-3, sangue=1.4, bocca=1.4, braccia=0.7), dict(apre=0.3, piega=-0.5, x=-2, braccia=0.4), dict(piega=-0.2, x=-1)], False),
    "death": _mosse.serie(_B, [dict(apre=0.4, piega=-0.8, sangue=1.2, bocca=1.4, braccia=0.9), dict(apre=0.9, piega=-0.5, sangue=1.6, braccia=1.0), dict(apre=0.5, piega=0.4, bob=-3, braccia=0.4), dict(apre=0.2, piega=0.9, bob=-6, braccia=0.1), dict(stesa=0.05), dict(stesa=0.4), dict(stesa=0.75), dict(stesa=1.0), dict(stesa=1.0), dict(stesa=1.0)], False),
}
