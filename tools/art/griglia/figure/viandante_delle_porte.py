"""Il viandante delle porte (nemico_base, aspetto viandante_delle_porte), a griglia: e' entrato in una porta della Frontiera e ne
sta ancora uscendo. Un pellegrino col cappello largo, la mantella rattoppata e lo zaino pieno di porte pieghevoli e maniglie;
al posto della mano sinistra ha un varco blu tondo in cui il braccio finisce, e il pugno gli esce da un altro varco un po' piu'
in la'. Da fermo il braccio lontano lo saluta per conto suo; per colpire infila il pugno nel varco, e quello arriva da davanti
a te. Muore uscendo, finalmente: una porta si apre, lui ci passa, e resta solo il cappello."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=12.0, busto=12.0, spalle=5.6, fianchi=2.6, braccio=5.6, avambraccio=5.4, coscia=6.0, stinco=6.0, piede=2.4, collo=0.9)
R = {"pelle": Rampa("skin_m", "skin_l", "cream"), "mantella": Rampa("blue_d", "slate", "grey"), "toppa": Rampa("rust", "orange", "amber"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "braghe": Rampa("navy", "slate_d", "slate"), "porta": Rampa("brown_d", "brown", "tan"),
     "ottone": Rampa("orange_d", "amber", "yellow", riflesso="white"), "varco": Rampa("blue_d", "blue", "cyan"), "sangue": Rampa("blue_d", "blue", "cyan"), "luce": Rampa("blue", "cyan", "white")}
M = {"C": colore("brown"), "c": colore("brown_d"), "T": colore("tan"), "S": colore("skin_l"), "s": colore("skin_m"), "B": colore("grey"), "b": colore("slate"), "K": colore("ink"), "E": colore("cyan"), "r": colore("red")}
TESTA = {
    "down": [".....CCCC.....", "....CCCCCC....", "....CrrrrC....", "TCCCCCCCCCCCCc", ".cccccccccccc.", "...ssssssss...", "...SKKSSKKS...", "...SEKSSKES...", "...SSSssSSS...", "...BBBBBBBB...", "...bBBBBBBb...", "....bBBBBb...."],
    "up": [".....CCCC.....", "....CCCCCC....", "....CrrrrC....", "TCCCCCCCCCCCCc", ".cccccccccccc.", "...bbbbbbbb...", "...bbbbbbbb...", "...bbbbbbbb...", "...bbbbbbbb...", "....ssssss....", "....ssssss....", ".............."],
    "left": ["......CCCC....", ".....CCCCCC...", ".....rrrrCC...", ".TCCCCCCCCCCCc", "..cccccccccc..", "...sssssbbb...", "..SKKSSsbbb...", "..SEKSSSbbb...", ".SSSSSSsbb....", "..BBBBBBb.....", ".BBBBBBb......", "..bBBBb......."],
}
S = dict(P.S, falde=9.0, sciarpa=False, fiale=False, busto="mantella", braccio="mantella", avambraccio="mantella", gamba="braghe", piede="cuoio", camicia=None, larghezza=(5.0, 6.6),
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def varco(tela, x, y, r, s, nome, fase=0.0):
    """Un varco tondo: anello di luce blu, dentro il buio con due stelle (di profilo e' una fessura)."""
    k = 0.36 if s else 1.0
    n = 10
    for i in range(n):
        a = i * 2 * np.pi / n + fase
        q = (x + np.cos(a) * r * k, y + np.sin(a) * r)
        L.punto(tela, q[0], q[1], 1.7 if i % 2 else 1.3, R["varco"], nome, uniti=(nome,))
    for i in range(5):
        L.riga(tela, (x, y - r * 0.7 + i * r * 0.35), (x, y - r * 0.7 + i * r * 0.35), max(r * 0.62 * k, 0.7), "ink", nome)
    L.riga(tela, (x + r * 0.2 * k, y - r * 0.3), (x + r * 0.2 * k, y - r * 0.3), 0.5, "white", nome)


def _zaino(tela, v, g, posa):
    """Lo zaino con le porte pieghevoli arrotolate e le maniglie che tintinnano; le toppe sulla mantella."""
    avanti = np.cross(g["su"], g["destra"])
    s = L.lato(v)
    c = g["spalle_c"] - avanti * 5 - g["su"] * 4

    def f():
        x, y = v.xy(c)
        k = 0.6 if s else 1.0
        segmento(tela, (x, y - 4), (x, y + 6), 6.2 * k, 6.6 * k, R["cuoio"], "zaino", tappi=False)
        for i, (dx, h) in enumerate(((-6, 17), (0, 21), (6, 15))):
            L.pezza(tela, [(x + dx * k - 2.6 * k - 0.6, y + 2), (x + dx * k + 2.6 * k + 0.6, y + 2), (x + dx * k + 2.6 * k + 0.6, y + 2 - h), (x + dx * k - 2.6 * k - 0.6, y + 2 - h)], (R["porta"], R["toppa"], R["mantella"])[i], f"porticina{i}")
            L.riga(tela, (x + dx * k + 1.2 * k, y - h * 0.45), (x + dx * k + 1.2 * k, y - h * 0.45), 0.8, "yellow", f"porticina{i}")
        segmento(tela, (x - 6.4 * k, y + 1), (x + 6.4 * k, y + 1), 1.1, 1.1, R["cuoio"], "cinghia")
    return (v.prof(c) - (3.0 if v.dir != "up" else -4.0), 1.2, f)


def _toppe(tela, v, g, posa):
    avanti = np.cross(g["su"], g["destra"])

    def f():
        for i, (dx, dz) in enumerate(((-3, 3), (2.6, -2), (-1, -6))):
            q = v.xy(g["bacino"] + g["destra"] * dx + g["su"] * dz + avanti * (4 if v.dir != "up" else -4))
            segmento(tela, (q[0] - 1.2, q[1]), (q[0] + 1.2, q[1]), 1.4, 1.4, R["toppa"], f"toppa{i}", tappi=False)
            L.riga(tela, (q[0] - 1.6, q[1] - 1.8), (q[0] - 0.4, q[1] - 1.8), 0.4, "cream", f"toppa{i}")
    return (v.prof(g["bacino"]) + (3.0 if v.dir != "up" else 1.0), 1.6, f)


def _varchi(tela, v, g, posa):
    """Il varco in cui entra il braccio sinistro e quello da cui esce il pugno (`pugno` = (avanti, di lato, alto) dal corpo)."""
    s = L.lato(v)
    u = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[v.dir]

    def f():
        m = v.xy(g["mano_l"])
        fase = (posa.get("fase") or 0) * 2 * np.pi
        if posa.get("senza"):
            return
        varco(tela, m[0] + u[0] * 1, m[1] + 1, 4.0, s, "varco1", fase)
        a, l, h = posa.get("pugno") or (4, 15, 16)
        z = (v.cx + u[0] * a + (0 if s else l) - (u[0] * 0), v.piedi - h + (u[1] * a * 0.75 if not s else -l * 0.35))
        z = (min(max(z[0], 9), tela.w - 10), min(max(z[1], 9), tela.h - 10))
        varco(tela, z[0], z[1], 5.0, s, "varco2", -fase)
        k = posa.get("fuori") or 0.5                   # quanto esce il pugno
        d = u if (s or posa.get("colpo")) else (0.25, -1.0)
        q = (min(max(z[0] + d[0] * 9 * k, 5), tela.w - 6), min(max(z[1] + d[1] * 9 * k, 5), tela.h - 6))
        segmento(tela, z, q, 2.4, 2.2, R["mantella"], "braccio2")
        L.punto(tela, q[0], q[1], 2.9, R["pelle"], "pugno2")
        if not posa.get("colpo"):                      # la mano aperta che saluta
            o = posa.get("saluta") or 0
            for e in (-1, 0, 1):
                segmento(tela, q, (q[0] + e * 2 + o * 2, q[1] - 4), 0.9, 0.7, R["pelle"], "pugno2", uniti=("pugno2",))
    return (30 if v.dir != "up" else -10, 3.2, f)


EXTRA = (_zaino, _toppe, _varchi)
_B = dict(piega=8, gamba_l=(5, 4, 8), gamba_r=(-5, 4, 6), braccio_l=(20, 34, 40), braccio_r=(26, 20, 50), arma=(60, 0))
ANIM = {
    "idle": _mosse.serie(_B, [dict(fase=i / 6, fuori=k, saluta=a, respiro=r, testa=(0, t)) for i, (k, a, r, t) in enumerate(((0.3, 0, 0, 0), (0.7, 0, 0.4, 0), (1.0, 1, 0.7, 20), (1.0, -1, 0.7, 20), (1.0, 1, 0.4, 0), (0.6, 0, 0, 0)))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.85, 2, 0.7, 3), [dict(fase=i / 8, piega=12, fuori=0.6, saluta=0.8 * np.sin(i * np.pi / 4), braccio_r=(26 + 22 * np.sin(i * np.pi / 4), 18, 40), pugno=(4, 15 + 2 * np.sin(i * np.pi / 4), 16 + 2 * np.cos(i * np.pi / 4))) for i in range(8)]), True),
    # il pugno lontano rientra, il braccio si carica dietro
    "anticipo": _mosse.serie(_B, [dict(fase=0.1, fuori=0.2, lampo=True, pugno=(10, 8, 18)), dict(fase=0.3, fuori=0.05, colpo=1, lampo=True, piega=2, gira=-20, braccio_l=(-20, 30, 80), pugno=(16, 3, 20)), dict(fase=0.5, fuori=0.05, colpo=1, lampo=True, piega=-2, gira=-30, braccio_l=(-34, 30, 100), pugno=(20, 0, 20), gamba_l=(18, 5, 24)), dict(fase=0.7, fuori=0.05, colpo=1, lampo=True, piega=-3, gira=-34, braccio_l=(-40, 30, 106), pugno=(21, 0, 20), gamba_l=(20, 5, 28))], False),
    "attack": _mosse.serie(_B, [dict(fase=0.8, fuori=0.4, colpo=1, piega=14, gira=0, braccio_l=(50, 10, 40), pugno=(20, 0, 20), avanti=1, gamba_l=(26, 5, 26), gamba_r=(-18, 5, 8)), dict(fase=0.9, fuori=1.0, colpo=1, piega=22, gira=18, braccio_l=(92, 0, 0), pugno=(17, 0, 20), avanti=2, gamba_l=(32, 5, 30), gamba_r=(-26, 5, 8)), dict(fase=0.0, fuori=1.35, colpo=1, piega=24, gira=22, braccio_l=(94, 0, 0), pugno=(16, 0, 20), avanti=2, gamba_l=(34, 5, 32), gamba_r=(-28, 5, 8)),
        dict(fase=0.1, fuori=1.2, colpo=1, piega=23, gira=20, braccio_l=(92, 0, 2), pugno=(16, 0, 20), avanti=2, gamba_l=(34, 5, 32), gamba_r=(-28, 5, 8)), dict(fase=0.2, fuori=0.4, piega=14, gira=8, braccio_l=(50, 20, 30), pugno=(10, 8, 18), avanti=1), dict(fase=0.3)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_l=(60, 44, 20), braccio_r=(50, 44, 20), sangue=0.9, fuori=0.9, fase=0.2), dict(piega=18, avanti=-3, gamba_l=(20, 5, 40), gamba_r=(0, 5, 34), sangue=1.4, fuori=0.4, fase=0.5), dict(piega=16, avanti=-2.5, gamba_l=(20, 5, 40), gamba_r=(0, 5, 34), fuori=0.3, fase=0.7), dict(piega=11, avanti=-1, fase=0.9)], False),
    # una porta si apre dietro di lui: esce
    "death": _mosse.serie(_B, [dict(piega=-8, sangue=1.3, braccio_l=(60, 44, 20), braccio_r=(50, 44, 20), fuori=0.8), dict(piega=14, sangue=1.4, gamba_l=(22, 5, 44), gamba_r=(4, 5, 40), fuori=0.4), dict(piega=16, gamba_l=(30, 5, 66), gamba_r=(8, 5, 66), senza=1, uscita=0.2), dict(piega=10, gamba_l=(20, 5, 40), gamba_r=(6, 5, 40), senza=1, uscita=0.5, braccio_r=(60, 20, 30)), dict(piega=2, senza=1, uscita=0.8, braccio_r=(140, 20, 20)),
        dict(uscita=1.1), dict(uscita=1.4), dict(uscita=1.75), dict(uscita=2.0), dict(uscita=2.0)], False),
}


