"""Il bibliotecario muto (nemico_base, aspetto bibliotecario_muto), a griglia: ha dato la voce in prestito a un libro, e il libro non
l'ha restituita. Alto, curvo, la palandrana verde bottiglia con le toppe, gli occhiali tondi, il fazzoletto legato sulla bocca;
al collo un mazzo di chiavi, e sotto il braccio il libro con la bocca, che parla al posto suo e morde. Da fermo gli fa cenno di
stare zitto; per colpire apre il libro, che si spalanca con i denti, e lo sbatte in avanti a due mani. Quando cade il fazzoletto
si scioglie, e il libro si chiude piano."""
import sys

import numpy as np

from . import _libera as L, _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

CORPO = Umano(anca=12.5, busto=13.5, spalle=5.6, fianchi=2.6, braccio=6.2, avambraccio=6.0, coscia=6.2, stinco=6.2, piede=2.4, collo=1.2)
R = {"pelle": Rampa("grey", "grey_l", "white"), "veste": Rampa("teal_d", "green_d", "green_m"), "toppa": Rampa("brown_d", "brown", "tan"), "bende": Rampa("grey_l", "white", "white"), "libro": Rampa("brown_dd", "red_d", "red"),
     "pagine": Rampa("tan", "cream", "white"), "gola": Rampa("ink", "purple_d", "purple"), "ottone": Rampa("orange_d", "amber", "yellow"), "cuoio": Rampa("brown_dd", "brown_d", "brown"), "sangue": Rampa("red_d", "red_d", "red"), "luce": Rampa("orange", "yellow", "white")}
M = {"H": colore("grey"), "h": colore("grey_l"), "S": colore("grey_l"), "s": colore("grey"), "O": colore("amber"), "o": colore("cyan"), "B": colore("white"), "b": colore("grey_l"), "K": colore("ink"), "c": colore("cream")}
TESTA = {
    "down": ["....SSSSSS....", "...SSSSSSSS...", "..HSSSSSSSSH..", ".HHSSSSSSSSHH.", ".HSOOOSSOOOSH.", ".HSOoOOOOoOSH.", "hHSOOOSSOOOSHh", ".hSSSScSSSSSh.", ".BBBBBBBBBBBB.", "..BBbBBBBbBB..", "...BBBBBBBB...", ".....BbbB....."],
    "up": ["....SSSSSS....", "...SSSSSSSS...", "..HSSSSSSSSH..", ".HHHSSSSSSHHH.", ".HHHHHHHHHHHH.", ".HHHHHHHHHHHH.", "hHHHHHHHHHHHHh", ".hHHHHHHHHHHh.", ".BBBBBBBBBBBB.", "..BBBBbbBBBB..", "....bB..Bb....", "...b.....b...."],
    "left": ["....SSSSSS....", "...SSSSSSSS...", "..SSSSSSSSHH..", "..SSSSSSSHHHH.", ".OOOSSSSHHHH..", ".OoOOOOHHHHH..", ".OOOSSSSHHHHh.", "cSSSSSSSHHHh..", ".BBBBBBBBBBB..", ".BBbBBBBBBbB..", "..BBBBBBB..b..", "...bBB........"],
}
S = dict(P.S, falde=12.0, sciarpa=False, fiale=False, busto="veste", braccio="veste", avambraccio="veste", gamba="cuoio", piede="cuoio", camicia=None, larghezza=(4.8, 6.0),
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="cuoio"))


