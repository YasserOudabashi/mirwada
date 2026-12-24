"""La Soglia (personaggio, aspetto soglia: chi non ha ancora un volto suo), a griglia: chi teneva la tua Sedia; arrivo' fino alla
porta, senti' bussare e riconobbe la mano: era la sua. Una sagoma nera senza faccia col mantello, orlata dalla luce che passa
sotto una porta; al posto degli occhi due fessure di luce, e la mano destra e' piena di nocche consumate. Da fermo bussa
nell'aria, si ferma, e qualcuno dentro di lui bussa tre volte in risposta. Cammina come chi torna indietro."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.0, busto=12.0, spalle=5.4, fianchi=2.6, braccio=5.8, avambraccio=5.6, coscia=6.4, stinco=6.4, piede=2.4, collo=0.9)
R = {"pelle": Rampa("ink", "navy", "slate_d"), "nero": Rampa("ink", "ink", "navy"), "mantello": Rampa("ink", "navy", "purple_d"), "luce": Rampa("orange", "yellow", "white"), "cuoio": Rampa("ink", "ink", "navy"), "sangue": Rampa("orange", "yellow", "white")}
M = {"N": colore("ink"), "n": colore("navy"), "v": colore("purple_d"), "Y": colore("yellow"), "W": colore("white"), "o": colore("orange")}
TESTA = {
    "down": ["....vvvvvv....", "...vnnnnnnv...", "..vnnnnnnnnv..", "..vnNNNNNNnv..", "..vNNNNNNNNv..", "..vNNNNNNNNv..", "..vNYYNNYYNv..", "..vNWYNNYWNv..", "..vNNNNNNNNv..", "..nNNNNNNNNn..", "...nNNNNNNn...", "....nnnnnn...."],
    "up": ["....vvvvvv....", "...vnnnnnnv...", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..vnnnnnnnnv..", "..nnnnnnnnnn..", "...nnnnnnnn...", "....nnnnnn...."],
    "left": ["....vvvvvv....", "...vnnnnnnv...", "..vnnnnnnnnv..", "..NNNnnnnnnv..", "..NNNNnnnnnv..", "..NNNNnnnnnv..", "..YYNNnnnnnv..", "..WYNNnnnnnv..", "..NNNNnnnnnv..", "..NNNNnnnnn...", "...NNNnnnn....", "....nnnnn....."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="nero", braccio="nero", avambraccio="nero", gamba="nero", piede="nero", camicia=None, larghezza=(4.6, 5.2), testa_su=4.6, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _orlo(tela, v, g, posa):
    """La luce di sotto la porta: una riga chiara ai piedi e l'orlo del mantello acceso; pulsa quando qualcuno risponde."""
    k = posa.get("luce_p") or 0.3

    def f():
        x, y = v.cx, v.piedi + 0.6
        for r, c in ((2.0 * k + 0.6, "orange"), (1.0 * k + 0.4, "yellow")):
            L.riga(tela, (x - 11 - 3 * k, y), (x + 11 + 3 * k, y), r, c, "soglia_luce")
    return (-30, -5, f)


def _toc(tela, v, g, posa):
    k = posa.get("toc") or 0

    def f():
        if not k or v.dir == "up":
            return
        m = v.xy(g["mano_r"]) if k == 1 else v.xy(g["collo"] - g["su"] * 5 + np.array([0, 6.0, 0]))
        s = L.lato(v) or -1
        for i in range(3):
            a = (i - 1) * 0.6
            r = 4.4 if k == 1 else 5.6
            q = (m[0] + s * np.cos(a) * r, m[1] + np.sin(a) * r)
            L.riga(tela, q, (q[0] + s * np.cos(a) * 1.6, q[1] + np.sin(a) * 1.6), 0.5, "yellow", "toc")
        if k == 2:
            L.punto(tela, m[0], m[1], 1.6, R["luce"], "cuore", separa=False)
    return (v.prof(g["mano_r"]) + 5.0, 3.8, f)


EXTRA = (_orlo, A.gonna(R, "mantello", 13.0, 8.4), _toc)
_B = dict(piega=3, gamba_l=(3, 3, 3), gamba_r=(-3, 3, 3), braccio_l=(4, 12, 10), braccio_r=(6, 12, 12), arma=(60, 0), luce_p=0.3)
ANIM = {
    "idle": _mosse.serie(_B, [dict(), dict(braccio_r=(82, 6, 60), respiro=0.4), dict(braccio_r=(92, 6, 30), toc=1, respiro=0.6, luce_p=0.5), dict(braccio_r=(80, 10, 60), luce_p=0.2, testa_off=(0, 0.3, 0)), dict(braccio_r=(40, 10, 60), toc=2, luce_p=1.0, testa_off=(0, 0.6, -0.9)), dict(toc=2, luce_p=0.7, testa_off=(0, 0.6, -0.9))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.7, 0, 0.4, 2), [dict(piega=2, luce_p=0.3 + 0.2 * (i % 4 == 0), gonna=1.6 * np.sin(i * np.pi / 4), testa_off=(0, -0.6, 0)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
