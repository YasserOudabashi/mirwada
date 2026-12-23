"""Il Re dei Ratti (boss delle fogne di Mirwada: `balance.json boss`), a griglia, cella 160: un uomo enorme cucito al
suo branco. Corona di ferro arrugginito a punte, capelli grigi sporchi, faccia malata piena di cuciture, occhi rossi,
denti gialli; manto di pelli di ratto a brandelli che striscia a terra, braccia nude cucite, una mannaia arrugginita a
due mani, due ratti vivi sulle spalle e uno che esce dal manto. Respira pesante,
alza la mannaia e spacca il terreno; quando muore i ratti scappano. Pose sue (_mosse.py).
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

PROVA = True                 # cella 160: resta in arte/prova finche' i boss non hanno il loro posto nel gioco
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=23.0, busto=27.0, spalle=15.0, fianchi=6.5, braccio=12.0, avambraccio=11.0,
              coscia=11.5, stinco=11.5, piede=4.8, collo=1.0)
R = {"pelle": Rampa("brown", "skin_m", "skin_l"), "pelli": Rampa("ink", "slate_d", "slate"),
     "stracci": Rampa("ink", "brown_dd", "brown_d"), "cuoio": Rampa("brown_dd", "brown_d", "brown"),
     "ruggine": Rampa("brown_dd", "rust", "orange_d"), "ratto": Rampa("brown_dd", "brown_d", "brown"), "capelli": Rampa("slate", "grey", "grey_l"), "mannaia": Rampa("rust", "grey", "grey_l", riflesso="white"),
     "coda": Rampa("red_d", "pink", "pink"), "sangue": Rampa("red_d", "red_d", "red"),
     "luce": Rampa("red_d", "red", "pink")}
M = {"Y": colore("amber"), "O": colore("rust"), "h": colore("grey"), "H": colore("slate"), "S": colore("skin_l"),
     "d": colore("skin_m"), "x": colore("red_d"), "K": colore("ink"), "E": colore("red"), "w": colore("cream"),
     "m": colore("red_d"), "g": colore("grey")}
_CORONA = ["...Y....Y...Y....Y..", "..YOY..YOY.YOY..YOY.", "..YOOYYOOOYOOOYYOOY.", ".OOOOOOOOOOOOOOOOOO."]
# la testa grande (3 teste anche per lui) e' disegnata a pezzi tondi in _testa: la griglia di Enel resta vuota
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA


def _testa(tela, v, g, posa):
    """Testa grossa e tonda: capelli grigi sporchi, faccia malata con le cuciture, occhi rossi (che si accendono nel
    tell), bocca larga coi denti gialli, corona di ferro arrugginito a punte."""
    c = g["testa"] + g["su"] * 11.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    faccia_a_terra = posa.get("cade", 0) < -45

    def f():
        x, y = v.xy(c)
        dolore = posa.get("faccia") == "dolore"
        if v.dir == "up" or faccia_a_terra:
            segmento(tela, (x, y), (x, y), 12.0, 12.0, R["capelli"], "testa")
        else:
            segmento(tela, (x - lato * 3, y - 2), (x - lato * 3, y - 2), 12.0, 12.0, R["capelli"], "testa")
            segmento(tela, (x + lato * 2, y + 1.5), (x + lato * 2, y + 1.5), 10.5, 10.5, R["pelle"], "testa",
                     uniti=("testa",), separa=False)
            occhio = ["KKKK", "KEEE", "KEE."] if not dolore else ["KK..", ".KKK", "..KK"]
            mo = M if not posa.get("lampo") else {**M, "E": colore("white")}
            occhi = (-6, 2) if lato == 0 else ((-8,) if lato < 0 else (5,))
            for ox in occhi:
                griglia(tela, occhio if ox < 0 or lato > 0 else [r[::-1] for r in occhio], mo, int(round(x + ox)),
                        int(round(y)), "occhi", separa=False)
            bx = x - 4 + lato * 3
            griglia(tela, ["wmwmwmw", "mmmmmmm", ".wmwmw."] if not dolore else [".mmmmm.", "mKKKKKm", ".mmmmm."], M,
                    int(round(bx)), int(round(y + 5)), "bocca", separa=False)
            for k in range(4):                     # la cucitura storta sulla guancia
                griglia(tela, ["x", "."], M, int(round(x + 3 - lato * 2 + k)), int(round(y - 3 + k * 2)), "cucitura",
                        separa=False)
                griglia(tela, ["x"], M, int(round(x + 2 - lato * 2 + k)), int(round(y - 2 + k * 2)), "cucitura",
                        separa=False)
        if faccia_a_terra:                         # la corona gli rotola via davanti
            x, y = v.xy(np.array([-15.0, c[1] + 10.0, -12.0]))
        griglia(tela, _CORONA, M, int(round(x - 10)), int(round(y - 16)), "corona")
    return (v.prof(g["testa"]) + 1.2, 3, f)


S = dict(P.S, falde=16.0, sciarpa=False, fiale=False, busto="pelli", braccio="pelle", avambraccio="pelle",
         gamba="stracci", piede="stracci", camicia=None, larghezza=(12.5, 16.0), spessore=2.4, testa_su=9.0,
         arma=dict(manico=8.0, guardia=0, lama=24.0, spessa=(1.4, 1.4), punta=0, rampa="mannaia", elsa="cuoio",
                   metallo="ruggine"))


def _ratto(tela, v, c, verso, nome):
    """Un ratto piccolo appollaiato: corpo, testa col punto rosso, coda rosa che pende."""
    x, y = v.xy(c)
    segmento(tela, (x, y), (x + 5.0 * verso, y - 1.5), 4.4, 3.2, R["ratto"], nome)
    segmento(tela, (x + 7.0 * verso, y - 2.0), (x + 7.0 * verso, y - 2.0), 2.6, 2.6, R["ratto"], nome, uniti=(nome,))
    segmento(tela, (x + 5.0 * verso, y - 4.5), (x + 5.0 * verso, y - 4.5), 1.0, 1.0, R["coda"], nome, uniti=(nome,))
    segmento(tela, (x - 3.0 * verso, y + 0.5), (x - 6.5 * verso, y + 8.0), 0.8, 0.5, R["coda"], nome, uniti=(nome,))
    segmento(tela, (x + 6.6 * verso, y - 2.6), (x + 6.6 * verso, y - 2.6), 0.6, 0.6, R["luce"], nome, separa=False)


def _ratti(tela, v, g, posa):
    """I suoi ratti: saltellano sulle spalle e nel manto (`ratti`), e quando muore scappano via (`ratti_via`)."""
    n, via = int(posa.get("ratti") or 0), posa.get("ratti_via") or 0
    salto = lambda k: (0.0, 1.6, 2.6, 1.2)[(n + k) % 4]

    def f():
        if via:                                      # giu' dal corpo, a zampettate, ognuno dalla sua parte
            for i, (x, y) in enumerate(((1, 0.35), (-1, 0.1), (-0.8, 0.75))):
                p = np.array([x * (14 + via * 8.5), y * (10 + via * 5), 4.5 + 2.2 * ((via + i) % 2)])
                verso = 1 if v.xy(p)[0] >= v.cx else -1
                if abs(v.xy(p)[0] - v.cx) < 66:
                    _ratto(tela, v, p, verso, f"ratto_{i}")
            return
        fuori = {"down": -1, "up": 1, "left": 0, "right": 0}[v.dir]       # da che parte dello schermo sta la sua destra
        for i, (s, nome) in enumerate(((1, "ratto_d"), (-1, "ratto_s"))):
            p = g[f"spalla_{'r' if s > 0 else 'l'}"] + g["su"] * 7.0 + g["destra"] * s * 2.5 + np.array([0, 0, salto(i * 2)])
            if not fuori:                            # di profilo: solo quello sulla spalla vicina, dietro la testa
                if v.lato_visibile() != ("r" if s > 0 else "l"):
                    continue
                p = p - np.cross(g["su"], g["destra"]) * 12.0 - g["su"] * 2.0
            _ratto(tela, v, p, s * fuori or (-1 if v.dir == "left" else 1), nome)
        p = g["bacino"] - g["destra"] * 15.0 + g["su"] * 3.0 + np.array([0, 0, salto(1) * 0.6])     # al fianco sinistro
        _ratto(tela, v, p, -fuori or (-1 if v.dir == "left" else 1), "ratto_m")
    return (v.prof(g["spalle_c"]) + (9.0 if not via else 30.0), 3.5, f)


def _cuciture(tela, v, g, posa):
    """Cuciture rosse sulle braccia nude: tre punti per braccio."""
    def f():
        for lato in "lr":
            for k in range(3):
                p = g[f"gomito_{lato}"] + (g[f"mano_{lato}"] - g[f"gomito_{lato}"]) * (0.2 + k * 0.3)
                x, y = v.xy(p)
                segmento(tela, (x - 1.2, y), (x + 1.2, y), 0.4, 0.4, R["sangue"], "cuciture", separa=False)
    return (99, 1, f)


def _pancia_mannaia(tela, v, g, posa):
    """La pancia nuda cucita che sporge dal manto, e la lama larga e piatta della mannaia (non una clava)."""
    avanti = np.cross(g["su"], g["destra"])
    pc = g["bacino"] + g["su"] * 6.5 + avanti * 2.5
    d = g["arma_d"]
    pomo = g["arma_pomo"]
    perp = np.cross(d, np.array([0, 0, 1.0]))
    if np.linalg.norm(perp) < 0.2:
        perp = np.cross(d, np.array([0, 1.0, 0]))
    perp /= np.linalg.norm(perp)

    def pancia():
        if v.dir == "up":
            return
        x, y = v.xy(pc)
        segmento(tela, (x, y), (x, y + 2), 8.0, 8.5, R["pelle"], "pancia")
        for k in range(3):
            segmento(tela, (x - 4 + k * 3, y - 2 + k * 3), (x - 2 + k * 3, y - 1 + k * 3), 0.4, 0.4, R["sangue"],
                     "pancia_c", separa=False)

    def lama():
        a, b = pomo + d * 9.0 + perp * 3.0, pomo + d * 24.0 + perp * 3.0
        segmento(tela, v.xy(a), v.xy(b), 3.6, 4.2, R["mannaia"], "lama_m", tappi=False, piatto=0.7, uniti=("arma",))
        segmento(tela, v.xy(a + perp * 3.4), v.xy(b + perp * 3.8), 0.7, 0.7, R["ruggine"], "lama_m_filo",
                 separa=False)
    return [(v.prof(pc) + 0.4, 1.2, pancia), (v.prof(pomo + d * 15) + 0.1, 2.6, lama)]


def _pancia(tela, v, g, posa):
    return _pancia_mannaia(tela, v, g, posa)[0]


def _lama(tela, v, g, posa):
    return _pancia_mannaia(tela, v, g, posa)[1]


def _crepe(tela, v, g, posa):
    return _mosse.crepe(tela, v, g, posa, dove=(8.0, 44.0), s=2.3)


def _sassi(tela, v, g, posa):
    return _mosse.sassi(tela, v, g, posa, dove=(8.0, 44.0), s=2.1)


EXTRA = (_testa, _ratti, _cuciture, _pancia, _lama, _crepe, _sassi)
ANIM = _mosse.RE_DEI_RATTI


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
