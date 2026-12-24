"""La voce dell'acqua (nemico_base, aspetto voce_dell_acqua), a griglia: i marinai scesi a cercare la corrente; l'hanno trovata.
Una colonna d'acqua alta come un uomo che ha preso la forma di un marinaio affogato: il berretto tondo che galleggia in cima,
due occhi di luce, la bocca aperta che canta, le braccia che ricadono in cascata; dentro si vedono passare un pesce, un'ancora e
una lanterna accesa. Da fermo il pesce gira; per colpire si riempie d'aria e di luce e canta un'onda. Quando muore l'acqua
cade tutta insieme e resta il berretto in una pozza, col pesce che salta via."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, segmento

CORPO = L.Libera()
R = {"acqua": Rampa("blue_d", "blue", "cyan"), "chiara": Rampa("blue", "cyan", "white"), "schiuma": Rampa("cyan", "white", "white"), "berretto": Rampa("grey_l", "white", "white"), "nastro": Rampa("navy", "blue_d", "blue"), "pesce": Rampa("rust", "orange", "amber"), "ferro": Rampa("navy", "slate_d", "slate"), "luce": Rampa("orange", "yellow", "white"), "sangue": Rampa("blue", "cyan", "white")}
_P = dict(giro=0.0, bob=0.0, braccia=0.0, bocca=0.4, gonfia=0.0, piega=0.0, lampo=False, x=0.0, onda=0.0, cala=0.0, sangue=0.0, salto=0.0)


def _pesce(tela, x, y, d, nome="pesce", s=1.0):
    segmento(tela, (x - 1.6 * s, y), (x + 1.6 * s, y), 1.7 * s, 1.5 * s, R["pesce"], nome, separa=False)
    L.pezza(tela, [(x - d * 2.6 * s, y), (x - d * 5.4 * s, y - 2.2 * s), (x - d * 5.4 * s, y + 2.2 * s)], R["pesce"], nome, separa=False)
    L.riga(tela, (x + d * 1.8 * s, y - 0.5), (x + d * 1.8 * s, y - 0.5), 0.5, "ink", nome)


def _berretto(tela, x, y, k=1.0, inc=0.0):
    segmento(tela, (x - 5 * k, y + 1 + inc), (x + 5 * k, y + 1 - inc), 1.5, 1.5, R["nastro"], "fascia", tappi=False)
    segmento(tela, (x - 4.4 * k, y - 1.6 + inc), (x + 4.4 * k, y - 1.6 - inc), 2.0, 2.0, R["berretto"], "berretto")
    L.punto(tela, x, y - 4, 1.2, None, "pon", "red")


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]
    cx, y0 = v.cx + p["x"] * u[0], v.piedi - 1
    c = p["cala"]
    if c >= 0.75:                                      # la pozza col berretto
        L.pezza(tela, [(cx - 20, y0), (cx - 11, y0 - 4), (cx + 6, y0 - 4.6), (cx + 20, y0 - 1), (cx + 11, y0 + 3), (cx - 9, y0 + 3)], R["acqua"], "pozza")
        L.riga(tela, (cx - 12, y0 - 1), (cx - 4, y0 - 2), 0.6, "cyan", "pozza")
        L.riga(tela, (cx + 6, y0 + 0.6), (cx + 13, y0), 0.6, "white", "pozza")
        _berretto(tela, cx - 2, y0 - 4, inc=1.0)
        if p["salto"]:
            t = p["salto"]
            _pesce(tela, cx + 6 + 14 * t, y0 - 4 - 15 * np.sin(min(t, 1) * np.pi), 1)
        for i in range(5 if c < 0.95 else 0):
            q = (cx - 18 + i * 9, y0 - 8 - (i * 7 % 9))
            L.punto(tela, q[0], q[1], 1.3, R["schiuma"], f"goccia{i}")
        return
    h = (36 + 4 * p["gonfia"] + p["bob"]) * (1 - c)
    inc = p["piega"] * (s or 0) * 9
    giu = p["piega"] * (0 if s else 3)
    w = (1 + 0.28 * p["gonfia"] + 0.6 * c) * (0.82 if s else 1)
    onda = lambda t: np.sin(t * 7 + p["giro"] * 2 * np.pi) * 1.1
    X = lambda t: cx + inc * t * t + onda(t)
    prof = ((0.0, 11.5), (0.06, 9.0), (0.16, 6.4), (0.32, 6.6), (0.5, 7.4), (0.64, 8.0), (0.72, 6.4), (0.77, 5.2), (0.86, 6.2), (0.95, 5.6), (1.0, 3.6))
    sx = [(X(t) - r * w, y0 - h * t + giu * t) for t, r in prof]
    dx = [(X(t) + r * w, y0 - h * t + giu * t) for t, r in prof]
    L.pezza(tela, sx + dx[::-1], R["acqua"], "corpo")
    for i in range(7):                                 # la schiuma ai piedi, che gira
        a = i * 0.9 + p["giro"] * 2 * np.pi
        L.punto(tela, cx + np.cos(a) * 12 * w, y0 - 0.5 + np.sin(a) * 1.8, 1.9 + 0.5 * np.sin(a * 2), R["schiuma"], "schiuma", uniti=("schiuma", "corpo"))
    C = lambda dx_, t: (X(t) + dx_ * w, y0 - h * t + giu * t)
    a = p["giro"] * 2 * np.pi                          # dentro: l'ancora, la lanterna, il pesce che gira
    q = C(-2.4, 0.34)
    L.riga(tela, (q[0], q[1] - 3), (q[0], q[1] + 3), 0.6, "blue_d", "ancora")
    L.riga(tela, (q[0] - 2, q[1] + 1.6), (q[0] + 2, q[1] + 1.6), 0.6, "blue_d", "ancora")
    q = C(2.6, 0.55)
    L.punto(tela, q[0], q[1], 1.9 + 0.5 * p["gonfia"], R["luce"], "lanterna", separa=False)
    if np.sin(a) > -0.2 or v.dir == "up":
        q = C(np.cos(a) * 4.2, 0.24 + 0.1 * np.sin(a))
        _pesce(tela, q[0], q[1], -1 if np.sin(a) > 0 else 1, s=0.85)
    for t, l in ((0.2, 3), (0.46, 4), (0.6, 2.4)):     # i riflessi che scorrono
        q, q2 = C(-5, t), C(-5 + l * 0.5, t + 0.07)
        L.riga(tela, q, q2, 0.6, "cyan", "corpo")
    for k in ((-1, 1) if not s else (u[0],)):          # le braccia in cascata
        b = np.radians(-62 + 120 * p["braccia"])
        sp = C(k * 7 if not s else u[0] * 2, 0.64)
        d = (np.cos(b) * k, -np.sin(b))
        m = (sp[0] + d[0] * 7, sp[1] + d[1] * 7)
        z = (min(max(m[0] + d[0] * 5, 6), tela.w - 7), min(max(m[1] + d[1] * 5 + 1.4, 6), y0 - 2))
        segmento(tela, sp, m, 2.6, 2.1, R["acqua"], f"braccio{k}", uniti=("corpo",))
        segmento(tela, m, z, 2.1, 2.4, R["chiara"], f"braccio{k}", uniti=(f"braccio{k}",))
        for i in range(3):
            j = (i / 3 + p["giro"]) % 1
            e = (z[0] + (i - 1) * 1.6, z[1] + 2 + j * 8)
            if e[1] < y0:
                L.punto(tela, e[0], e[1], 0.9 * (1 - 0.5 * j), R["chiara"], f"cade{k}{i}", separa=False)
    f = C(u[0] * 2.4, 0.87)
    if v.dir != "up":
        for k in ((-1, 1) if not s else (0,)):
            e = (f[0] + k * 2.3 * w, f[1] - 1)
            L.punto(tela, e[0], e[1], 1.2, None, f"occhio{k}", "white" if not p["lampo"] else "yellow", separa=False)
            if p["lampo"]:
                L.lampo(tela, e[0], e[1], f"lampo{k}", 0.9)
        r = 0.7 + 1.5 * p["bocca"]
        segmento(tela, (f[0] + u[0] * 0.8, f[1] + 2.4), (f[0] + u[0] * 0.8, f[1] + 2.4 + r * 0.8), r, r, None, "bocca", separa=False, colore_fisso=R["nastro"].toni[0])
    b = C(0, 1.0)
    _berretto(tela, b[0], b[1] - 0.5, inc=0.6 * np.sin(a))
    if p["onda"]:                                      # l'onda che canta
        for i in range(2):
            r = 9 + 11 * p["onda"] + i * 4
            for j in range(9):
                o = np.arctan2(u[1], u[0]) + (j - 4) * 0.2
                q = (f[0] + np.cos(o) * r, f[1] + 4 + np.sin(o) * r)
                if 4 < q[0] < tela.w - 5 and 4 < q[1] < tela.h - 5:
                    L.punto(tela, q[0], q[1], 1.5 - 0.5 * i, R["schiuma" if i else "chiara"], f"onda{i}", uniti=(f"onda{i}",))
    L.gocce(tela, cx, y0 - h * 0.6, p["sangue"], R["sangue"])


_B = dict(_P)
ANIM = {
    "idle": _mosse.serie(_B, [dict(giro=i / 6, bob=1.6 * np.sin(i * np.pi / 3), braccia=0.1 + 0.12 * np.sin(i * np.pi / 3), bocca=0.3 + 0.5 * (i % 3 == 1)) for i in range(6)], True),
    "walk": _mosse.serie(_B, [dict(giro=i / 8, piega=0.35 + 0.1 * np.sin(i * np.pi / 4), bob=1.8 * np.sin(i * np.pi / 2), braccia=0.25 + 0.2 * np.sin(i * np.pi / 4), bocca=0.4) for i in range(8)], True),
    # si riempie d'aria e di luce
    "anticipo": _mosse.serie(_B, [dict(gonfia=0.3, braccia=0.4, bocca=0.0, lampo=True), dict(gonfia=0.7, braccia=0.7, bocca=0.0, lampo=True, giro=0.2, piega=-0.2), dict(gonfia=1.0, braccia=0.95, bocca=0.1, lampo=True, giro=0.4, piega=-0.35), dict(gonfia=1.1, braccia=1.0, bocca=0.1, lampo=True, giro=0.6, piega=-0.4)], False),
    "attack": _mosse.serie(_B, [dict(gonfia=0.7, braccia=0.8, bocca=1.0, piega=0.2, onda=0.1, giro=0.7), dict(gonfia=0.2, braccia=0.55, bocca=1.5, piega=0.6, onda=0.5, giro=0.8), dict(gonfia=-0.2, braccia=0.5, bocca=1.6, piega=0.7, onda=0.95, giro=0.9), dict(gonfia=-0.3, braccia=0.45, bocca=1.3, piega=0.6, giro=0.0), dict(braccia=0.3, bocca=0.6, piega=0.3, giro=0.1), dict(giro=0.2, braccia=0.1)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-0.7, x=-2, bocca=1.2, sangue=1.0, braccia=0.8, giro=0.2), dict(piega=-0.8, x=-3, bocca=1.0, sangue=1.6, cala=0.2, braccia=0.5, giro=0.5), dict(piega=-0.5, x=-2, bocca=0.6, cala=0.15, braccia=0.2, giro=0.8), dict(piega=-0.2, x=-1, cala=0.05)], False),
    "death": _mosse.serie(_B, [dict(piega=-0.6, bocca=1.4, sangue=1.3, braccia=0.9), dict(piega=-0.2, bocca=1.2, sangue=1.7, cala=0.2, braccia=0.6, giro=0.3), dict(bocca=0.8, cala=0.42, braccia=0.2, giro=0.5), dict(bocca=0.5, cala=0.62, braccia=0.0, giro=0.7), dict(cala=0.8, salto=0.15), dict(cala=0.85, salto=0.5), dict(cala=0.9, salto=0.85), dict(cala=1.0), dict(cala=1.0), dict(cala=1.0)], False),
}
