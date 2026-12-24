"""Enel con addosso quello che ha equipaggiato (US-8C08): stesso corpo, stesse mosse e stessa faccia di personaggio.py; cambiano
l'arma e cio' che porta sul busto. I disegni (vocabolario chiuso, data/schema/equip_slots.json "disegni"):

arma: spadone (quello di sempre), spada (corta, di ferro grezzo, al fianco), lama_rossa (ricurva e seghettata, gocciola),
ascia (manico lungo, due tagli diversi: uno per la legna, uno no).
armatura: cappotto (quello di sempre), cuoio (corazza a scaglie con le fibbie e uno spallaccio solo), espiazione (piastre nere con la
crepa rossa e le punte girate verso dentro), scudo (il cappotto, e uno scudo di doghe rinforzate al braccio)."""
from types import SimpleNamespace

import numpy as np

from . import _libera as L, personaggio as P
from ..pixel import Rampa, colore, griglia, segmento

RAMPE = {**P.R, "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "ferro_s": Rampa("ink", "navy", "slate_d"), "piastra": Rampa("navy", "slate_d", "slate"), "rossa": Rampa("brown_dd", "red_d", "red", riflesso="pink"), "cuoio_c": Rampa("brown_dd", "brown_d", "orange_d"), "cuoio_s": Rampa("ink", "brown_dd", "brown_d"),
         "legno": Rampa("brown_d", "brown", "tan"), "ottone": Rampa("orange_d", "amber", "yellow"), "crepa": Rampa("red_d", "red", "orange")}


def _dopo(v, g, lato="r"):
    """Subito dopo il braccio di quel lato (che cosi' ci sta sotto)."""
    return v.prof(g[f"gomito_{lato}"]) * 0.5 + v.prof(g[f"mano_{lato}"]) * 0.5 + (2.6 if v.lato_visibile() == lato else 0) + 0.25


def _asse(g):
    d = g["arma_d"]
    p = np.cross(d, np.array([0, 0, 1.0]))
    if np.linalg.norm(p) < 0.2:
        p = np.cross(d, np.array([0, 1.0, 0]))
    return g["arma_pomo"], d, p / np.linalg.norm(p)


def _con_arma(f, dove):
    def extra(tela, v, g, posa):
        pomo, d, p = _asse(g)
        schiena = posa.get("arma_su", "mano") == "schiena"
        return v.prof(pomo + d * dove) - (1.5 if schiena else 0) + 0.02, 2.6, lambda: f(tela, v, pomo, d, p)
    return extra


def _ascia(tela, v, pomo, d, p):
    """Il ferro si vede sempre di piatto (perpendicolare al manico sullo schermo): di taglio sarebbe un bastone."""
    a, b = np.array(v.xy(pomo + d * 10)), np.array(v.xy(pomo + d * 20))
    u = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    n = np.array((-u[1], u[0])) * (-1 if v.dir in ("down", "left") else 1)
    corto = min(1.0, 0.45 + np.linalg.norm(b - a) / 10 * 0.55)          # puntata verso chi guarda si accorcia
    q = lambda t, e: tuple(b + u * (t - 20) * corto + n * e)
    L.pezza(tela, [q(14.4, 1), q(12.8, 6), q(17, 7.2), q(21.2, 5.8), q(19.4, 1)], RAMPE["ferro"], "scure")
    L.pezza(tela, [q(15.4, -1), q(15.0, -4.2), q(18.8, -4.2), q(18.6, -1)], RAMPE["ferro_s"], "scure2")
    segmento(tela, q(13.4, 6.2), q(20.6, 6.0), 0.6, 0.6, None, "scure", separa=False, colore_fisso=colore("white"))
    segmento(tela, q(15.0, 0), q(19.2, 0), 1.2, 1.2, RAMPE["legno"], "ghiera")


