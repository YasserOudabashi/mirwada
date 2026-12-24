"""Enel con addosso quello che ha equipaggiato (US-8C08): stesso corpo, stesse mosse e stessa faccia di personaggio.py; cambiano
l'arma e cio' che porta sul busto. I disegni (vocabolario chiuso, data/schema/equip_slots.json "disegni"):

arma: mani (niente: US-8C33, Enel era un impiegato di dogana e finche' non ha un'arma tira pugni), spadone, spada (corta, di ferro grezzo, al fianco), lama_rossa (ricurva e seghettata, gocciola),
ascia (manico lungo, due tagli diversi: uno per la legna, uno no).
accessorio (sopra tutto il resto, in fogli a parte che il gioco mette sopra la figura): amuleto (il disco d'argento al collo), anello_richiamo
(viola) e anello_cristallo (azzurro) alla mano sinistra.
armatura: cappotto (quello di sempre), cuoio (corazza a scaglie con le fibbie e uno spallaccio solo), espiazione (piastre nere con la
crepa rossa e le punte girate verso dentro), scudo (il cappotto, e uno scudo di doghe rinforzate al braccio)."""
from types import SimpleNamespace

import numpy as np

from . import _libera as L, personaggio as P
from ..pixel import Rampa, colore, griglia, segmento

RAMPE = {**P.R, "ferro": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "ferro_s": Rampa("ink", "navy", "slate_d"), "piastra": Rampa("navy", "slate_d", "slate"), "rossa": Rampa("brown_dd", "red_d", "red", riflesso="pink"), "cuoio_c": Rampa("brown_dd", "brown_d", "orange_d"), "cuoio_s": Rampa("ink", "brown_dd", "brown_d"),
         "legno": Rampa("brown_d", "brown", "tan"), "ottone": Rampa("orange_d", "amber", "yellow"), "crepa": Rampa("red_d", "red", "orange")}


# --- a mani nude (US-8C33): guardia da pugile di strada, un diretto, un gancio caricato con tutto il corpo, gli avambracci fasciati incrociati
PUGNI = dict(braccio_r=(58, 18, 92), braccio_l=(70, -4, 84), gamba_l=(18, 5, 12), gamba_r=(-14, 5, 12), piega=8)
# da davanti e da dietro il pugno dritto si perderebbe nel corpo: verso chi guarda va in basso, di spalle in alto, piu' in fuori
VERSO = {"down": dict(gira=-8, braccio_r=(44, 4, 0), braccio_l=(20, 26, 120)), "up": dict(gira=-14, braccio_r=(128, 34, 0), braccio_l=(24, 26, 110))}
A_MANI_NUDE = {
    "attack_light": {"chiavi": [
        (0.0, dict(PUGNI)),
        (1 / 7, dict(PUGNI, gira=20, braccio_r=(24, 34, 112), braccio_l=(74, -4, 74))),
        (2 / 7, dict(PUGNI, gira=34, braccio_r=(4, 38, 122), braccio_l=(78, -6, 66), piega=5, avanti=-0.5)),
        (3 / 7, dict(PUGNI, gira=-30, braccio_r=(90, -2, 0), braccio_l=(34, 16, 108), avanti=3.5, piega=15, gamba_l=(32, 5, 22), gamba_r=(-24, 5, 6), per_vista=VERSO)),
        (4 / 7, dict(PUGNI, gira=-36, braccio_r=(88, -8, 6), braccio_l=(30, 18, 110), avanti=3.5, piega=16, gamba_l=(32, 5, 22), gamba_r=(-24, 5, 6), per_vista=VERSO)),
        (6 / 7, dict(PUGNI, gira=-10, avanti=1)),
        (1.0, dict(PUGNI))]},
    "attack_heavy": {"chiavi": [
        (0.0, dict(PUGNI)),
        (2 / 11, dict(PUGNI, gira=26, piega=16, braccio_r=(-8, 34, 104), braccio_l=(78, -4, 58), gamba_l=(26, 6, 30), gamba_r=(-10, 6, 20))),
        (5 / 11, dict(PUGNI, gira=48, piega=26, braccio_r=(-44, 30, 100), braccio_l=(88, -4, 34), avanti=1.0, gamba_l=(34, 8, 50), gamba_r=(-14, 8, 30), tieni=True)),
        (6 / 11, dict(PUGNI, gira=-34, piega=22, braccio_r=(100, 2, 0), braccio_l=(-24, 22, 70), avanti=6, gamba_l=(44, 6, 34), gamba_r=(-38, 6, 6), per_vista=VERSO)),
        (7 / 11, dict(PUGNI, gira=-52, piega=26, braccio_r=(94, -12, 8), braccio_l=(-30, 26, 70), avanti=6.5, gamba_l=(44, 6, 40), gamba_r=(-38, 6, 8), per_vista=VERSO)),
        (9 / 11, dict(PUGNI, gira=-26, piega=18, braccio_r=(66, -4, 50), braccio_l=(20, 16, 90), avanti=3.5, gamba_l=(30, 6, 28), gamba_r=(-22, 6, 14))),
        (1.0, dict(PUGNI))]},
    "parry": {"chiavi": [
        (0.0, dict(PUGNI, braccio_r=(76, -16, 96), braccio_l=(84, -16, 92), piega=10, avanti=1.5, gamba_l=(22, 6, 18), gamba_r=(-18, 6, 14))),
        (1 / 3, dict(PUGNI, braccio_r=(80, -20, 92), braccio_l=(88, -20, 88), piega=13, avanti=2, gamba_l=(24, 6, 22), gamba_r=(-20, 6, 16), scintilla=True)),
        (2 / 3, dict(PUGNI, braccio_r=(72, -14, 96), braccio_l=(80, -14, 92), piega=8, avanti=1, gamba_l=(20, 6, 18), gamba_r=(-16, 6, 14))),
        (1.0, dict(PUGNI))]},
}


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
    "mani": (dict(manico=0, guardia=0, lama=0, spessa=(0, 0), punta=0, rampa="lama", elsa="cuoio", metallo="oro"), ()),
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


