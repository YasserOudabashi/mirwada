"""Il corvo veggente (pet, specie `corvo_veggente`), a griglia: tre occhi (quello in mezzo e' azzurro e guarda domani), penne
nere coi riflessi viola, un anello d'ottone alla zampa e nel becco una chiave che non apre ancora niente. A terra saltella e
piega la testa; quando segue Enel vola basso; attacca in picchiata."""
import numpy as np

from . import _libera as L, _mosse
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True
CORPO = L.Libera()
R = {"penne": Rampa("ink", "navy", "purple_d"), "ala": Rampa("ink", "purple_d", "purple"), "becco": Rampa("slate_d", "slate", "grey"), "ottone": Rampa("orange_d", "amber", "yellow"), "zampe": Rampa("ink", "slate_d", "slate"), "occhio": Rampa("blue", "cyan", "white"), "sangue": Rampa("red_d", "red_d", "red")}
_P = dict(su=0.0, x=0.0, ali=None, inclina=0.0, testa=0.0, gira=0.0, becco=0, occhio=1, a_terra=0.0, sangue=0.0, penne=0, lampo=False)


def _ala(tela, x, y, s, a, nome, corta=1.0):
    d = np.radians(a)
    g = (x + s * 7 * corta * np.cos(d * 0.7), y - 7 * np.sin(d))
    p = (g[0] + s * 8 * corta * np.cos(d * 0.8 - 0.25), g[1] - 8 * np.sin(d * 0.8 - 0.25))
    segmento(tela, (x, y), g, 2.4, 2.0, R["ala"], nome)
    segmento(tela, g, p, 2.0, 0.9, R["ala"], nome, uniti=(nome,))
    for i in range(5):
        t = i / 4
        b = (x + (g[0] - x) * t * 1.6, y + (g[1] - y) * t * 1.6) if t < 0.6 else (g[0] + (p[0] - g[0]) * (t - 0.4) * 1.6, g[1] + (p[1] - g[1]) * (t - 0.4) * 1.6)
        segmento(tela, b, (b[0] + s * 2.6 * t, b[1] + 5.5 + 1.5 * np.sin(t * 3)), 1.3, 0.5, R["ala"], nome, uniti=(nome,))


def _testa(tela, x, y, s, p, davanti, dietro):
    L.punto(tela, x, y, 4.0, R["penne"], "testa")
    for i in (-1, 0, 1):                               # il ciuffo spettinato
        segmento(tela, (x + i * 1.4 - s * 1.2, y - 3), (x + i * 2.0 - s * 2.6, y - 6.2 + abs(i)), 0.9, 0.4, R["penne"], "testa", uniti=("testa",))
    if dietro:
        return
    c = "white" if p["lampo"] else "amber"
    if davanti:
        segmento(tela, (x, y + 1.6), (x, y + 4.6), 1.5, 0.5, R["becco"], "becco")
        for e in (-2.2, 2.2):
            L.punto(tela, x + e, y - 0.4, 1.0, None, "testa", c, separa=False)
        q = (x, y - 2.4)
    else:
        segmento(tela, (x + s * 3, y + 0.8), (x + s * 8.4, y + 1.6 + (1 if p["becco"] else 0)), 1.5, 0.5, R["becco"], "becco")
        if p["becco"]:
            segmento(tela, (x + s * 3, y + 1.8), (x + s * 7, y + 4.6), 1.0, 0.5, R["becco"], "becco2")
        L.punto(tela, x + s * 1.8, y - 0.4, 1.0, None, "testa", c, separa=False)
        q = (x + s * 0.8, y - 2.8)
    if p["occhio"]:                                    # il terzo occhio
        L.punto(tela, *q, 1.7 if p["lampo"] else 1.3, R["occhio"], "terzo", separa=False)
        L.riga(tela, q, q, 0.5, "ink", "terzo")
    if not p["becco"] and not p["a_terra"]:            # la chiave
        k = (x + s * 7.4, y + 2.4) if not davanti else (x, y + 5.4)
        L.riga(tela, k, (k[0], k[1] + 3.6), 0.6, "amber", "chiave", separa=True)
        L.punto(tela, k[0], k[1] + 5.0, 1.3, R["ottone"], "chiave", uniti=("chiave",))


