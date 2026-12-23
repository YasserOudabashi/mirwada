"""L'Archivista Capo (boss dell'Archivio Sepolto), a griglia, cella 160: altissimo e magro, la veste lunga blu notte
coi bordi d'oro che striscia a terra, il cappuccio profondo e dentro una maschera di carta bianca scritta d'inchiostro
con gli occhi gialli che brillano; tre libri aperti gli girano intorno battendo le copertine; impugna una penna d'oca
gigante col pennino d'argento come una lancia. Raduna i libri in alto e te li scaglia addosso. Pose sue (_mosse.py).
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

PROVA = True
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=24.0, busto=26.0, spalle=11.0, fianchi=5.0, braccio=13.0, avambraccio=12.0,
              coscia=12.0, stinco=12.0, piede=4.0, collo=2.0)
R = {"pelle": Rampa("grey", "grey_l", "white"), "veste": Rampa("ink", "navy", "blue_d"),
     "oro": Rampa("orange_d", "amber", "yellow"), "carta": Rampa("grey_l", "white", "white"),
     "libro": Rampa("brown_dd", "red_d", "red"), "pagine": Rampa("tan", "cream", "white"),
     "penna": Rampa("grey", "grey_l", "white"), "argento": Rampa("slate", "grey_l", "white", riflesso="white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("slate", "grey", "grey_l"),
     "luce": Rampa("orange_d", "yellow", "white")}
M = {"K": colore("ink"), "E": colore("yellow"), "k": colore("slate_d")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=24.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="pelle",
         gamba="veste", piede="veste", camicia="oro", larghezza=(10.0, 13.0), spessore=1.9, testa_su=10.0,
         arma=dict(manico=6.0, guardia=0, lama=34.0, spessa=(1.0, 0.8), punta=4.0, rampa="argento", elsa="penna",
                   metallo="oro"))


def _cappuccio(tela, v, g, posa):
    """Il cappuccio profondo e la maschera di carta scritta con gli occhi gialli."""
    c = g["testa"] + g["su"] * 11.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)

    def f():
        x, y = v.xy(c)
        segmento(tela, (x - lato * 2, y - 2), (x - lato * 3, y + 6), 13.0, 12.0, R["veste"], "cappuccio")
        if v.dir != "up" and posa.get("cade", 0) > -45:
            mx = x + lato * 3
            segmento(tela, (mx, y + 2), (mx, y + 6), 7.0, 6.0, R["carta"], "maschera", separa=False)
            mo = M if not posa.get("lampo") else {**M, "E": colore("white")}
            occhi = (-4, 2) if lato == 0 else ((-4,) if lato < 0 else (2,))
            for ox in occhi:
                griglia(tela, ["KKK", "KEK"], mo, int(round(mx + ox)), int(round(y + 1)), "occhi", separa=False)
            for k in range(3):                       # le righe d'inchiostro sulla maschera
                griglia(tela, ["k.k.k"], M, int(round(mx - 3 + k)), int(round(y + 6 + k * 2)), "scritte", separa=False)
        segmento(tela, (x - 9, y + 11), (x + 9, y + 11), 1.0, 1.0, R["oro"], "bordo", separa=False)
    return (v.prof(g["testa"]) + 1.2, 3, f)


def _libro(k):
    """Uno dei tre libri aperti, ognuno alla sua profondita' (quello dall'altra parte passa dietro la testa). `giro`: gli
    girano intorno (1 = un terzo di giro: con tre libri il ciclo si chiude); `chiama`: li raduna in alto davanti a se';
    `volano`: partono in avanti, uno dopo l'altro; `cadono`: scendono a terra."""
    def pezzo(tela, v, g, posa):
        giro, chiama = posa.get("giro") or 0, posa.get("chiama") or 0
        volano, cadono = posa.get("volano") or 0, posa.get("cadono") or 0
        a = (k + giro) * 2 * np.pi / 3 + 0.5
        avanti = np.cross(g["su"], g["destra"])
        p = g["spalle_c"] - g["su"] * 8.0 + g["destra"] * np.cos(a) * 25 + avanti * np.sin(a) * 25
        p[2] += np.sin(a * 2) * 2.0
        x0 = (k - 1) * 17.0
        p = p * (1 - chiama) + np.array([x0, 24.0 + x0 * 0.7, 88.0 - abs(x0) * 0.4]) * chiama
        t = float(np.clip(volano * 1.5 - (abs(k - 1)) * 0.35, 0, 1))
        p = p * (1 - t) + np.array([x0 * 0.9, 58.0 - abs(x0) * 0.4, 26.0]) * t
        p[2] = p[2] * (1 - cadono) + 2.0 * cadono
        batte = (int(round(giro * 12)) + k) % 2      # le copertine battono come ali

        def f():
            x, y = v.xy(p)
            su = (3.2 if batte else -1.0) * (1 - cadono)
            if chiama > 0.7 and not cadono:           # brillano d'oro quando li ha chiamati
                segmento(tela, (x, y), (x, y), 6.0, 6.0, None, f"alone{k}", separa=False, colore_fisso=R["oro"].toni[1])
            if t > 0:                                # le pagine strappate che restano dietro
                for n in range(3):
                    q = v.xy(p - np.array([(n - 1) * 3.0, 9.0 + n * 6.0, -2.0 - n * 2.5]))
                    segmento(tela, (q[0] - 1, q[1]), (q[0] + 1, q[1] - 1), 1.0, 1.0, R["pagine"], f"strappo{k}{n}", separa=False)
            for s in (-1, 1):
                segmento(tela, (x, y + 1), (x + s * 5.6, y + 1 - su), 2.0, 2.0, R["libro"], f"libro{k}", uniti=(f"libro{k}",))
                segmento(tela, (x + s * 0.6, y - 0.2), (x + s * 5.0, y - 0.4 - su), 1.3, 1.3, R["pagine"], f"libro{k}",
                         separa=False)
            segmento(tela, (x, y - 0.6), (x, y + 1.6), 0.5, 0.5, None, f"libro{k}", separa=False, colore_fisso=colore("brown_dd"))
        return (v.prof(p) + (3.0 if t > 0 else 0), 2, f)
    return pezzo


def _piuma(tela, v, g, posa):
    """La piuma bianca in fondo alla penna (dietro la mano)."""
    d = g["arma_d"]
    pomo = g["arma_pomo"]

    def f():
        segmento(tela, v.xy(pomo), v.xy(pomo - d * 9), 2.6, 0.6, R["penna"], "piuma")
    return (v.prof(pomo) - 0.2, 2.4, f)


EXTRA = (_cappuccio, _libro(0), _libro(1), _libro(2), _piuma)
ANIM = _mosse.ARCHIVISTA


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
