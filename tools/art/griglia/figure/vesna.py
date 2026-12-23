"""Vesna, la guaritrice (aspetto `guaritrice` della categoria personaggio), a griglia, con tutte le 16 mosse.

Donna dei margini, diffidente: fazzoletto verde salvia sulla testa, trecce rosso rame che pendono ai lati, occhi
verdi, lentiggini; veste lunga verde muschio col grembiule color crema, sandali, la borsa delle erbe; il bastone di
legno nodoso, che usa per camminare e per picchiare a due mani, tenendolo a meta'.
"""
import sys

import numpy as np

from . import personaggio as P
from ._mosse import di_enel, passi, sassi, serie, unisci
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True
ASPETTO = "guaritrice"
CORPO = Umano(anca=10.0, busto=11.8, spalle=5.8, fianchi=3.0, braccio=5.0, avambraccio=4.6,
              coscia=5.0, stinco=5.0, piede=2.1, collo=0.6)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "veste": Rampa("teal_d", "green_d", "green_m"),
     "grembiule": Rampa("tan", "cream", "white"), "sandali": Rampa("brown_dd", "brown_d", "brown"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "legno": Rampa("brown_dd", "brown_d", "brown"),
     "foglia": Rampa("green_d", "green_m", "green"), "borsa": Rampa("brown_d", "brown", "tan"),
     "luce": Rampa("green_d", "green", "white"), "sangue": Rampa("red_d", "red_d", "red")}
M = {"V": colore("green_m"), "v": colore("green"), "R": colore("rust"), "S": colore("skin_l"), "d": colore("skin_m"),
     "K": colore("ink"), "w": colore("white"), "G": colore("green_d"), "m": colore("red_d"), "f": colore("orange_d")}
TESTA = {
    "down": ["...VVVVVVVV...", "..VvVVVVVVvV..", ".VVRRRRRRRRVV.", ".VRSSSSSSSSRV.", ".RSKKSSSSKKSR.",
             ".RSwGSSSSGwSR.", ".RSfSSddSSfSR.", ".RRSSSSSSSSRR.", "RR.SSSmmSSS.RR", "R...dSSSSd...R",
             "R....dddd....R"],
    "up": ["...VVVVVVVV...", "..VvVVVVVVvV..", ".VVVVVVVVVVVV.", ".VRRRRRRRRRRV.", ".RRRRRRRRRRRR.",
           ".RRRRRRRRRRRR.", ".RRRRRRRRRRRR.", "..RRRRRRRRRR..", "..RR.dddd.RR..", "..R........R..",
           "..R........R.."],
    "left": ["....VVVVVV....", "...VvVVVVVVV..", "..RRRRVVVVVVV.", "..RSSRRRRRVVV.", "..SKKSSRRRRRV.",
             "..SwGSSSRRRRR.", ".SSfSSSdRRRR..", "..SSSSSSdRRR..", "..SmmSSSSdRR..", "...dSSSSd.R...",
             "....dddd..R..."],
}
DOLORE = {
    "down": TESTA["down"][:4] + [".RSKSSSSSSKSR.", ".RSKKSSSSKKSR."] + TESTA["down"][6:8] + ["RR.SSmKKmSS.RR"]
    + TESTA["down"][9:],
    "left": TESTA["left"][:4] + ["..SKSSSRRRRRV.", "..SKKSSSRRRRR."] + TESTA["left"][6:8] + ["..KmKSSSSdRR.."]
    + TESTA["left"][9:],
}
S = dict(P.S, falde=9.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="pelle",
         gamba="veste", piede="sandali", camicia="grembiule", larghezza=(5.6, 5.6),
         arma=dict(manico=3.0, guardia=0, lama=20.0, spessa=(1.1, 1.0), punta=1.2, rampa="legno", elsa="legno",
                   metallo="foglia"))


def _borsa(tela, v, g, posa):
    """La borsa delle erbe al fianco destro, con due foglie che spuntano."""
    c = g["bacino"] + g["destra"] * 3.6 + g["su"] * 0.5 + np.cross(g["su"], g["destra"]) * 0.8

    def f():
        x, y = v.xy(c)
        segmento(tela, (x, y), (x, y + 1.5), 2.0, 2.4, R["borsa"], "borsa")
        segmento(tela, (x - 0.5, y - 2), (x - 1.5, y - 4.5), 0.8, 0.5, R["foglia"], "borsa", uniti=("borsa",))
        segmento(tela, (x + 0.8, y - 2), (x + 1.8, y - 4), 0.8, 0.5, R["foglia"], "borsa", uniti=("borsa",))
    return (v.prof(c) + 0.3, 1.6, f)


def _sassi(tela, v, g, posa):
    return sassi(tela, v, g, posa, dove=(1.0, 24.0), s=0.8)


EXTRA = (_borsa, _sassi)
ANIM = di_enel(P.ANIM)