def _denti(tela, v, pomo, d, p):
    q = lambda t, e: v.xy(pomo + d * t + p * e)
    for i in range(4):
        segmento(tela, q(9 + i * 3, 0.8), q(10.4 + i * 3, 2.7), 0.9, 0.4, RAMPE["rossa"], "arma", uniti=("arma",))
    segmento(tela, q(18.6, 0), q(21.4, 1.8), 1.0, 0.4, RAMPE["rossa"], "arma", uniti=("arma",))
    x, y = q(17, 0)
    griglia(tela, ["r", "R"], {"r": colore("red"), "R": colore("red_d")}, int(round(x)), int(round(y + 3)), "goccia", separa=False)


ARMI = {
    "spadone": ({}, ()),
    "spada": (dict(manico=3.8, guardia=2.4, lama=15.4, spessa=(1.25, 0.95), punta=1.8, rampa="ferro", elsa="cuoio", metallo="cuoio"), ()),
    "lama_rossa": (dict(manico=4.6, guardia=2.2, lama=18.4, spessa=(1.4, 1.15), punta=0.0, rampa="rossa", elsa="cuoio", metallo="ferro_s"), (_con_arma(_denti, 11),)),
    "ascia": (dict(manico=6.0, guardia=0, lama=20.0, spessa=(0.95, 0.95), punta=0.0, rampa="legno", elsa="cuoio", metallo="ottone"), (_con_arma(_ascia, 17),)),
}


def _busto(v, g):
    a, b = np.array(v.xy(g["bacino"] + g["su"] * 0.5)), np.array(v.xy(g["collo"]))
    return a, b, (b - a) / max(np.linalg.norm(b - a), 0.1)


def _cuoio(tela, v, g, posa):
    def f():
        a, b, u = _busto(v, g)
        n = np.array((-u[1], u[0]))
        if abs(posa.get("cade", 0)) < 30:
            for k, t in enumerate((0.18, 0.42, 0.66)):          # le file di scaglie
                c = a + (b - a) * t
                w = (4.4, 4.8, 5.0)[k] * (1 if v.dir in ("down", "up") else 0.62)
                segmento(tela, tuple(c - n * w), tuple(c + n * w), 0.6, 0.6, None, "busto", separa=False, colore_fisso=colore("brown_dd"))
                if v.dir != "up":
                    for e in (-0.55, 0.45):
                        x, y = c + n * w * e
                        griglia(tela, ["o"], {"o": colore("amber")}, int(round(x)), int(round(y - 1)), "busto", separa=False)
        if v.dir == "down":                            # la cinghia di traverso
            segmento(tela, tuple(a + n * 4 + u * 2), tuple(b - n * 3.6 - u * 1.6), 0.8, 0.8, RAMPE["cuoio_s"], "cinghia", separa=False)
    return v.prof(g["bacino"]) + 0.02, 1.1, f


def _spallaccio(rampa, r, lati, punte=False):
    def fai(lato):
        def extra(tela, v, g, posa):
            def f():
                s, e = np.array(v.xy(g[f"spalla_{lato}"])), np.array(v.xy(g[f"gomito_{lato}"]))
                c = s + (e - s) * 0.12
                L.punto(tela, c[0], c[1] - 0.5, r, RAMPE[rampa], f"spallaccio_{lato}")
                if punte:
                    for q in (-1, 1):
                        segmento(tela, (c[0] + q * 1.4, c[1] - r + 0.4), (c[0] + q * 2.2, c[1] - r - 2.4), 0.8, 0.3, RAMPE[rampa], f"spallaccio_{lato}", uniti=(f"spallaccio_{lato}",))
            return _dopo(v, g, lato), 2.15, f
        return extra
    return tuple(fai(x) for x in lati)