def _amuleto(tela, v, g, posa):
    """La catenina e il disco d'argento con la falce, sopra la sciarpa."""
    c = g["collo"] - g["su"] * 5.6 + np.cross(g["su"], g["destra"]) * 3.6

    def f():
        if v.dir == "up" or abs(posa.get("cade", 0)) > 30:
            return
        x, y = v.xy(c)
        k = v.xy(g["collo"] + np.cross(g["su"], g["destra"]) * 2.4 - g["su"] * 1.6)
        for e in ((-1.8, 1.8) if v.dir == "down" else (0,)):
            segmento(tela, (k[0] + e, k[1]), (x, y - 1), 0.45, 0.45, None, "addosso", separa=False, colore_fisso=colore("grey_l"))
        griglia(tela, [".lll.", "lwooL", "lwowL", "lwooL", ".LLL."] if v.dir == "down" else [".l", "lw", "lw", "lL", ".L"], {"l": colore("white"), "w": colore("grey_l"), "L": colore("grey"), "o": colore("blue_d")},
                int(round(x - (2.5 if v.dir == "down" else 1))), int(round(y - 1)), "addosso")
    return v.prof(c) + 1.4, 1.4, f


def _anello(gemma, luce):
    def extra(tela, v, g, posa):
        def f():
            x, y = v.xy(g["mano_l"])
            griglia(tela, ["LG", "gG"], {"L": colore("white"), "G": colore(gemma), "g": colore(luce)}, int(round(x - 1)), int(round(y - 1)), "addosso")
        return _dopo(v, g, "l"), 2.5, f
    return extra


ACCESSORI = {"amuleto": _amuleto, "anello_richiamo": _anello("purple", "pink"), "anello_cristallo": _anello("cyan", "blue")}


def modulo(arma, armatura, accessorio=None):
    """Una figura come i moduli di questa cartella: R, M, TESTA, DOLORE, CORPO, S, ANIM, EXTRA, disegna."""
    (a, ea), (b, eb) = ARMI[arma], ARMATURE[armatura]
    st = SimpleNamespace(R=RAMPE, M=P.M, TESTA=P.TESTA, DOLORE=P.DOLORE, CORPO=P.CORPO, ANIM={**P.ANIM, **(A_MANI_NUDE if arma == "mani" else {})}, EXTRA=(*ea, *eb, *((ACCESSORI[accessorio],) if accessorio else ())), S={**P.S, **b, "arma": {**P.S["arma"], **a}, **({"fodero": "fianco"} if arma == "spada" else {})})
    st.disegna = lambda tela, v, g, posa: P.disegna(tela, v, g, posa, st)
    return st
