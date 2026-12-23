"""Il lettore proibito dell'Archivio (nemico_base, aspetto lettore_proibito), a griglia: studioso curvo con la
veste viola lunga e il cappuccio abbassato, capelli grigi radi, occhiali tondi che brillano di viola, barba bianca a
punta; nella sinistra un libro aperto che brilla (le pagine si sfogliano da sole), nella destra un pugnale da carte.
Legge e volta le pagine; per attaccare il libro si alza da solo, brilla e ne parte un glifo. Pose sue (_mosse.py)."""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=10.5, busto=11.5, spalle=5.8, fianchi=2.8, braccio=5.2, avambraccio=4.8, coscia=5.2, stinco=5.2, piede=2.2, collo=0.4)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "veste": Rampa("purple_d", "purple", "pink"),
     "fodera": Rampa("ink", "purple_d", "purple"), "libro": Rampa("brown_dd", "red_d", "red"),
     "pagine": Rampa("tan", "cream", "white"), "luce_v": Rampa("purple", "pink", "white"),
     "lama": Rampa("slate", "grey", "grey_l", riflesso="white"),
     "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("red_d", "red_d", "red"),
     "luce": Rampa("blue", "cyan", "white")}
M = {"G": colore("grey"), "g": colore("grey_l"), "S": colore("skin_l"), "d": colore("skin_m"), "K": colore("ink"), "E": colore("pink"), "W": colore("white"), "w": colore("grey_l")}
TESTA = {
    "down": ["....gGGGGg....", "...gGSSSSGg...", "..gSSSSSSSSg..", "..SSSSSSSSSS..", "..SKKKSSKKKS..", "..SKEKSSKEKS..", "..SKKKddKKKd..", "..SSSWWWWSSd..", "...dWWwwWWd...", "....WWWWWW....", ".....WWWW.....", "......WW......"],
    "up": ["....gGGGGg....", "...gGGGGGGg...", "..gGGGGGGGGg..", "..GGGGGGGGGG..", "..GGGGGGGGGG..", "..dGGGGGGGGd..", "...dSSSSSSd...", "....dddddd...."],
    "left": ["....gGGGGg....", "...gSSSGGGg...", "..SSSSSSGGGG..", "..KKKSSSGGGG..", "..KEKSSSGGGG..", ".SKKKSSdGGG...", "..SSSSSdGG....", "..WWWWSd......", "..WWwWd.......", "..WWWW........", "...WW........."],
}
S = dict(P.S, falde=9.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="veste", gamba="veste", piede="fodera", camicia="fodera", larghezza=(5.0, 5.6),
         arma=dict(manico=2.0, guardia=1.2, lama=6.0, spessa=(0.9, 0.6), punta=1.0, rampa="lama", elsa="libro", metallo="lama"))


def _libro(tela, v, g, posa):
    """Il libro aperto: nella sinistra mentre legge, sospeso davanti al petto quando lo evoca (`libro`: destra, avanti,
    su dalle spalle; "terra": caduto). `pagina`: la pagina che si volta; `brilla`: la luce viola che ne esce."""
    dove = posa.get("libro")
    avanti = np.cross(g["su"], g["destra"])
    if isinstance(dove, tuple):
        c = g["spalle_c"] + np.array(dove, float)
    elif dove == "terra":
        c = np.array([-10.0, 3.0, 1.6])
    else:
        c = g["mano_l"] + avanti * 1.2 + g["su"] * 1.0
    brilla, pagina = posa.get("brilla") or 0, int(posa.get("pagina") or 0)

    def f():
        x, y = v.xy(c)
        if brilla >= 1:                              # l'alone dietro il libro sospeso
            segmento(tela, (x, y - 1), (x, y - 1), 2.6 + brilla * 1.6, 2.6 + brilla * 1.6, None, "alone", separa=False,
                     colore_fisso=R["luce_v"].toni[0])
        segmento(tela, (x - 3.8, y), (x + 3.8, y), 2.1, 2.1, R["libro"], "libro", tappi=False)
        segmento(tela, (x - 3.4, y - 0.8), (x - 0.5, y - 0.8), 1.3, 1.3, R["pagine"], "libro_p", separa=False)
        segmento(tela, (x + 0.5, y - 0.8), (x + 3.4, y - 0.8), 1.3, 1.3, R["pagine"], "libro_p", separa=False)
        if pagina:                                   # la pagina che si volta: da destra, dritta, a sinistra
            px, py = {1: (2.4, -3.0), 2: (0.0, -4.4), 3: (-2.4, -3.0)}[pagina]
            segmento(tela, (x, y - 0.8), (x + px, y + py), 0.8, 0.8, None, "libro_v", separa=False, colore_fisso=colore("white"))
        for k in range(int(round(brilla * 2))):      # scintille che salgono dalle pagine
            q = (x + (-2.4, 2.2, 0.0, 3.6)[k % 4], y - 4.2 - k * 1.7 - (pagina % 2))
            segmento(tela, q, q, 0.8, 0.8, R["luce_v"], "libro_luce", separa=False)
    return (v.prof(c) + 0.6, 4.0, f)


def _glifo(tela, v, g, posa):
    """Il glifo viola che si forma davanti al libro e parte (`glifo`: quanto e' lontano, quanto e' grande)."""
    lontano, k = posa.get("glifo") or (0, 0)
    c = np.array([0.0, lontano, 20.0])

    def f():
        if not k:
            return
        x, y = v.xy(c)
        r = 5.0 * k
        segmento(tela, (x, y), (x, y), r, r, None, "glifo", colore_fisso=colore("pink"))
        segmento(tela, (x, y), (x, y), r - 1.2, r - 1.2, None, "glifo", separa=False, colore_fisso=colore("purple_d"))
        for a in (90, 210, 330):                     # il segno: tre punte che si incontrano e un occhio in mezzo
            e = (x + np.cos(np.radians(a)) * (r - 1.6), y + np.sin(np.radians(a)) * (r - 1.6))
            segmento(tela, (x, y), e, 0.55, 0.55, None, "glifo", separa=False, colore_fisso=colore("pink"))
        segmento(tela, (x, y), (x, y), 1.1 * k, 1.1 * k, None, "glifo", separa=False, colore_fisso=colore("white"))
    return (v.prof(c) + 1.0, 5, f)


EXTRA = (_libro, _glifo)

ANIM = _mosse.LETTORE


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
