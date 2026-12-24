"""Doran, l'investigatore (aspetto `investigatore` della categoria personaggio), a griglia, con tutte le 16 mosse.

Uomo maturo e asciutto che segue le tue tracce: cappello a tesa grigio con la fascia nera, capelli castani, barba
grigia corta e baffi, occhi azzurri stretti; impermeabile lungo color sabbia con la cintura, gilet scuro, pantaloni
grigi, scarpe nere; il bastone animato di legno col pomolo d'argento, con una lama sottile nascosta che scatta fuori solo nel
colpo pesante. Lo usa per camminare e per dare colpi corti.
"""
import sys

from . import personaggio as P
from ._mosse import di_enel, passi, serie, unisci
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True
ASPETTO = "investigatore"
CORPO = Umano(anca=11.0, busto=12.6, spalle=6.6, fianchi=2.8, braccio=5.6, avambraccio=5.0,
              coscia=5.4, stinco=5.6, piede=2.4, collo=0.6)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "trench": Rampa("brown", "tan", "cream"),
     "gilet": Rampa("ink", "navy", "slate_d"), "pantaloni": Rampa("slate_d", "slate", "grey"),
     "scarpe": Rampa("ink", "ink", "navy"), "cuoio": Rampa("brown_dd", "brown_d", "brown"),
     "bastone": Rampa("brown_dd", "brown_d", "brown"), "argento": Rampa("grey", "grey_l", "white"),
     "lama": Rampa("slate", "grey", "grey_l", riflesso="white"), "luce": Rampa("blue", "cyan", "white"),
     "sangue": Rampa("red_d", "red_d", "red")}
M = {"G": colore("slate"), "g": colore("ink"), "K": colore("ink"), "H": colore("brown_d"), "S": colore("skin_l"),
     "d": colore("skin_m"), "w": colore("white"), "E": colore("blue"), "s": colore("grey"), "m": colore("red_d")}
TESTA = {
    "down": ["..GGGGGGGGGG..", ".GGGGGGGGGGGG.", ".gggggggggggg.", "GGGGGGGGGGGGGG", "..HSSSSSSSSH..",
             "..SKKSSSSKKS..", "..SwESSSSEwS..", "..SSSSddSSSS..", "..SsssSSsssS..", "...SsKKKKsS...",
             "....ssssss...."],
    "up": ["..GGGGGGGGGG..", ".GGGGGGGGGGGG.", ".gggggggggggg.", "GGGGGGGGGGGGGG", "..HHHHHHHHHH..",
           "..HHHHHHHHHH..", "..HHHHHHHHHH..", "...HHHHHHHH...", "....SSSSSS....", "....dddddd...."],
    "left": ["...GGGGGGGG...", "..GGGGGGGGGG..", "..gggggggggg..", "GGGGGGGGGGGGG.", "..SSSSSHHHHH..",
             "..KKSSSSHHHH..", "..wESSSSHHHH..", ".SSSSSSdHHH...", "..ssSSSSdH....", "..KsssssS.....",
             "...ssssss....."],
}
DOLORE = {
    "down": TESTA["down"][:5] + ["..SKSSSSSSKS..", "..SKKSSSSKKS.."] + TESTA["down"][7:9] + ["...SsKmmKsS..."]
    + TESTA["down"][10:],
    "left": TESTA["left"][:5] + ["..KSSSSSHHHH..", "..KKSSSSHHHH.."] + TESTA["left"][7:9] + ["..KmmsssS....."]
    + TESTA["left"][10:],
}
S = dict(P.S, falde=8.0, sciarpa=False, fiale=False, busto="trench", braccio="trench", avambraccio="trench",
         gamba="pantaloni", piede="scarpe", camicia="gilet", larghezza=(5.4, 6.4), fodero="fianco",
         arma=dict(manico=4.0, guardia=0, lama=18.0, spessa=(0.95, 0.85), punta=1.0, rampa="bastone", elsa="bastone",
                   metallo="argento"))


def _lama_nascosta(tela, v, g, posa):
    """La lama d'acciaio che scatta fuori dalla punta del bastone (`lama_fuori` 0..1)."""
    k = posa.get("lama_fuori") or 0
    d = g["arma_d"]
    a = g["arma_pomo"] + d * 18.5

    def f():
        if k:
            segmento(tela, v.xy(a), v.xy(a + d * 6.5 * k), 0.9, 0.35, R["lama"], "lama_n", uniti=("arma",))
    return (v.prof(a) + 0.2, 2.6, f)


EXTRA = (_lama_nascosta,)
ANIM = di_enel(P.ANIM)

# da fermo: appoggiato al bastone, la sinistra in tasca; ti guarda, si tocca la tesa del cappello
_POSA = dict(piega=3, gamba_l=(3, 7, 4), gamba_r=(-3, 7, 4), braccio_r=(38, 14, 50), braccio_l=(8, 12, 26), arma=(-86, 0))
_PRONTO = dict(piega=9, gamba_l=(20, 5, 24), gamba_r=(-12, 6, 12), braccio_r=(44, 16, 74), braccio_l=(52, -4, 54), arma=(52, 14),
               presa=5.0)
