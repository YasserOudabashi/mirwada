"""Chi muoveva la marea (personaggio, aspetto soglia_04), a griglia: spense la luna per non farsi trovare. Una figura bianca col
velo bagnato fino ai piedi, i capelli d'argento incollati al viso, gli occhi rossi, la corona di conchiglie; dietro la testa ha
il disco della luna, nero e crepato, con un orlo di luce che non riesce a spegnere del tutto. Dall'orlo della veste scende
acqua di mare. Da ferma alza una mano e la luna si riaccende di uno spicchio; subito la copre."""
import sys

import numpy as np

from . import _abiti as A, _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

SOLO = ("idle", "walk")
CORPO = Umano(anca=13.0, busto=12.0, spalle=4.8, fianchi=2.4, braccio=5.8, avambraccio=5.6, coscia=6.4, stinco=6.4, piede=2.2, collo=1.3)
R = {"pelle": Rampa("grey", "grey_l", "white"), "veste": Rampa("grey_l", "white", "white"), "ombra_v": Rampa("slate", "grey", "grey_l"), "velo": Rampa("grey", "grey_l", "white"), "luna": Rampa("ink", "navy", "slate_d"), "luce": Rampa("grey_l", "white", "white"), "acqua": Rampa("blue", "cyan", "white"), "conchiglia": Rampa("tan", "cream", "white"), "cuoio": Rampa("slate_d", "slate", "grey"), "rosso": Rampa("red_d", "red", "pink"), "sangue": Rampa("blue", "cyan", "white")}
M = {"H": colore("grey_l"), "h": colore("white"), "n": colore("grey"), "S": colore("white"), "s": colore("grey_l"), "k": colore("ink"), "r": colore("red"), "R": colore("red_d"), "c": colore("cream"), "t": colore("tan"), "p": colore("pink")}
TESTA = {
    "down": ["..c...c...c...", "..tc.cpc.ct...", "..ccctpctccc..", "...HhHHHHhH...", "..HhHHHHHHHH..", "..HHSSHHSSHH..", "..HSSSSSSSSH..", "..HkkSSSSkkH..", "..HSrRSSrRSH..", "..HSSSssSSSH..", "..nHSSSSSSHn..", "..nHSSkkSSHn..", "..n.SSSSSS.n.."],
    "up": ["..c...c...c...", "..tc.cpc.ct...", "..ccctpctccc..", "...HhHHHHhH...", "..HhHHHHHHHH..", "..HHHHhHHHHH..", "..HHhHHHHHHH..", "..HHhHHHhHHH..", "..HHHHHHhHHH..", "..HHHhHHHHHH..", "..nHHhHHHHHn..", "..nHHHHHhHHn..", "..n.nHHHhn.n.."],
    "left": ["...c...c...c..", "...tc.cpc.ct..", "...ccctpctccc.", "....HhHHHHhHH.", "...HhHHHHHHHH.", "...SSHHHHHHHH.", "..SSSSHHhHHHH.", "..kkSSSHhHHHH.", "..SrRSsHHHHHH.", ".SSSSSsHHHhHn.", "..SSSSHHHHhHn.", "..kkSSHHhHHHn.", "...SSS.HhHHn.."],
}
S = dict(P.S, falde=0.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="veste", gamba="cuoio", piede="pelle", camicia=None, larghezza=(4.2, 4.8), spessore=0.92, testa_su=5.0, arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _luna(tela, v, g, posa):
    """Il disco nero dietro la testa; `accesa` 0..1: lo spicchio che si riaccende."""
    k = posa.get("accesa") or 0
    s = L.lato(v)
    c = g["testa"] + g["su"] * 7 - np.array([0, 6.0, 0])

    def f():
        x, y = v.xy(c)
        r = 11.0
        q = 0.42 if s else 1.0
        n = 16
        L.pezza(tela, [(x + np.cos(i * 2 * np.pi / n) * (r + 0.9) * q, y + np.sin(i * 2 * np.pi / n) * (r + 0.9)) for i in range(n)], R["luce"], "alone")
        L.pezza(tela, [(x + np.cos(i * 2 * np.pi / n) * r * q, y + np.sin(i * 2 * np.pi / n) * r) for i in range(n)], R["luna"], "luna", uniti=("alone",), separa=False)
        if k:                                          # lo spicchio
            sp = [(x + np.cos(a) * r * q, y + np.sin(a) * r) for a in np.linspace(-np.pi / 2, np.pi / 2, 9)]
            sp += [(x + np.cos(a) * r * q * (1 - 1.1 * k), y + np.sin(a) * r) for a in np.linspace(np.pi / 2, -np.pi / 2, 9)]
            L.pezza(tela, sp, R["luce"], "spicchio", uniti=("luna", "alone"), separa=False)
        for a, b in (((-5, -7), (-2, -2)), ((-2, -2), (-6, 3)), ((-2, -2), (3, 1))):
            L.riga(tela, (x + a[0] * q, y + a[1]), (x + b[0] * q, y + b[1]), 0.4, "slate", "luna")
    return (v.prof(c) - (4.0 if v.dir != "up" else -9.0), 0.2 if v.dir != "up" else 3.6, f)


def _velo(tela, v, g, posa):
    o = posa.get("gonna") or 0
    s = L.lato(v)

    def f():
        x, y = v.xy(g["testa"] + g["su"] * 6 - np.array([0, 4.0, 0]))
        b = v.piedi - 1
        w = 5.5 if not s else 3.0
        L.pezza(tela, [(x - w, y), (x + w, y), (x + w + 5 + o - s * 6, b - 3), (x + w * 0.4 + o - s * 5, b), (x - w * 0.4 + o - s * 5, b - 3), (x - w - 5 + o - s * 6, b)], R["velo"], "velo")
        for k in (-0.4, 0.3):
            L.riga(tela, (x + k * w, y + 8), (x + k * w * 2.4 + o - s * 5, b - 4), 0.4, "grey", "velo")
    return (v.prof(g["bacino"]) - (3.0 if v.dir != "up" else -5.0), 0.5 if v.dir != "up" else 2.9, f)


def _acqua(tela, v, g, posa):
    t = posa.get("scorre") or 0

    def f():
        for i in range(5):
            x = v.cx - 8 + i * 4
            j = (t + i * 0.37) % 1
            L.punto(tela, x + np.sin(i) * 1.4, v.piedi - 1 + j * 2.6, 1.3 - 0.5 * j, R["acqua"], f"goccia{i}", separa=False)
        L.riga(tela, (v.cx - 9, v.piedi + 0.4), (v.cx + 9, v.piedi + 0.4), 0.6, "cyan", "orlo_a")
    return (A.davanti(v, g) + 1.0, 1.4, f)


EXTRA = (_luna, _velo, A.gonna(R, "veste", 13.5, 7.8, balza="grey"), _acqua)
_B = dict(piega=0, gamba_l=(2, 2, 2), gamba_r=(-2, 2, 2), braccio_l=(8, 12, 14), braccio_r=(8, 12, 14), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(scorre=0.0), dict(scorre=0.17, braccio_r=(60, 16, 60), accesa=0.15, respiro=0.4), dict(scorre=0.34, braccio_r=(120, 20, 40), accesa=0.55, respiro=0.7, testa_off=(0, 0, 0.6)), dict(scorre=0.5, braccio_r=(134, 20, 30), accesa=0.8, respiro=0.7, testa_off=(0, 0, 0.8)), dict(scorre=0.67, braccio_r=(150, 10, 90), braccio_l=(150, 10, 90), accesa=0.25, respiro=0.4, testa_off=(0, 0.4, -0.6), piega=6), dict(scorre=0.84, braccio_r=(60, 10, 60), braccio_l=(60, 10, 60), piega=3)], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.5, 0, 0.3, 2), [dict(scorre=i / 8, gonna=2.0 * np.sin(i * np.pi / 4), bob=0.8 * abs(np.sin(i * np.pi / 4)), braccio_l=(20, 22, 20), braccio_r=(20, 22, 20)) for i in range(8)]), True),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
