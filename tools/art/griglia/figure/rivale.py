"""Aldo, il rivale (aspetto `rivale` della categoria personaggio), a griglia, con tutte le 16 mosse.

Spadaccino elegante e sicuro di se': capelli biondi pettinati all'indietro, occhi verdi, sorriso storto; camicia
bianca con le maniche larghe, farsetto di cuoio stretto, guanti, calzoni grigi, stivali neri alti, una mantellina
color vino sulla spalla sinistra, lo stocco (lama sottile, guardia a coppa d'argento) al fianco. Piu' alto e sottile
di Enel. Da fermo, in cammino e quando combatte ha pose sue (stocco: solo colpi di punta, in affondo); le altre sono quelle di
Enel (griglia/figure/personaggio.py). I pezzi e i colori sono suoi.
"""
import sys

import numpy as np

from . import personaggio as P
from ._mosse import di_enel, passi, serie, unisci
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True             # i fogli vanno anche in assets/placeholder (l'NPC Aldo usa idle e walk)
CORPO = Umano(anca=11.5, busto=12.0, spalle=6.2, fianchi=2.6, braccio=5.6, avambraccio=5.0,
              coscia=5.8, stinco=5.8, piede=2.3, collo=0.8)

R = {
    "pelle": Rampa("skin_m", "skin_l", "cream"),
    "camicia": Rampa("grey", "grey_l", "white"),
    "farsetto": Rampa("brown_dd", "brown_d", "brown"),
    "guanti": Rampa("brown_dd", "brown_d", "tan"),
    "calzoni": Rampa("slate_d", "slate", "grey"),
    "stivali": Rampa("ink", "navy", "slate_d"),
    "mantella": Rampa("brown_dd", "red_d", "red"),
    "cuoio": Rampa("brown_dd", "brown_d", "brown"),
    "argento": Rampa("grey", "grey_l", "white"),
    "lama": Rampa("slate", "grey", "grey_l", riflesso="white"),
    "luce": Rampa("green_d", "green", "white"),
    "sangue": Rampa("red_d", "red_d", "red"),
}
M = {"A": colore("amber"), "Y": colore("yellow"), "O": colore("orange_d"), "S": colore("skin_l"),
     "s": colore("cream"), "d": colore("skin_m"), "K": colore("ink"), "w": colore("white"), "G": colore("green"),
     "m": colore("red_d")}

# teste 14 x 12: capelli biondi pettinati all'indietro con un ciuffo, occhi verdi, sorriso storto
TESTA = {
    "down": [
        "....AAYYAA....",
        "..AAYYYYYYAA..",
        ".AYYYYYYYYYYA.",
        ".AYAYYYAYYYAYO",
        "OAAsAAAsAAAsAO",
        "ASsKKssssKKsdO",
        "ASswGssssGwddO",
        "ASSSSSSSSSSddO",
        ".ASSSSSSSSSdO.",
        "..dSSKmmmSdd..",
        "...dSSSSSdd...",
        "....ddddd.....",
    ],
    "up": [
        "....AAYYAA....",
        "..AAYYYYYYAA..",
        ".AYYYYYYYYYYA.",
        ".AYAYYYAYYYAYO",
        "AYYAYYYAYYYAYO",
        "AYAYYAYYAYYAAO",
        "AAYYAYYYAYYAAO",
        ".AAYYAYYAYAAO.",
        "..OAAAAAAAAO..",
        "...dSSSSSdd...",
        "....ddddd.....",
    ],
    "left": [
        "....AAYYYA....",
        "...AYYYYYYAA..",
        "..AYYYAYYYYYAO",
        "..sAAYYAYAYYAO",
        "..sKKsAAYAYYAO",
        "..swGsSSAYYAAO",
        ".sSSSSSdAYYAO.",
        "..SSSSSdAAAO..",
        "..SKmmSSdAO...",
        "...dSSSSdd....",
        "....dddd......",
    ],
}
DOLORE = {
    "down": TESTA["down"][:5] + ["ASKKssssssKKdO", "ASssKssssKsddO"] + TESTA["down"][7:9] + ["..dSKmKKmSdd.."]
    + TESTA["down"][10:],
    "left": TESTA["left"][:4] + ["..sKKsAAYAYYAO", "..sKKsSSAYYAAO"] + TESTA["left"][6:8] + ["..KmKSSSdAO..."]
    + TESTA["left"][9:],
}

S = dict(P.S, falde=0, sciarpa=False, fiale=False, busto="farsetto", braccio="camicia", avambraccio="guanti",
         gamba="calzoni", piede="stivali", camicia="camicia", larghezza=(4.8, 6.0), fodero="fianco", fodero_giu=0.5,
         arma=dict(manico=3.4, guardia=2.0, lama=21.0, spessa=(0.75, 0.55), punta=1.6, rampa="lama", elsa="cuoio",
                   metallo="argento"))


def _mantella(tela, v, g, posa):
    """La mantellina color vino dalla spalla sinistra, dietro la schiena; il vento la apre."""
    avanti = np.cross(g["su"], g["destra"])
    a = g["spalle_c"] - avanti * 1.6 - g["destra"] * 2.0
    z = a - g["su"] * 9.0 - avanti * (1.2 + posa.get("vento", 0.0) * 0.9)

    def f():
        segmento(tela, v.xy(a), v.xy(z), 4.2, 5.4, R["mantella"], "mantella", tappi=False, piatto=0.5)
        b = v.xy(a + g["destra"] * 1.0 + g["su"] * 0.5)      # il fermaglio d'argento sulla spalla
        segmento(tela, b, b, 1.0, 1.0, R["argento"], "fermaglio", separa=False)
    return (v.prof(a - avanti * 0.4) - 0.1, 0.8, f)