def _uscita(tela, v, k, dietro):
    """La porta che si apre dietro di lui: cornice, luce, l'anta aperta; poi si chiude e svanisce."""
    x, y = v.cx, v.piedi - 1
    q = min(k * 1.4, 1.0) if k <= 1 else max(0.0, 1 - (k - 1) * 1.05)
    if q > 0.06:
        w, h = 12 * q, 42
        L.pezza(tela, [(x - w - 2.4, y), (x + w + 2.4, y), (x + w + 2.4, y - h - 2.4), (x - w - 2.4, y - h - 2.4)], R["porta"], "cornice")
        L.pezza(tela, [(x - w, y), (x + w, y), (x + w, y - h), (x - w, y - h)], Rampa("cyan", "white", "white"), "luce", uniti=("cornice",))
        L.pezza(tela, [(x + w, y), (x + w + 6 * q, y + 3), (x + w + 6 * q, y - h + 4), (x + w, y - h)], R["porta"], "anta")
        L.punto(tela, x + w + 4 * q, y - 17, 1.1, R["ottone"], "maniglia")


def disegna(tela, v, g, posa):
    k = posa.get("uscita") or 0
    if k:
        _uscita(tela, v, k, True)
    if k >= 1:                                         # resta il cappello
        x, y = v.cx - 6, v.piedi - 1 - max(0, 1.4 - k) * 14
        segmento(tela, (x - 8, y), (x + 8, y), 1.7, 1.7, R["cuoio"], "tesa")
        segmento(tela, (x - 2.4, y - 3), (x + 2.4, y - 3), 3.0, 3.0, R["cuoio"], "cupola", uniti=("tesa",))
        L.riga(tela, (x - 4, y - 1.8), (x + 4, y - 1.8), 0.7, "red", "cupola")
        return
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