def _espiazione(tela, v, g, posa):
    def f():
        a, b, u = _busto(v, g)
        n = np.array((-u[1], u[0]))
        if v.dir == "down":                            # la crepa rossa sul petto, a croce storta
            c = a + (b - a) * 0.52
            segmento(tela, tuple(c - u * 4.4), tuple(c + u * 4.2), 0.9, 0.9, RAMPE["crepa"], "crepa", separa=False)
            segmento(tela, tuple(c - n * 3.4 + u * 1.2), tuple(c + n * 3.0 + u * 0.2), 0.9, 0.9, RAMPE["crepa"], "crepa", separa=False)
        for t in (0.12, 0.34):
            c, w = a + (b - a) * t, 4.6 * (1 if v.dir in ("down", "up") else 0.6)
            segmento(tela, tuple(c - n * w), tuple(c + n * w), 0.5, 0.5, None, "busto", separa=False, colore_fisso=colore("slate"))
    return v.prof(g["bacino"]) + 0.02, 1.1, f


def _drappo(tela, v, g, posa):
    """Il lembo rosso che pende dalla cintura dell'espiazione."""
    def f():
        if v.dir == "up" or abs(posa.get("cade", 0)) > 30:
            return
        a = v.xy(g["bacino"] + np.array([0, 1.6, 0]))
        s = L.lato(v) or 0
        L.pezza(tela, [(a[0] - 2.4 + s, a[1]), (a[0] + 2.4 + s, a[1]), (a[0] + 2.0 + s, a[1] + 8), (a[0] + s * 1.4, a[1] + 6.4), (a[0] - 2.0 + s, a[1] + 8.4)], RAMPE["rossa"], "drappo")
    return max(v.prof(g["ginocchio_l"]), v.prof(g["ginocchio_r"])) + 0.4, 1.6, f


def _scudo(tela, v, g, posa):
    c = (g["gomito_l"] + g["mano_l"]) / 2 + np.cross(g["su"], g["destra"]) * 0.8

    def f():
        x, y = v.xy(c)
        s = 0.72 if v.dir in ("left", "right") else 1.0
        L.pezza(tela, [(x - 5.6 * s, y - 6), (x, y - 7.4), (x + 5.6 * s, y - 6), (x + 5.2 * s, y + 2), (x, y + 8), (x - 5.2 * s, y + 2)], RAMPE["ferro"], "scudo")
        L.pezza(tela, [(x - 4.2 * s, y - 4.8), (x, y - 5.8), (x + 4.2 * s, y - 4.8), (x + 3.9 * s, y + 1.4), (x, y + 6), (x - 3.9 * s, y + 1.4)], RAMPE["legno"], "scudo_l", uniti=("scudo",))
        for e in (-1.8, 1.8):
            L.riga(tela, (x + e * s, y - 4.6), (x + e * s, y + 3), 0.4, "brown_dd", "scudo_l")
        L.punto(tela, x, y - 1, 1.7, RAMPE["ferro"], "umbone")
    return v.prof(c) + (4.0 if v.dir == "left" else 0.5), 2.2, f


ARMATURE = {
    "cappotto": ({}, ()),
    "cuoio": (dict(busto="cuoio_c", falde=4.0, camicia=None, larghezza=(5.8, 6.9)), (_cuoio, *_spallaccio("cuoio_c", 3.4, "l"))),
    "espiazione": (dict(busto="piastra", falde=0, camicia=None, braccio="ferro_s", larghezza=(5.8, 7.2), sciarpa=True), (_espiazione, _drappo, *_spallaccio("piastra", 3.0, "lr", punte=True))),
    "scudo": ({}, (_scudo,)),
}


def modulo(arma, armatura):
    """Una figura come i moduli di questa cartella: R, M, TESTA, DOLORE, CORPO, S, ANIM, EXTRA, disegna."""
    (a, ea), (b, eb) = ARMI[arma], ARMATURE[armatura]
    st = SimpleNamespace(R=RAMPE, M=P.M, TESTA=P.TESTA, DOLORE=P.DOLORE, CORPO=P.CORPO, ANIM=P.ANIM, EXTRA=(*ea, *eb), S={**P.S, **b, "arma": {**P.S["arma"], **a}, **({"fodero": "fianco"} if arma == "spada" else {})})
    st.disegna = lambda tela, v, g, posa: P.disegna(tela, v, g, posa, st)
    return st
