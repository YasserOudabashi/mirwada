"""La maschera senza volto (nemico_base, aspetto maschera_senza_volto), a griglia: attori che hanno finito le parti. Un mantello da
scena viola foderato d'oro, vuoto, con sopra una maschera bianca liscia; attorno gliene girano altre tre (chi ride, chi piange,
chi urla) appese a un filo, e due guanti bianchi senza braccia. Da ferma si prova una faccia dopo l'altra; per colpire si mette
quella che urla e i guanti ti prendono il viso. Quando muore le maschere cadono una per una e si spaccano, e il mantello si
affloscia in un inchino."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"manto": Rampa("ink", "purple_d", "purple"), "fodera": Rampa("orange_d", "amber", "yellow"), "gesso": Rampa("grey", "grey_l", "white"), "guanto": Rampa("grey_l", "white", "white"), "sangue": Rampa("grey", "grey_l", "white"), "rosso": Rampa("red_d", "red", "pink")}
_P = dict(faccia=0, giro=0.0, bob=0.0, apre=0.2, mani=0.0, piega=0.0, lampo=False, x=0.0, sangue=0.0, cala=0.0, cadute=0, cambio=0.0)


def maschera(tela, x, y, tipo, nome, s=1.0, k=1.0, rotta=False):
    """0 liscia, 1 ride, 2 piange, 3 urla; `k` quanto e' di faccia (di profilo si stringe)."""
    w = 5.4 * s * k
    L.pezza(tela, [(x - w, y - 5 * s), (x, y - 6.6 * s), (x + w, y - 5 * s), (x + w * 0.92, y + 2 * s), (x + w * 0.35, y + 6.6 * s), (x - w * 0.35, y + 6.6 * s), (x - w * 0.92, y + 2 * s)], R["gesso"], nome)
    for e in (-1, 1):
        ex = x + e * 2.4 * s * k
        if tipo == 0:
            L.riga(tela, (ex - 1.0 * s * k, y - 1 * s), (ex + 1.0 * s * k, y - 1 * s), 0.6 * s, "slate", nome)
        elif tipo == 3:
            L.punto(tela, ex, y - 1.6 * s, 1.5 * s * max(k, 0.6), None, nome, "ink", separa=False)
        else:
            su = 1 if tipo == 1 else -1
            L.riga(tela, (ex - 1.3 * s * k, y - 1 * s), (ex, y - (1 + 1.0 * su) * s), 0.7 * s, "ink", nome)
            L.riga(tela, (ex, y - (1 + 1.0 * su) * s), (ex + 1.3 * s * k, y - 1 * s), 0.7 * s, "ink", nome)
            if tipo == 2 and e > 0:
                L.riga(tela, (ex, y + 0.6 * s), (ex, y + 2.4 * s), 0.5 * s, "blue", nome)
    if tipo == 1:
        for a, b in (((-2.4, 2), (0, 3.8)), ((0, 3.8), (2.4, 2))):
            L.riga(tela, (x + a[0] * s * k, y + a[1] * s), (x + b[0] * s * k, y + b[1] * s), 0.7 * s, "red_d", nome)
    elif tipo == 2:
        for a, b in (((-2.2, 4.2), (0, 2.6)), ((0, 2.6), (2.2, 4.2))):
            L.riga(tela, (x + a[0] * s * k, y + a[1] * s), (x + b[0] * s * k, y + b[1] * s), 0.7 * s, "ink", nome)
    elif tipo == 3:
        L.riga(tela, (x, y + 2.4 * s), (x, y + 4 * s), 1.7 * s * max(k, 0.6), "ink", nome)
    if rotta:
        L.riga(tela, (x - 1 * s, y - 6 * s), (x + 1.5 * s, y), 0.5, "ink", nome)
        L.riga(tela, (x + 1.5 * s, y), (x - 0.5 * s, y + 6 * s), 0.5, "ink", nome)


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1
    q = 1 - p["cala"]                                  # 1 in piedi, 0 afflosciato a terra
    alto = 31 * (0.22 + 0.78 * q)
    base = y0 - 2 - p["bob"] * q
    inc = p["piega"] * 9 * (s or 0)
    w0, w1 = (13 if not s else 10) * (1 + 0.5 * p["cala"]), (6.5 if not s else 4.6)
    o = np.sin(p["giro"] * 2 * np.pi)
    orlo = [(cx - w0 + i * (2 * w0) / 8, base + (2.4 if i % 2 else 0) + o * (1 if i % 2 else -1)) for i in range(9)]
    top = [(cx + inc + w1, base - alto + p["piega"] * (0 if s else 3)), (cx + inc, base - alto - 3 + p["piega"] * (0 if s else 3)), (cx + inc - w1, base - alto + p["piega"] * (0 if s else 3))]
    L.pezza(tela, orlo + top, R["manto"], "manto")
    if v.dir != "up" and q > 0.3:                      # si apre davanti: la fodera d'oro e dentro niente
        a = 1.5 + 6 * p["apre"]
        fx = cx + (u[0] * w0 * 0.3 if s else 0)
        L.pezza(tela, [(fx - a, base + 0.6), (fx + a, base + 0.6), (cx + inc + u[0] * 2, base - alto + 6)], R["fodera"], "fodera")
        L.pezza(tela, [(fx - a * 0.55, base + 0.6), (fx + a * 0.55, base + 0.6), (cx + inc + u[0] * 2, base - alto + 9)], Rampa("ink", "ink", "navy"), "vuoto")
    segmento(tela, (cx + inc - w1 - 1, base - alto + 2), (cx + inc + w1 + 1, base - alto + 2), 2.4, 2.4, R["manto"], "bavero")
    L.punto(tela, cx + inc + u[0] * 3, base - alto + 3.4, 1.5, R["fodera"], "fibbia")
    hx, hy = cx + inc + u[0] * (4 if s else 0), base - alto - 5.5 + p["piega"] * (2 if s else 4)
    giranti = [t for t in (0, 1, 2, 3) if t != p["faccia"]]
    for i, t in enumerate(giranti):                    # le altre facce appese al filo
        caduta = i < p["cadute"]
        if caduta:
            maschera(tela, cx - 19 + i * 18, y0 - 3, t, f"giu{i}", 0.72, 0.9, rotta=True)
            continue
        a = p["giro"] * 2 * np.pi + i * 2.094
        z = (max(6, min(tela.w - 7, hx + np.cos(a) * 17)), hy + 9 + np.sin(a) * 5)
        if np.sin(a) < 0 or v.dir == "up":
            maschera(tela, z[0], z[1], t, f"gira{i}", 0.62, abs(np.cos(a * 0.5)) * 0.5 + 0.5)
    if v.dir != "up":
        if p["cadute"] < 4:
            k = (0.62 if s else 1.0) * (1 - 0.8 * p["cambio"])
            maschera(tela, hx, hy, p["faccia"], "faccia", 1.12, k)
        if p["lampo"]:
            for e in ((-1, 1) if not s else (0,)):
                L.lampo(tela, hx + e * 2.7, hy - 1.6, f"lampo{e}", 0.9)
    elif p["cadute"] < 4:
        maschera(tela, hx, hy, 0, "dietro", 1.05, 1.0)
        L.riga(tela, (hx - 5, hy - 1), (hx + 5, hy - 1), 0.7, "red", "nastro")
    for i, t in enumerate(giranti):
        a = p["giro"] * 2 * np.pi + i * 2.094
        if i >= p["cadute"] and np.sin(a) >= 0 and v.dir != "up":
            maschera(tela, max(6, min(tela.w - 7, hx + np.cos(a) * 17)), hy + 9 + np.sin(a) * 5, t, f"gira{i}", 0.62, abs(np.cos(a * 0.5)) * 0.5 + 0.5)
    for k in (-1, 1):                                  # i guanti senza braccia
        m = p["mani"]
        if s:
            z = (cx + inc + u[0] * (9 + 13 * m), base - alto + 12 - 12 * m + k * (3 + 2 * m))
        else:
            z = (cx + k * (w1 + 8 - 5 * m), base - alto + 14 + u[1] * 13 * m - 7 * min(m, 0.4))
        z = (min(max(z[0], 11), tela.w - 12), min(max(z[1] + 9 * p["cala"], 9), v.piedi - 1 if p["cala"] else tela.h - 10))
        L.punto(tela, z[0], z[1], 2.4, R["guanto"], f"mano{k}")
        for e in range(4):
            a = (np.arctan2(u[1], u[0]) if m > 0.2 else np.pi / 2) + (e - 1.5) * (0.35 + 0.35 * m)
            segmento(tela, z, (z[0] + np.cos(a) * (4 + 1.5 * m), z[1] + np.sin(a) * (4 + 1.5 * m)), 1.0, 0.7, R["guanto"], f"mano{k}", uniti=(f"mano{k}",))
    L.gocce(tela, hx, hy + 6, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(faccia=f, giro=i / 6, bob=b, cambio=c, apre=0.2 + 0.1 * b) for i, (f, b, c) in enumerate(((0, 0, 0), (0, 1, 0.8), (1, 1.6, 0), (1, 1.6, 0.8), (2, 1, 0), (2, 0, 0.8)))], True),
    "walk": _mosse.serie(_B, [dict(faccia=0, giro=i / 8, bob=1 + 1.4 * abs(np.sin(i * np.pi / 4)), piega=0.25, apre=0.3 + 0.2 * np.sin(i * np.pi / 4)) for i in range(8)], True),
    # si mette quella che urla
    "anticipo": _mosse.serie(_B, [dict(faccia=0, cambio=0.8, giro=0.1, lampo=True, apre=0.4), dict(faccia=3, giro=0.3, lampo=True, apre=0.8, piega=-0.2, bob=1), dict(faccia=3, giro=0.4, lampo=True, apre=1.2, piega=-0.4, mani=0.2, bob=2), dict(faccia=3, giro=0.45, lampo=True, apre=1.4, piega=-0.5, mani=0.25, bob=2.4)], False),
    "attack": _mosse.serie(_B, [dict(faccia=3, giro=0.55, apre=1.0, piega=0.3, mani=0.6, x=1), dict(faccia=3, giro=0.7, apre=0.8, piega=0.7, mani=1.0, x=3), dict(faccia=3, giro=0.8, apre=0.7, piega=0.85, mani=1.0, x=2), dict(faccia=3, giro=0.88, apre=0.5, piega=0.8, mani=1.0, x=2), dict(faccia=3, giro=0.95, piega=0.4, mani=0.5, x=2), dict(faccia=0, giro=1.0)], False),
    "stagger": _mosse.serie(_B, [dict(faccia=2, giro=0.2, piega=-0.7, x=-2, sangue=0.9, apre=1.0), dict(faccia=2, giro=0.5, piega=-0.8, x=-3, sangue=1.4, apre=0.8, cala=0.12), dict(faccia=2, giro=0.7, piega=-0.5, x=-2, apre=0.5, cala=0.1), dict(faccia=0, cambio=0.7, giro=0.9, x=-1)], False),
    "death": _mosse.serie(_B, [dict(faccia=3, giro=0.1, piega=-0.7, sangue=1.3, apre=1.0), dict(faccia=2, giro=0.2, piega=0.1, sangue=1.0, apre=0.7, cadute=1), dict(faccia=2, giro=0.3, piega=0.5, cala=0.15, cadute=2), dict(faccia=0, giro=0.4, piega=0.8, cala=0.3, cadute=3), dict(faccia=0, giro=0.4, piega=1.0, cala=0.45, cadute=3), dict(faccia=0, giro=0.4, piega=1.1, cala=0.65, cadute=3), dict(faccia=0, giro=0.4, piega=0.9, cala=0.82, cadute=3), dict(faccia=0, giro=0.4, piega=0.5, cala=0.95, cadute=3), dict(faccia=0, giro=0.4, piega=0.4, cala=1.0, cadute=3), dict(faccia=0, giro=0.4, piega=0.4, cala=1.0, cadute=3)], False),
}