_CARICO = dict(_PRONTO, due_mani=True, presa=6.5, presa_sx=-3.0)
ANIM.update({
    "idle": serie(_POSA, [
        dict(), dict(respiro=0.6), dict(braccio_l=(96, 4, 100), respiro=0.8, testa_off=(0, 0.3, -0.3)),
        dict(braccio_l=(112, 2, 112), respiro=0.8, testa_off=(0, 0.6, -0.8)), dict(braccio_l=(70, 8, 80), respiro=0.4),
        dict(braccio_r=(42, 14, 54), presa=4.2)], True),
    # cammina col bastone: la punta tocca terra un passo si' e uno no
    "walk": serie(dict(P.FERMO, arma_su="mano", piega=5), unisci(passi(0.95, 0, 0.85, 2), [
        dict(arma=(e, d), presa=p, braccio_r=(r, 12, 40), braccio_l=(l, 12, 18)) for e, d, p, r, l in (
            (-66, 0, 2.6, 44, -24), (-76, 0, 2.6, 36, -14), (-88, 0, 2.6, 28, 2), (-76, 180, 2.8, 20, 16), (-66, 180, 4.0, 18, 26),
            (-74, 180, 5.5, 26, 14), (-82, 0, 6.0, 36, -2), (-68, 0, 4.5, 44, -16))]), True),
    # leggero: una bastonata corta e secca, di polso
    "attack_light": serie(_PRONTO, [
        dict(), dict(gira=12, braccio_r=(62, 24, 100), arma=(70, 100)), dict(gira=18, piega=11, braccio_r=(76, 28, 108), arma=(58, 150)),
        dict(gira=-14, piega=16, avanti=0, braccio_r=(82, 6, 26), arma=(6, -4), braccio_l=(30, 14, 50), gamba_l=(32, 5, 32),
             gamba_r=(-24, 6, 10)),
        dict(gira=-20, piega=17, avanti=0, braccio_r=(72, 2, 24), arma=(-16, -16), braccio_l=(26, 16, 50), gamba_l=(32, 5, 34),
             gamba_r=(-24, 6, 10)),
        dict(gira=-8, piega=12, braccio_r=(56, 10, 50), arma=(20, 0)), dict(arma=(44, 10)), dict()], False),
    # pesante: raccoglie il bastone a due mani sopra la spalla, la lama nascosta scatta (fotogramma 5, tenuto) e cala corto
    "attack_heavy": serie(_PRONTO, [
        dict(), dict(_CARICO, piega=11, braccio_r=(74, 24, 84), arma=(66, 90)),
        dict(_CARICO, piega=14, gira=12, braccio_r=(98, 26, 92), arma=(60, 150), gamba_l=(26, 6, 32)),
        dict(_CARICO, piega=17, gira=14, braccio_r=(108, 24, 94), arma=(50, 166), gamba_l=(32, 7, 44)),
        dict(_CARICO, piega=19, gira=16, braccio_r=(114, 24, 94), arma=(46, 170), gamba_l=(36, 7, 52), lama_fuori=0.5),
        dict(_CARICO, piega=21, gira=16, braccio_r=(116, 24, 94), arma=(44, 172), gamba_l=(38, 7, 56), lama_fuori=1.0),
        dict(_CARICO, piega=22, gira=-2, braccio_r=(116, 8, 24), arma=(34, 4), avanti=-1, gamba_l=(38, 6, 42), gamba_r=(-26, 7, 10),
             lama_fuori=1.0),
        dict(_CARICO, piega=30, gira=-6, braccio_r=(80, 0, 14), arma=(-32, 0), avanti=-2.5, gamba_l=(44, 6, 54), gamba_r=(-30, 7, 10),
             lama_fuori=1.0, per_vista={"down": {"avanti": -4}}),
        dict(_CARICO, piega=30, gira=-6, braccio_r=(78, 0, 14), arma=(-35, 0), avanti=-2.5, gamba_l=(44, 6, 56), gamba_r=(-30, 7, 10),
             lama_fuori=1.0, per_vista={"down": {"avanti": -4}}),
        dict(_CARICO, piega=22, braccio_r=(66, 6, 34), arma=(-10, 4), gamba_l=(32, 6, 38), gamba_r=(-20, 6, 10), lama_fuori=0.5),
        dict(piega=13, arma=(30, 10)), dict()], False),
    # parata: il bastone di traverso, una mano al pomolo e l'altra quasi in punta
    "parry": serie(dict(_PRONTO, due_mani=True, presa=5.0, presa_sx=8.5), [
        dict(braccio_r=(74, 20, 40), arma=(22, -72), piega=10), dict(braccio_r=(82, 18, 30), arma=(18, -76), piega=12, scintilla=True),
        dict(braccio_r=(70, 18, 44), arma=(26, -62), piega=9), dict(due_mani=False)], False),
})


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