# da ferma: aggrappata al bastone con tutte e due le mani, si guarda intorno di sottecchi
_POSA = dict(piega=6, gamba_l=(4, 5, 8), gamba_r=(-4, 5, 8), braccio_r=(44, 8, 58), arma=(87, 0), presa=13.0, due_mani=True, presa_sx=-3.6)
_PRONTA = dict(piega=10, gamba_l=(20, 7, 28), gamba_r=(-14, 8, 16), due_mani=True, presa=8.0, presa_sx=7.0, braccio_r=(44, 24, 54),
               arma=(34, -34))
ANIM.update({
    "idle": serie(_POSA, [
        dict(), dict(respiro=0.6), dict(respiro=0.8, testa_off=(-1.3, 0, 0), gira=-10), dict(respiro=0.4, testa_off=(-1.3, 0, 0), gira=-10),
        dict(testa_off=(1.3, 0, 0), gira=10), dict(respiro=0.4, testa_off=(1.3, 0, 0), gira=10)], True),
    # cammina col bastone dritto, piantato a ogni passo
    "walk": serie(dict(piega=8, braccio_l=(4, 10, 14)), unisci(passi(0.85, 2, 0.8, 2), [
        dict(arma=(e, d), presa=p, braccio_r=(r, 12, 58), braccio_l=(l, 12, 16)) for e, d, p, r, l in (
            (78, 180, 13, 50, -22), (84, 180, 13, 46, -12), (88, 0, 13, 42, 2), (80, 0, 13, 36, 14), (72, 0, 12, 32, 24),
            (76, 0, 10, 38, 12), (84, 0, 9.5, 46, 0), (84, 180, 11, 52, -14))]), True),
    # leggero: il capo del bastone da destra a sinistra, a due mani
    "attack_light": serie(_PRONTA, [
        dict(), dict(gira=18, arma=(24, 60), braccio_r=(54, 44, 40)), dict(gira=32, piega=12, arma=(16, 104), braccio_r=(60, 60, 30)),
        dict(gira=-10, piega=16, avanti=0.5, arma=(2, 0), braccio_r=(84, 18, 14), gamba_l=(30, 6, 34), gamba_r=(-24, 8, 12)),
        dict(gira=-34, piega=17, avanti=0.5, arma=(-4, -58), braccio_r=(80, -12, 24), gamba_l=(30, 6, 34), gamba_r=(-24, 8, 12)),
        dict(gira=-24, piega=14, arma=(10, -60), braccio_r=(66, 0, 40)), dict(gira=-8, arma=(24, -44)), dict()], False),
    # pesante: lo fa girare sopra la testa, lo tiene alto (fotogramma 5) e lo cala a terra col peso di tutto il corpo
    "attack_heavy": serie(_PRONTA, [
        dict(), dict(piega=8, braccio_r=(110, 20, 50), arma=(20, -80)), dict(piega=8, braccio_r=(146, 12, 24), arma=(8, 180), presa_sx=4.0),
        dict(piega=9, braccio_r=(152, 10, 20), arma=(8, 80), presa_sx=4.0),
        dict(piega=12, braccio_r=(148, 8, 34), arma=(30, 176), presa=6.0, presa_sx=-3.0, gamba_l=(28, 7, 36)),
        dict(piega=14, braccio_r=(150, 6, 36), arma=(38, 178), presa=5.0, presa_sx=-3.0, gamba_l=(32, 8, 44), gamba_r=(-16, 9, 18)),
        dict(piega=24, braccio_r=(124, 0, 8), arma=(24, 0), presa=5.0, presa_sx=-3.0, avanti=-1.5, gamba_l=(38, 7, 46), gamba_r=(-24, 8, 12)),
        dict(piega=38, braccio_r=(84, -10, 4), arma=(-34, 0), presa=5.0, presa_sx=-3.0, avanti=-2.5, gamba_l=(46, 7, 66),
             gamba_r=(-26, 8, 18), sassi=0.35, per_vista={"down": {"avanti": -9}}),
        dict(piega=39, braccio_r=(82, -10, 4), arma=(-38, 0), presa=5.0, presa_sx=-3.0, avanti=-2.5, gamba_l=(48, 7, 70),
             gamba_r=(-26, 8, 18), sassi=0.75, per_vista={"down": {"avanti": -9}}),
        dict(piega=30, braccio_r=(72, -4, 14), arma=(-26, 0), presa=6.0, presa_sx=-3.0, avanti=-1.5, gamba_l=(38, 7, 52),
             gamba_r=(-20, 8, 16), per_vista={"down": {"avanti": -4}}),
        dict(piega=18, braccio_r=(54, 14, 40), arma=(6, -20), presa_sx=2.0), dict()], False),
    # parata: il bastone alto di traverso, stretto ai due capi
    "parry": serie(dict(_PRONTA, presa=6.5, presa_sx=9.0), [
        dict(braccio_r=(92, 26, 40), arma=(6, -90), piega=10), dict(braccio_r=(98, 26, 30), arma=(4, -90), piega=12, scintilla=True),
        dict(braccio_r=(84, 24, 46), arma=(12, -80), piega=10), dict(presa=8.0, presa_sx=7.0)], False),
})


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
