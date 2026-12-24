"""Enel con l'arma di luce (aspetto `arma_luce`, data/forms.json): lo stesso Enel, ma lo spadone e' una lama di luce del
crepuscolo, piu' larga, col filo bianco; la luce gli accende le mani e il bordo della sciarpa."""
import sys

from . import personaggio as P
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True
CORPO = P.CORPO
R = {**P.R, "lama": Rampa("orange", "yellow", "white"), "sciarpa": Rampa("red_d", "orange", "yellow"), "bende": Rampa("tan", "cream", "white")}
M, TESTA, DOLORE = P.M, P.TESTA, P.DOLORE
S = {**P.S, "arma": {**P.S["arma"], "lama": 18.2, "spessa": (2.2, 1.8)}}
ANIM = P.ANIM


def _filo(tela, v, g, posa):
    pomo, d = g["arma_pomo"], g["arma_d"]

    def f():
        segmento(tela, v.xy(pomo + d * 6.4), v.xy(pomo + d * 19), 0.6, 0.5, None, "arma", separa=False, colore_fisso=colore("white"))
    schiena = posa.get("arma_su", "mano") == "schiena"
    return v.prof(pomo + d * 12.9) - (1.5 if schiena else 0) + 0.01, 2.6, f


EXTRA = (_filo,)


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, sys.modules[__name__])
