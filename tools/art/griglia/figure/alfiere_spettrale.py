"""L'alfiere spettrale delle Marche (nemico_base, aspetto alfiere_spettrale), a griglia: anima trasparente in
armatura leggera azzurro-grigia, testa scoperta da morto con le orbite che brillano d'azzurro, capelli lunghi
bianchi mossi; porta lo stendardo strappato dell'esercito caduto (asta lunga, drappo blu con la spada bianca) che
sventola sempre, e lo usa per una spazzata larga da destra a sinistra. Pose sue (_mosse.py)."""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=11.5, busto=12.5, spalle=6.4, fianchi=2.8, braccio=5.6, avambraccio=5.2, coscia=5.6, stinco=5.6, piede=2.2, collo=0.8)
R = {"pelle": Rampa("blue_d", "blue", "cyan"), "armatura": Rampa("navy", "slate", "grey_l"),
     "veste": Rampa("navy", "blue_d", "blue"), "asta": Rampa("brown_dd", "brown_d", "brown"),
     "drappo": Rampa("navy", "blue_d", "blue"), "bianco": Rampa("grey", "grey_l", "white"),
     "ferro": Rampa("slate", "grey", "grey_l"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("blue_d", "blue", "cyan"),
     "luce": Rampa("blue", "cyan", "white")}
M = {"W": colore("white"), "w": colore("grey_l"), "S": colore("blue"), "s": colore("cyan"), "K": colore("navy"), "E": colore("cyan")}
TESTA = {
    "down": ["...WWWWWWWW...", "..WwWWWWWWwW..", ".WWWWWWWWWWWW.", ".WWSSSSSSSSWW.", ".WSKKSSSSKKSW.", ".WSKESSSSEKSW.", "WWSSSSssSSSSWW", "WW.SSKKKKSS.WW", "W...SSSSSS...W", "W....ssss....W"],
    "up": ["...WWWWWWWW...", "..WwWWWWWWwW..", ".WWWWWWWWWWWW.", ".WWWWWWWWWWWW.", ".WWWWWWWWWWWW.", "WWWWWWWWWWWWWW", "WWWWWWWWWWWWWW", "W.WWWWWWWWWW.W", "W..WWWWWWWW..W"],
    "left": ["....WWWWWW....", "...WWWWWWWWW..", "..SSWWWWWWWWW.", "..SKSWWWWWWWW.", "..KESSWWWWWWW.", ".SSSSSSWWWWWW.", "..SKKSSWWWWW..", "...SSSSWWWW...", "....ssWWWW....", "......WWW....."],
}
S = dict(P.S, falde=6.0, sciarpa=False, fiale=False, busto="armatura", braccio="armatura", avambraccio="veste", gamba="veste", piede="armatura", camicia="veste", larghezza=(5.0, 6.2),
         arma=dict(presa=11.0, manico=6.0, guardia=0, lama=30.0, spessa=(0.7, 0.7), punta=2.0, rampa="asta", elsa="asta", metallo="ferro"))


def _stendardo(tela, v, g, posa):
    """Il drappo blu strappato con la spada bianca, legato in cima all'asta: sventola (`onda`, un giro ogni 1) dalla
    parte opposta a dove va (`drappo`, un verso nello spazio del modello)."""
    d = g["arma_d"]
    cima = g["arma_pomo"] + d * 29.0
    w = np.array(posa.get("drappo") or (0.72, -0.6, -0.12), float)
    w /= np.linalg.norm(w)
    fase = (posa.get("onda") or 0) * 2 * np.pi

    def f():
        pezzi = []
        for k in range(11):
            onda = np.sin(fase - k * 0.85) * (0.2 + k * 0.17)
            a = cima + w * (0.6 + k * 1.35) + np.array([0, 0, onda])
            b = a - d * (12.0 - (3.0 if k in (7, 10) else 0))        # il fondo e' a brandelli
            su = np.cos(fase - k * 0.85)
            segmento(tela, v.xy(a), v.xy(b), 1.1, 1.1, None, "drappo", tappi=False,
                     colore_fisso=R["drappo"].toni[2 if su > 0.1 else 1 if su > -0.9 else 0])
            if 3 <= k <= 7:
                pezzi.append((k, a))
        for k, a in pezzi:                                       # la spada bianca, sopra le pieghe: lama in giu' ed elsa
            su, giu = (2.0, 10.0) if k == 5 else (4.0, 4.8) if k in (4, 6) else (4.2, 4.4)
            segmento(tela, v.xy(a - d * su), v.xy(a - d * giu), 0.75, 0.75, None, "drappo_s", separa=False,
                     colore_fisso=R["bianco"].toni[2])
    # verso destra il drappo sta dalla parte di chi guarda: passa dietro la testa, se no copre la faccia
    return (v.prof(cima + w * 5) - (0.2 if v.dir != "right" or d[2] < 0.7 else 14.0), 2.4, f)


EXTRA = (_stendardo,)

ANIM = _mosse.ALFIERE


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
