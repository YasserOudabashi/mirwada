"""La barca fantasma (nemico_base, aspetto barca_fantasma), a griglia: una scialuppa della Santa Quiete, ancora agli ordini. Uno
scafo sfondato di legno grigio che naviga su un banco di nebbia anche in terraferma, i remi che vogano da soli, un moncone d'albero
con mezza vela a brandelli, la lanterna verde a prua che guarda in giro come un occhio, e la spingarda di bronzo. Da ferma
rolla e i remi stanno in riga; per colpire la lanterna si accende, i remi frenano e la spingarda spara. Quando muore si
spezza in due e la nebbia se la beve, lanterna per ultima."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"legno": Rampa("navy", "slate_d", "slate"), "bordo": Rampa("slate_d", "slate", "grey"), "dentro": Rampa("ink", "brown_dd", "brown_d"), "vela": Rampa("slate", "grey", "grey_l"), "nebbia": Rampa("grey", "grey_l", "white"), "bronzo": Rampa("brown_d", "orange_d", "amber", riflesso="yellow"), "luce": Rampa("green_m", "green", "white"), "ferro": Rampa("ink", "slate_d", "slate"), "fuoco": Rampa("orange", "yellow", "white"), "sangue": Rampa("slate_d", "slate", "grey"), "remo": Rampa("brown_d", "brown", "tan")}
_P = dict(rolla=0.0, voga=0.0, occhio=0.5, bob=0.0, x=0.0, lampo=False, sparo=0.0, fumo=0.0, spezza=0.0, sangue=0.0, passo=0.0)


def _nebbia(tela, cx, y, w, t, nome="nebbia", k=1.0):
    for i in range(7):
        a = i / 6
        q = (cx - w + 2 * w * a, y + np.sin(i * 1.7 + t * 6.28) * 1.3)
        L.punto(tela, q[0], q[1], (3.0 + np.sin(i * 2.6 + t * 6.28)) * k, R["nebbia"], nome, uniti=(nome,))


def _lanterna(tela, x, y, k, lampo):
    L.riga(tela, (x, y - 4), (x, y - 2), 0.6, "ink", "gancio")
    if k > 0.6:
        L.punto(tela, x, y, 3.4 + k, None, "alone", "green_m", separa=False)
    segmento(tela, (x, y - 0.8), (x, y + 1), 2.2, 2.2, R["luce"], "lanterna")
    segmento(tela, (x - 1.8, y - 2.8), (x + 1.8, y - 2.8), 0.7, 0.7, R["ferro"], "cappuccio")
    if lampo:
        L.lampo(tela, x, y, "lampo", 1.3)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 3 + p["x"] * u[1] * 0.4
    sp = p["spezza"]
    y = y0 - 1 - p["bob"] + 13 * max(0.0, sp - 0.35)
    ro = p["rolla"]
    if s:
        lung = 21
        for meta in (-1, 1):                           # le due meta' dello scafo (unite finche' non si spezza)
            ang = np.radians(ro * 6 * s + meta * 34 * sp)
            o = np.array([cx + meta * 5 * sp, y])
            T = lambda a, b: tuple(o + np.array([a * np.cos(ang) + b * np.sin(ang), a * np.sin(ang) - b * np.cos(ang)]))
            f = meta * s                               # 1: la meta' di prua
            pr = lung if f > 0 else lung * 0.86
            alto = 13.5 if f > 0 else 11
            L.pezza(tela, [T(0, 0), T(meta * pr * 0.62, 0.4), T(meta * pr, alto), T(meta * pr * 0.55, 9), T(0, 8.4)], R["legno"], f"scafo{meta}", uniti=("scafo-1",) if meta > 0 and sp == 0 else ())
            for h in (3.4, 6.2):
                L.riga(tela, T(0, h), T(meta * pr * (0.66 + 0.03 * h), h + 0.6), 0.45, "ink", f"scafo{meta}")
            segmento(tela, T(0, 8.8), T(meta * pr * 0.55, 9.4), 1.3, 1.3, R["bordo"], f"orlo{meta}", tappi=False)
            segmento(tela, T(meta * pr * 0.55, 9.4), T(meta * pr, alto + 0.6), 1.3, 1.1, R["bordo"], f"orlo{meta}", uniti=(f"orlo{meta}",))
            if f > 0:
                L.pezza(tela, [T(meta * 8, 1.6), T(meta * 12, 1.8), T(meta * 11.5, 5), T(meta * 8.6, 4.6)], R["dentro"], "falla")      # la falla
                b = T(meta * 10, 12)
                e = T(meta * 21 - meta * 2 * p["sparo"], 13.5)
                segmento(tela, b, e, 2.1, 1.7, R["bronzo"], "spingarda")
                segmento(tela, (e[0], e[1]), (e[0] + s * 0.8, e[1]), 2.1, 2.1, R["bronzo"], "bocca")
                q = T(meta * 15.5, 20)
                segmento(tela, T(meta * 15.5, 10), q, 0.8, 0.8, R["ferro"], "asta")
                _lanterna(tela, q[0], q[1] + 1, p["occhio"], p["lampo"])
                if p["sparo"]:
                    z = (min(max(e[0] + s * (3 + 3 * p["sparo"]), 7), tela.w - 8), e[1])
                    L.punto(tela, z[0], z[1], 2.6 + 2 * p["sparo"], R["fuoco"], "vampa")
            else:
                m = T(-s * 1, 9)
                c = T(-s * 0, 27)
                segmento(tela, m, c, 1.3, 1.0, R["remo"], "albero")
                L.pezza(tela, [T(-s * 1, 26), T(-s * 11, 24), T(-s * 9, 18 + ro), T(-s * 12, 15), T(-s * 6, 16 + ro), T(-s * 7, 11.5), T(-s * 1, 13)], R["vela"], "vela")
        for i, a in enumerate((-9, -1, 7)):            # i remi, da soli
            if sp > 0.3:
                break
            t = p["voga"] * 2 * np.pi
            b = (cx + s * a, y - 8)
            z = (b[0] - s * 7 * np.cos(t), y + 1.5 - 4 * max(np.sin(t), -0.2))
            segmento(tela, b, z, 0.9, 0.9, R["remo"], f"remo{i}")
            segmento(tela, z, (z[0] - s * 1.6 * np.cos(t), z[1] + 1.4), 1.7, 1.3, R["remo"], f"remo{i}", uniti=(f"remo{i}",))
    else:
        d = u[1]
        w = 10.5
        for i in range(2):                             # i remi ai lati
            if sp > 0.3:
                break
            t = p["voga"] * 2 * np.pi
            for k in (-1, 1):
                b = (cx + k * w * 0.9, y - 7 - i * 5)
                z = (cx + k * (w + 9), y - 1 - i * 5 - 3 * max(np.sin(t), -0.2) + 3 * np.cos(t) * d)
                segmento(tela, b, z, 0.9, 0.9, R["remo"], f"remo{k}{i}")
                segmento(tela, z, (z[0] + k * 1.6, z[1] + 1), 1.7, 1.3, R["remo"], f"remo{k}{i}", uniti=(f"remo{k}{i}",))
        inc = ro * 1.6
        if d > 0:                                      # la vela sta dietro
            segmento(tela, (cx, y - 12), (cx + inc, y - 31), 1.3, 1.0, R["remo"], "albero")
            L.pezza(tela, [(cx - 9 + inc, y - 30), (cx + 9 + inc, y - 30), (cx + 8, y - 20 + ro), (cx + 4, y - 22), (cx + 1, y - 17 + ro), (cx - 4, y - 21), (cx - 8, y - 16)], R["vela"], "vela")
        for k in (-1, 1):
            dx = k * 5 * sp
            L.pezza(tela, [(cx + dx, y + 1), (cx + dx + k * w * 0.55, y - 1), (cx + dx + k * w, y - 9 + k * inc), (cx + dx + k * w * 0.8, y - 16 + k * inc), (cx + dx, y - (12 if d > 0 else 16))], R["legno"], f"scafo{k}", uniti=("scafo-1",) if k > 0 and sp == 0 else ())
            L.riga(tela, (cx + dx + k * w * 0.2, y - 3), (cx + dx + k * w * 0.8, y - 7 + k * inc), 0.45, "ink", f"scafo{k}")
            segmento(tela, (cx + dx + k * w * 0.8, y - 16 + k * inc), (cx + dx + k * w, y - 9 + k * inc), 1.2, 1.3, R["bordo"], f"orlo{k}")
            segmento(tela, (cx + dx + k * w, y - 9 + k * inc), (cx + dx, y - (6.6 if d > 0 else 8)), 1.3, 1.3, R["bordo"], f"orlo{k}", uniti=(f"orlo{k}", "orlo-1"))
        L.pezza(tela, [(cx - 7, y - 12), (cx + 7, y - 12), (cx + 6, y - 15), (cx - 6, y - 15)], R["dentro"], "dentro")
        segmento(tela, (cx, y + 1), (cx, y - 9), 1.2, 1.4, R["bordo"], "ruota")
        if d > 0:
            r = 1.0 - 0.3 * p["sparo"]
            segmento(tela, (cx - 3, y - 13), (cx - 3, y - 8 + p["sparo"]), 2.2, 2.6 * r + 0.6, R["bronzo"], "spingarda")
            L.punto(tela, cx - 3, y - 7.4 + p["sparo"], 1.4, None, "anima", "ink", separa=False)
            _lanterna(tela, cx + 5, y - 15, p["occhio"], p["lampo"])
            if p["sparo"]:
                L.punto(tela, cx - 3, min(y - 3 + 4 * p["sparo"], tela.h - 8), 2.6 + 2 * p["sparo"], R["fuoco"], "vampa")
        else:
            segmento(tela, (cx, y - 12), (cx + inc, y - 31), 1.3, 1.0, R["remo"], "albero")
            L.pezza(tela, [(cx - 9 + inc, y - 30), (cx + 9 + inc, y - 30), (cx + 8, y - 20 + ro), (cx + 4, y - 22), (cx + 1, y - 17 + ro), (cx - 4, y - 21), (cx - 8, y - 16)], R["vela"], "vela")
    if sp > 0.3:                                       # quello che e' sotto la nebbia non si vede piu'
        L.buco(tela, [(0, y0 + 2.5), (tela.w, y0 + 2.5), (tela.w, tela.h), (0, tela.h)])
        L.buco(tela, [(0, 0), (2, 0), (2, tela.h), (0, tela.h)])
        L.buco(tela, [(tela.w - 3, 0), (tela.w, 0), (tela.w, tela.h), (tela.w - 3, tela.h)])
    if sp >= 1.4:
        L.buco(tela, [(0, 0), (tela.w, 0), (tela.w, tela.h), (0, tela.h)])
    if p["fumo"]:
        for i in range(4):
            q = (cx + u[0] * (22 - 3 * i) + (i % 2) * 2 - (0 if s else 3), y - 15 - 4 * p["fumo"] * (0.5 + i * 0.4) + (12 if v.dir == "down" else 0))
            q = (min(max(q[0], 7), tela.w - 8), max(q[1], 7))
            L.punto(tela, q[0], q[1], 2.0 + 0.8 * p["fumo"], R["nebbia"], f"fumo{i % 2}", uniti=(f"fumo{i % 2}",))
    if sp < 1.4:
        k = 1.0 if sp < 1 else 1 - (sp - 1) * 1.2
        _nebbia(tela, cx, y0 + 1, 21 if s else 16, p["passo"], k=k)
    else:                                              # resta la lanterna sulla nebbia che si dirada
        _nebbia(tela, cx, y0 + 2, 10, 0.3, k=0.6)
        _lanterna(tela, cx, y0 - 2, p["occhio"], False)
    L.gocce(tela, cx, y - 8, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(rolla=np.sin(i * np.pi / 3), bob=1 + np.sin(i * np.pi / 3 + 1), voga=0.25, passo=i / 6, occhio=0.4 + 0.4 * (i % 3 == 0)) for i in range(6)], True),
    "walk": _mosse.serie(_B, [dict(rolla=0.6 * np.sin(i * np.pi / 4), bob=1 + 1.2 * np.sin(i * np.pi / 4), voga=i / 8, passo=i / 8, occhio=0.5, x=0.8 * np.cos(i * np.pi / 4)) for i in range(8)], True),
    # i remi frenano, la lanterna si accende
    "anticipo": _mosse.serie(_B, [dict(voga=0.5, rolla=-0.5, occhio=1.0, lampo=True), dict(voga=0.55, rolla=-1.0, occhio=1.3, lampo=True, x=-1, passo=0.2), dict(voga=0.6, rolla=-1.4, occhio=1.6, lampo=True, x=-1.5, passo=0.4), dict(voga=0.62, rolla=-1.5, occhio=1.8, lampo=True, x=-2, passo=0.6)], False),
    "attack": _mosse.serie(_B, [dict(sparo=0.5, rolla=-0.6, occhio=1.6), dict(sparo=1.2, rolla=-2.2, x=-3, occhio=1.6, voga=0.4), dict(sparo=0.6, fumo=0.6, rolla=-2.6, x=-4, occhio=1.0, voga=0.3), dict(fumo=1.2, rolla=-1.2, x=-3.4, voga=0.2), dict(fumo=1.8, rolla=0.8, x=-1.6, voga=0.25), dict(rolla=0.4, voga=0.25)], False),
    "stagger": _mosse.serie(_B, [dict(rolla=-2.6, x=-3, sangue=1.0, occhio=0.1, voga=0.0), dict(rolla=2.4, x=-4, sangue=1.6, occhio=1.2, voga=0.7, bob=-1), dict(rolla=-1.6, x=-3, occhio=0.1, voga=0.4), dict(rolla=0.8, x=-1, occhio=0.6)], False),
    "death": _mosse.serie(_B, [dict(rolla=-2.6, sangue=1.2, occhio=1.2), dict(rolla=2.0, sangue=1.7, occhio=0.2, spezza=0.12), dict(spezza=0.4, occhio=1.0, sangue=1.0, passo=0.2), dict(spezza=0.65, occhio=0.4, passo=0.4), dict(spezza=0.9, occhio=1.0, passo=0.6), dict(spezza=1.2, occhio=0.8, passo=0.8), dict(spezza=1.5, occhio=1.0), dict(spezza=1.5, occhio=0.5), dict(spezza=1.5, occhio=0.8), dict(spezza=1.5, occhio=0.3)], False),
}