def disegna(tela, v, g, posa):
    p = {k: (posa.get(k) if posa.get(k) is not None else d) for k, d in _P.items()}
    s = L.lato(v) or 0
    cx, b = v.cx + p["x"] * s, v.piedi
    if v.dir in ("down", "up"):
        b += p["x"] * (0.6 if v.dir == "down" else -0.6)
    lat = s or 1
    if p["a_terra"]:
        y = b - 3
        segmento(tela, (cx - 6, y), (cx + 4, y), 3.2, 3.8, R["penne"], "corpo")
        _ala(tela, cx - 1, y - 1, -1, 40 - 50 * p["a_terra"], "ala")
        _testa(tela, cx + 8, y + 0.5, 1, dict(p, occhio=0), False, False)
        for e in (-4, -1):
            segmento(tela, (cx + e, y - 3), (cx + e + 1, y - 7), 0.7, 0.5, R["zampe"], f"z{e}")
        for i in range(int(round(p["penne"]))):
            L.riga(tela, (cx - 14 + i * 9, y - 10 + (i * 5 % 8)), (cx - 12 + i * 9, y - 9 + (i * 5 % 8)), 0.7, "purple", f"pen{i}", separa=True)
        return
    y = b - 9 - p["su"]
    vola = p["ali"] is not None
    if vola and s:
        _ala(tela, cx, y - 2, -lat * 0.4, p["ali"], "ala_d", 0.8)
    if vola and not s:
        for e in (-1, 1):
            _ala(tela, cx + e * 3, y - 2, e, p["ali"], f"ala{e}")
    for e in (-1.6, 1.6):                              # le zampe
        fine = (cx + e + (lat * -3 if vola else 0), y + 8 if not vola else y + 6)
        segmento(tela, (cx + e, y + 3), fine, 0.8, 0.7, R["zampe"], f"z{e}")
        if not vola:
            L.riga(tela, (fine[0] - 1.6, b - 0.6), (fine[0] + 2, b - 0.6), 0.6, "slate_d", f"z{e}")
    L.punto(tela, cx + 1.6, y + 5, 1.1, R["ottone"], "anello")
    if s:
        a = np.radians(p["inclina"])
        coda = (cx - s * 11 * np.cos(a), y + 3 - 8 * np.sin(-a) * 0.4)
        segmento(tela, (cx - s * 4, y + 1), coda, 2.2, 1.6, R["penne"], "coda")
        segmento(tela, (cx - s * 4, y + 1.6), (cx + s * 3, y - 2 + p["inclina"] * 0.05), 3.8, 4.4, R["penne"], "corpo")
        if vola:
            _ala(tela, cx, y - 2, -lat * 0.55, p["ali"], "ala_v", 1.0)
        else:
            segmento(tela, (cx + s * 2, y - 1), (cx - s * 8, y + 3), 2.8, 1.0, R["ala"], "ala_v")
        _testa(tela, cx + s * 5 + s * p["testa"] * 0.3, y - 7 + abs(p["testa"]) * 0.2 + p["inclina"] * 0.09, s, p, False, False)
    else:
        if v.dir == "up":
            _testa(tela, cx + p["testa"] * 0.4, y - 7, 1, p, True, True)
        segmento(tela, (cx, y + 2), (cx, y - 2), 4.0, 4.6, R["penne"], "corpo")
        if not vola:
            for e in (-1, 1):
                segmento(tela, (cx + e * 4, y - 2), (cx + e * 4.2, y + 5), 2.0, 1.0, R["ala"], f"ala{e}")
        if v.dir == "up":
            segmento(tela, (cx, y + 3), (cx, y + 8), 2.6, 2.0, R["penne"], "coda")
        else:
            _testa(tela, cx + p["testa"] * 0.4, y - 7, 1, p, True, False)
    if p["sangue"]:
        L.gocce(tela, cx, y - 2, p["sangue"], R["sangue"])
    for i in range(int(round(p["penne"]))):
        L.riga(tela, (cx - 10 + i * 8, y + 2 + (i * 7 % 9)), (cx - 8 + i * 8, y + 3 + (i * 7 % 9)), 0.7, "purple", f"pen{i}", separa=True)


def _serie(pose, ciclo=True):
    n = len(pose)
    return {"chiavi": [(i / n if ciclo else i / (n - 1), {**_P, **q}) for i, q in enumerate(pose)]}


ANIM = {
    "idle": _serie([dict(), dict(testa=5, su=0.4), dict(testa=0, becco=0, occhio=1, lampo=False, su=0.0), dict(testa=-5, su=1.6)]),
    "walk": _serie([dict(ali=62, su=9), dict(ali=28, su=10.5), dict(ali=-18, su=12), dict(ali=-48, su=12.5), dict(ali=-10, su=11), dict(ali=40, su=9.5)]),
    "attack": _serie([dict(ali=74, su=15, x=-3, inclina=-12, lampo=True), dict(ali=20, su=5, x=9, inclina=34, becco=1), dict(ali=-20, su=6, x=7, inclina=16, becco=1), dict(ali=40, su=8, x=2)], ciclo=False),
    "hurt": _serie([dict(ali=66, su=5, x=-4, inclina=-20, becco=1, sangue=0.6, penne=1), dict(ali=20, su=3, x=-4, becco=1, sangue=1.1, penne=2), dict(x=-1)], ciclo=False),
    "death": dict(_serie([dict(ali=70, su=6, becco=1, sangue=0.8, penne=1), dict(ali=30, su=3, inclina=24, becco=1, penne=2), dict(a_terra=0.3, penne=3), dict(a_terra=0.7, penne=3), dict(a_terra=1.0, penne=2), dict(a_terra=1.0, penne=1)], ciclo=False), vista="right"),
}