def _libro(tela, v, g, posa):
    """Il libro con la bocca: chiuso sotto il braccio (`apri` 0), che chiacchiera, o spalancato coi denti (1)."""
    k = posa.get("apri") or 0
    m = (g["mano_l"] + g["mano_r"]) / 2 if posa.get("due") else g["mano_l"]
    s = L.lato(v)

    def f():
        x, y = v.xy(m)
        d = (s, 0) if s else (0, 1 if v.dir == "down" else -1)
        x, y = x + d[0] * 2, y + (1 if not s else 0) - 1
        x, y = min(max(x, 10), tela.w - 11), min(y, tela.h - 11)
        if k < 0.15:
            segmento(tela, (x - (3.5 if not s else 1), y - 1), (x + (3.5 if not s else 1), y - 1), 4.6, 4.6, R["libro"], "libro", tappi=False)
            segmento(tela, (x - 3, y + 2.6), (x + 3, y + 2.6), 1.0, 1.0, R["pagine"], "libro", separa=False)
            L.riga(tela, (x - 1.6, y - 2), (x - 1.6, y - 2), 0.7, "yellow", "occhio1")
            L.riga(tela, (x + 1.6, y - 2), (x + 1.6, y - 2), 0.7, "yellow", "occhio2")
            return
        ap = 7.5 * k                                   # le due copertine come mascelle
        for q in (-1, 1):
            if s:
                a, b = (x - s * 3, y), (min(max(x + s * 9, 5), tela.w - 6), y + q * ap)
            else:
                a, b = (x, y - 3 * d[1] * 0), (x + q * (6 + ap * 0.4), y + d[1] * 2 + (0 if q else 0))
            segmento(tela, a, b, 2.4, 3.0, R["libro"], f"cop{q}")
            n = 4
            for i in range(n):
                t = (i + 0.6) / n
                z = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
                w = (z[0], z[1] - q * 3.6) if s else (z[0] - q * 1.0, z[1] + 4.6 * (d[1] or 1))
                segmento(tela, z, w, 1.2, 0.4, R["pagine"], f"dente{q}{i}")
        L.punto(tela, x + s * 2, y, 2.2 + k, R["gola"], "gola")
        segmento(tela, (x + s * 2, y), (x + s * (5 + 3 * k), y + (2 if s else 4 * d[1])), 1.4, 0.8, R["libro"], "segnalibro")
    return (v.prof(m) + 2.0, 2.4, f)