EXTRA = (_mantella,)


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])


ANIM = di_enel(P.ANIM)

# da fermo: il peso su una gamba, la sinistra sull'elsa dello stocco; ogni tanto si passa la mano nei capelli
_POSA = dict(P.SCH, gamba_l=(2, 9, 2), gamba_r=(12, 5, 18), inclina=-3, braccio_l=(16, 16, 30), braccio_r=(-18, 40, 78))
# guardia: di taglio, il braccio dell'arma avanti, l'altro alzato dietro, il piede destro davanti
_GUARDIA = dict(gira=-44, piega=5, avanti=-5, gamba_r=(32, 5, 42), gamba_l=(-20, 10, 18), braccio_r=(16, 6, 66),
                braccio_l=(-74, 18, -76), arma=(26, 0))
_RACCOLTO = dict(_GUARDIA, piega=12, avanti=-8, gamba_r=(48, 5, 70), gamba_l=(-18, 11, 32), braccio_r=(-46, 14, 92), arma=(5, 0))
_AFFONDO = dict(_GUARDIA, gira=-56, piega=17, avanti=-6, gamba_r=(66, 4, 56), gamba_l=(-52, 9, 4), braccio_r=(100, 0, 0),
                braccio_l=(-60, 22, 0), arma=(0, 0), vento=2.0)
ANIM.update({
    "idle": serie(_POSA, [
        dict(), dict(respiro=0.6), dict(braccio_r=(96, 26, 96), respiro=0.8, testa_off=(0.4, 0, 0)),
        dict(braccio_r=(132, 22, 92), respiro=0.6, testa_off=(0.6, -0.3, 0.3)), dict(braccio_r=(120, 30, 70), respiro=0.4),
        dict(inclina=-1)], True),
    "walk": serie(dict(P.SCH, piega=2, braccio_l=(16, 16, 30)), unisci(passi(1.0, 0, 0.9, 2), [
        dict(braccio_r=(a, 16, 16), inclina=i, vento=1.0) for a, i in ((26, 0), (16, 2), (0, 3), (-18, 2), (-28, 0), (-16, -2),
                                                                      (2, -3), (18, -2))]), True),
    # leggero: raccoglie il braccio e si allunga in un affondo; il colpo e' la punta
    "attack_light": serie(_GUARDIA, [
        dict(), dict(piega=9, avanti=-6.5, braccio_r=(-14, 8, 80), arma=(14, 0)), dict(_RACCOLTO), dict(_AFFONDO), dict(_AFFONDO, piega=19),
        dict(gira=-50, piega=11, avanti=-5.5, gamba_r=(50, 5, 60), gamba_l=(-36, 10, 12), braccio_r=(50, 2, 40), arma=(12, 0)),
        dict(piega=7, avanti=-5.5, braccio_r=(24, 4, 62), arma=(20, 0)), dict()], False),
    # pesante: il saluto (la lama davanti al viso), poi si carica basso con la punta gia' in linea (fotogramma 5, tenuto) e
    # parte in un affondo lunghissimo
    "attack_heavy": serie(_GUARDIA, [
        dict(), dict(piega=3, braccio_r=(64, -6, 84), arma=(84, 0), gamba_r=(16, 5, 22), gamba_l=(-10, 7, 10)),
        dict(piega=3, braccio_r=(68, -8, 86), arma=(87, 0), gamba_r=(12, 5, 16), gamba_l=(-8, 7, 8)),
        dict(_RACCOLTO, piega=9, avanti=-6.5, braccio_r=(-16, 12, 90), arma=(24, 0), gamba_r=(40, 5, 56)),
        dict(_RACCOLTO, piega=16, avanti=-8.5, braccio_r=(-52, 16, 94), arma=(4, 0), gamba_r=(58, 6, 88), gamba_l=(-20, 12, 42)),
        dict(_RACCOLTO, piega=20, avanti=-9.5, braccio_r=(-58, 18, 94), arma=(2, 0), gamba_r=(68, 6, 106), gamba_l=(-24, 12, 52),
             per_vista={"up": {"avanti": -6}}),
        dict(_AFFONDO, piega=22, avanti=-7, vento=4.0), dict(_AFFONDO, piega=26, avanti=-7.5, braccio_r=(105, 0, 0), vento=4.0,
                                                         gamba_r=(74, 4, 66), gamba_l=(-60, 9, 2)),
        dict(_AFFONDO, piega=25, avanti=-7.5, braccio_r=(104, 0, 0), vento=2.0, gamba_r=(72, 4, 64), gamba_l=(-58, 9, 2)),
        dict(gira=-50, piega=15, avanti=-6, gamba_r=(54, 5, 62), gamba_l=(-38, 10, 12), braccio_r=(50, 2, 40), arma=(10, 0)),
        dict(piega=8, avanti=-5.5, braccio_r=(24, 4, 62), arma=(18, 0)), dict()], False),
    # parata: un colpo secco del forte della lama verso la sua sinistra
    "parry": serie(_GUARDIA, [
        dict(piega=9, braccio_r=(70, 6, 42), arma=(48, -58)), dict(piega=11, braccio_r=(78, 2, 34), arma=(42, -66), scintilla=True),
        dict(piega=8, braccio_r=(64, 4, 46), arma=(34, -36)), dict()], False),
})
