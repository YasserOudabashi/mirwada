"""Il Doppio (nemico_base, aspetto il_doppio), a griglia: quello che Enel sarebbe se avesse preso la fiala invece del Libro. E'
Enel, coi colori rovesciati: cappotto rosso sangue, sciarpa blu, capelli bianchi, gli occhi viola accesi; una fiala vuota gli
pende dal collo e dalla mano sinistra gli crescono dita di cristallo. Sta dritto dove Enel sta curvo, e guarda la sua mano come
se fosse di un altro; combatte senza guardia: finge col braccio, poi colpisce dal basso con la spada al contrario. Quando cade
si specchia: per un attimo e' proprio Enel, poi va in pezzi come un vetro."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..pixel import Rampa, colore, segmento

CORPO = P.CORPO
R = dict(P.R, cappotto=Rampa("brown_dd", "red_d", "red"), camicia=Rampa("ink", "navy", "slate_d"), pantaloni=Rampa("ink", "brown_dd", "brown_d"), sciarpa=Rampa("blue_d", "blue", "cyan"), capelli=Rampa("grey", "grey_l", "white"), coppola=Rampa("ink", "navy", "slate_d"),
         lama=Rampa("purple_d", "purple", "pink", riflesso="white"), luce=Rampa("purple_d", "purple", "white"), pelle=Rampa("tan", "cream", "white"), cristallo=Rampa("purple_d", "purple", "white"), vetro=Rampa("blue", "cyan", "white"), sangue=Rampa("purple_d", "purple", "pink"))
M = dict(P.M, C=colore("navy"), c=colore("slate_d"), q=colore("ink"), H=colore("grey_l"), h=colore("white"), n=colore("grey"), S=colore("cream"), s=colore("white"), d=colore("tan"), e=colore("purple"), E=colore("purple_d"), g=colore("pink"))
TESTA, DOLORE, S = P.TESTA, getattr(P, "DOLORE", P.TESTA), P.S


def _cristalli(tela, v, g, posa):
    """La mano sinistra di cristallo (`cresce` 0..1) e la fiala vuota al collo."""
    k = 0.5 + (posa.get("cresce") or 0)
    avanti = np.cross(g["su"], g["destra"])

    def f():
        m, e = np.array(v.xy(g["mano_l"])), np.array(v.xy(g["gomito_l"]))
        d = (m - e) / max(np.linalg.norm(m - e), 1e-6)
        n = np.array([-d[1], d[0]])
        for i in range(4):
            z = m + d * (4 + 5 * k * (1 if i in (1, 2) else 0.7)) + n * (i - 1.5) * (1.6 + k)
            z = (min(max(z[0], 3), tela.w - 4), min(max(z[1], 3), tela.h - 4))
            segmento(tela, tuple(m), z, 1.7, 0.4, R["cristallo"], f"cri{i}")
        if v.dir != "up":
            q = v.xy(g["collo"] - g["su"] * 6 + avanti * 4)
            segmento(tela, (q[0], q[1] - 1), (q[0], q[1] + 1.6), 1.3, 1.5, R["vetro"], "fiala")
            L.riga(tela, (q[0], q[1] - 2.8), (q[0], q[1] - 2.2), 0.8, "brown", "fiala")
    return (v.prof(g["mano_l"]) + 1.4, 2.4, f)


EXTRA = (*getattr(P, "EXTRA", ()), _cristalli)
_NO = dict(arma_su="mano")
_B = dict(_NO, piega=-2, gamba_l=(3, 3, 2), gamba_r=(-3, 3, 2), braccio_l=(6, 14, 10), braccio_r=(8, 16, 10), arma=(-48, 170), presa=1.0)
_FINTA = dict(_NO, piega=6, gira=26, braccio_l=(86, 6, 20), braccio_r=(-34, 20, 40), arma=(-10, 180), cresce=0.6, gamba_l=(22, 4, 26), gamba_r=(-14, 4, 12))
ANIM = {
    # alza la mano di cristallo e la guarda come se fosse di un altro
    "idle": _mosse.serie(_B, [dict(respiro=r, braccio_l=b, cresce=c, testa=(0, t)) for r, b, c, t in ((0, (6, 14, 10), 0, 0), (0.4, (30, 12, 60), 0.1, 0), (0.8, (50, 6, 100), 0.4, -14), (0.8, (52, 6, 104), 0.7, -14), (0.4, (50, 6, 100), 0.3, -14), (0, (24, 12, 50), 0, 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.9, 0, 0.5, 2), [dict(piega=1, braccio_l=(6, 12, 8), braccio_r=(8, 14, 8), cresce=0.1) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(_FINTA, gira=10, braccio_l=(60, 8, 40), lampo=True, cresce=0.4), dict(_FINTA, lampo=True), dict(_FINTA, piega=12, gira=36, lampo=True, cresce=0.9, avanti=-0.5), dict(_FINTA, piega=16, gira=42, lampo=True, cresce=1.1, avanti=-1, gamba_l=(30, 4, 40), gamba_r=(-14, 4, 20))], False),
    # il colpo vero arriva dal basso, con la spada al contrario
    "attack": _mosse.serie(_B, [dict(_NO, piega=18, gira=10, braccio_l=(30, 20, 30), braccio_r=(10, 10, 20), arma=(-40, 60), avanti=1, gamba_l=(36, 4, 40), gamba_r=(-24, 4, 10)), dict(_NO, piega=8, gira=-16, braccio_l=(-10, 26, 30), braccio_r=(80, 4, 10), arma=(30, 20), avanti=0, gamba_l=(38, 4, 34), gamba_r=(-30, 4, 8)), dict(_NO, piega=-4, gira=-34, braccio_l=(-20, 30, 30), braccio_r=(130, 10, 10), arma=(60, -20), avanti=2.5, gamba_l=(34, 4, 26), gamba_r=(-28, 4, 8)),
        dict(_NO, piega=-6, gira=-38, braccio_l=(-20, 30, 30), braccio_r=(142, 14, 10), arma=(76, -40), avanti=2.5, gamba_l=(32, 4, 24), gamba_r=(-26, 4, 8)), dict(_NO, piega=0, gira=-14, braccio_r=(70, 20, 40), arma=(20, 60), avanti=1), dict()], False),
    "stagger": _mosse.serie(_B, [dict(piega=-10, avanti=-2, braccio_l=(60, 44, 20), braccio_r=(40, 40, 20), sangue=0.9, faccia="dolore", cresce=1.0), dict(piega=16, avanti=-3, gamba_l=(20, 4, 40), gamba_r=(0, 4, 34), sangue=1.4, faccia="dolore", braccio_l=(40, 4, 90), cresce=1.3), dict(piega=14, avanti=-2.5, gamba_l=(20, 4, 40), gamba_r=(0, 4, 34), faccia="dolore", braccio_l=(40, 4, 90), cresce=0.8), dict(piega=4, avanti=-1)], False),
    "death": _mosse.serie(_B, [dict(piega=-10, sangue=1.3, braccio_l=(60, 44, 20), braccio_r=(40, 40, 20), faccia="dolore", cresce=1.2), dict(piega=14, sangue=1.5, gamba_l=(26, 4, 54), gamba_r=(6, 4, 48), braccio_l=(40, 4, 90), faccia="dolore", cresce=1.4), dict(piega=18, gamba_l=(52, 5, 100), gamba_r=(8, 5, 100), braccio_l=(30, 6, 60), arma=(-20, 60)), dict(piega=14, gamba_l=(52, 5, 100), gamba_r=(8, 5, 100), specchio=1, arma=(-20, 60)),
        dict(piega=12, gamba_l=(52, 5, 100), gamba_r=(8, 5, 100), specchio=1, arma=(-20, 60), crepa=1), dict(vetri=1.1), dict(vetri=1.4), dict(vetri=1.7), dict(vetri=2.0), dict(vetri=2.0)], False),
}


def disegna(tela, v, g, posa):
    k = (posa.get("vetri") or 0) - 1
    if k >= 0:                                         # in pezzi, come uno specchio
        rng = np.random.RandomState(6)
        for i in range(13):
            dx, h, r = (rng.rand() - 0.5) * 36, rng.rand() * 30, 2.4 + rng.rand() * 3
            x, y = v.cx + dx * (0.5 + 0.5 * k), v.piedi - 1 - h * (1 - k) ** 1.4 - (i % 3)
            a = rng.rand() * 3 + k * 2
            L.pezza(tela, [(x + np.cos(a + q) * r, y + np.sin(a + q) * r * (1 - 0.55 * k)) for q in (0, 2.3, 4.0)], (R["cristallo"], R["vetro"], R["cappotto"], R["sciarpa"])[i % 4], f"vetro{i}")
        return
    if posa.get("specchio"):                           # per un attimo e' proprio Enel
        P.disegna(tela, v, g, dict(posa, arma_su="mano"), st=P)
        if posa.get("crepa"):
            x, y = v.cx, v.piedi - 18
            for a, b in (((0, -14), (3, -4)), ((3, -4), (-3, 3)), ((-3, 3), (2, 14)), ((3, -4), (10, -1)), ((-3, 3), (-11, 1))):
                L.riga(tela, (x + a[0], y + a[1]), (x + b[0], y + b[1]), 0.6, "white", "crepa")
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