def _addosso(tela, v, g, posa):
    """Le toppe, il mazzo di chiavi al collo; il fazzoletto che cade (`sciolto`)."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        if v.dir != "up":
            p = v.xy(g["collo"] - g["su"] * 5 + avanti * 5)
            for i in range(3):
                segmento(tela, (p[0] + i * 1.8 - 2, p[1]), (p[0] + i * 2.4 - 2.6, p[1] + 4), 0.6, 0.9, R["ottone"], f"chiave{i}")
        for dx, dz in ((-3, 4), (3.4, -4)):
            q = v.xy(g["bacino"] + g["destra"] * dx + g["su"] * dz + avanti * (4 if v.dir != "up" else -4))
            segmento(tela, (q[0] - 1, q[1]), (q[0] + 1, q[1]), 1.5, 1.5, R["toppa"], f"toppa{dx}", tappi=False)
        k = posa.get("sciolto") or 0
        if k:
            segmento(tela, (v.cx + 12, v.piedi - 1 - (1 - k) * 20), (v.cx + 19, v.piedi - (1 - k) * 22), 1.8, 1.0, R["bende"], "fazzoletto")
    return (v.prof(g["bacino"]) + (3.0 if v.dir != "up" else 2.0), 1.6, f)


EXTRA = (_libro, _addosso)
_B = dict(piega=12, gamba_l=(4, 4, 6), gamba_r=(-4, 4, 6), braccio_l=(26, 14, 74), braccio_r=(10, 16, 24), arma=(60, 0), testa_off=(0, 0.6, -0.4))
_DUE = dict(due=1, braccio_l=(70, -8, 30), braccio_r=(70, -8, 30))
ANIM = {
    # il libro parla: lui gli fa segno di stare zitto
    "idle": _mosse.serie(_B, [dict(apri=a, braccio_r=b, testa=(0, 0), respiro=r) for a, b, r in ((0, (10, 16, 24), 0), (0.4, (10, 16, 24), 0.4), (0.0, (30, 10, 60), 0.6), (0.4, (70, -10, 104), 0.6), (0.0, (74, -12, 106), 0.4), (0, (40, 6, 60), 0))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.74, 3, 0.5, 3), [dict(piega=15, bob=-0.6 * (i % 4 == 0), braccio_r=(14 + 20 * np.sin(i * np.pi / 4), 14, 24), apri=0.35 if i in (2, 3) else 0) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(_DUE, apri=0.3, piega=8, lampo=True), dict(_DUE, braccio_l=(100, -6, 40), braccio_r=(100, -6, 40), apri=0.6, piega=0, lampo=True), dict(_DUE, braccio_l=(120, -4, 50), braccio_r=(120, -4, 50), apri=0.9, piega=-4, avanti=-1, lampo=True, gamba_l=(18, 5, 26)), dict(_DUE, braccio_l=(126, -4, 52), braccio_r=(126, -4, 52), apri=1.0, piega=-5, avanti=-1.5, lampo=True, gamba_l=(20, 5, 28))], False),
    "attack": _mosse.serie(_B, [dict(_DUE, braccio_l=(106, -4, 20), braccio_r=(106, -4, 20), apri=1.1, piega=14, avanti=1, gamba_l=(26, 5, 26), gamba_r=(-18, 5, 8)), dict(_DUE, braccio_l=(92, -4, 4), braccio_r=(92, -4, 4), apri=1.0, piega=24, avanti=2, gamba_l=(34, 5, 34), gamba_r=(-26, 5, 8)), dict(_DUE, braccio_l=(84, -4, 0), braccio_r=(84, -4, 0), apri=0.05, piega=28, avanti=2.5, gamba_l=(36, 5, 36), gamba_r=(-28, 5, 8)),
        dict(_DUE, braccio_l=(80, -4, 4), braccio_r=(80, -4, 4), apri=0.0, piega=28, avanti=2.5, gamba_l=(36, 5, 36), gamba_r=(-28, 5, 8)), dict(_DUE, braccio_l=(60, -4, 30), braccio_r=(60, -4, 30), apri=0.4, piega=20, avanti=1, gamba_l=(20, 5, 24), gamba_r=(-14, 5, 8)), dict()], False),
    "stagger": _mosse.serie(_B, [dict(piega=-8, avanti=-2, braccio_r=(60, 40, 30), sangue=0.9, apri=0.7), dict(piega=22, avanti=-3, gamba_l=(20, 5, 40), gamba_r=(0, 5, 34), sangue=1.4, apri=0.2), dict(piega=20, avanti=-2.5, gamba_l=(20, 5, 40), gamba_r=(0, 5, 34), apri=0.5), dict(piega=14, avanti=-1)], False),
    "death": _mosse.serie(_B, [dict(piega=-8, sangue=1.2, apri=0.9, braccio_r=(60, 40, 30)), dict(piega=16, sangue=1.5, apri=0.7, gamba_l=(26, 5, 50), gamba_r=(8, 5, 46), sciolto=0.2), dict(piega=22, apri=0.5, gamba_l=(50, 6, 96), gamba_r=(8, 6, 96), sciolto=0.5), dict(_DUE, piega=24, apri=0.5, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(50, -6, 40), braccio_r=(50, -6, 40), sciolto=0.8),
        dict(_DUE, piega=26, apri=0.35, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(46, -6, 40), braccio_r=(46, -6, 40), sciolto=1.0), dict(_DUE, piega=30, apri=0.2, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(40, -6, 40), braccio_r=(40, -6, 40), sciolto=1.0),
        *[dict(_DUE, piega=q, apri=0.0, gamba_l=(50, 6, 98), gamba_r=(8, 6, 98), braccio_l=(34, -6, 40), braccio_r=(34, -6, 40), sciolto=1.0, testa_off=(0, 1.6, -1.6)) for q in (36, 40, 42, 42)]], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
