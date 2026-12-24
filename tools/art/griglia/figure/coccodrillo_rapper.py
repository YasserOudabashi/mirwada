"""Il Coccodrillo che rima (mini-boss delle notti in piazza), a griglia, cella 160: il Difetto Originale invento' una battuta su
un coccodrillo che faceva le rime, e si alzo' per andare alla porta prima di dire il finale. La battuta, rimasta a meta', ha
imparato a camminare, a vestirsi e a stare sul tempo. Un coccodrillo in piedi, verde bottiglia, col cilindro sbilenco, il frac
viola aperto sulla pancia gialla, gli occhialini scuri da cieco, una catena d'oro grossa come una gomena con la chiave di
violino, un dente d'oro e una tromba da grammofono in mano per farsi sentire. Batte il tempo con la coda anche da fermo: al
quattro rima, al cinque morde. Quando cade si inchina, aspetta l'applauso, e il cilindro rotola via. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, segmento

NEL_GIOCO = True             # boss_coccodrillo_rapper_<anim>.png (US-1517)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=22.0, busto=25.0, spalle=11.0, fianchi=6.0, braccio=11.0, avambraccio=11.0,
              coscia=11.0, stinco=11.0, piede=7.0, collo=2.0)
R = {"pelle": Rampa("teal_d", "green_d", "green_m"), "pancia": Rampa("orange_d", "amber", "yellow"), "frac": Rampa("ink", "purple_d", "purple"),
     "oro": Rampa("orange_d", "amber", "yellow", riflesso="white"), "cilindro": Rampa("ink", "navy", "slate_d"), "nastro": Rampa("red_d", "red", "pink"),
     "denti": Rampa("tan", "cream", "white"), "gola": Rampa("brown_dd", "red_d", "red"), "cuoio": Rampa("ink", "brown_dd", "brown_d"),
     "ottone": Rampa("brown_d", "orange_d", "amber", riflesso="yellow"), "braghe": Rampa("ink", "slate_d", "slate"), "sangue": Rampa("red_d", "red", "pink"),
     "luce": Rampa("orange", "yellow", "white"), "scaglie": Rampa("teal_d", "green_m", "green")}
M = {"K": colore("ink")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=9.0, sciarpa=False, fiale=False, busto="frac", braccio="frac", avambraccio="frac",
         gamba="braghe", piede="pelle", camicia=None, larghezza=(11.0, 13.0), spessore=2.3, testa_su=10.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="cuoio", elsa="cuoio", metallo="ottone"))


def _coda(tela, v, g, posa):
    """La coda lunga con la cresta: batte il tempo (`coda` gradi di lato, `su` quanto si alza)."""
    lato, su = np.radians(posa.get("coda") or 0), posa.get("coda_su") or 0
    b = g["bacino"]

    def f():
        pti = [b + np.array([0, -4.0, -2.0])]
        for i in range(1, 8):
            a = lato * (0.4 + i * 0.16)
            r = 6.4
            q = pti[-1] + np.array([np.sin(a) * r, -np.cos(a) * r, (-4.2 if i < 4 else -0.6) + su * (i - 2) * 0.9])
            q[2] = max(q[2], 2.6)
            pti.append(q)
        for i in range(7):
            segmento(tela, v.xy(pti[i]), v.xy(pti[i + 1]), 8.0 - i, 7.0 - i, R["pelle"], "coda", uniti=("coda",))
        for i in range(1, 7):
            x, y = v.xy(pti[i])
            segmento(tela, (x, y - 6.5 + i), (x + (1 if v.dir != "right" else -1) * 1.5, y - 10.5 + i), 2.2, 0.5, R["scaglie"], f"cresta{i}")
    return (v.prof(b) - 6.0 if v.dir != "up" else v.prof(b) + 5.0, 1.0, f)


def _pancia(tela, v, g, posa):
    """La pancia gialla a fasce fra i due lembi del frac, e la catena d'oro con la chiave di violino."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        if v.dir == "up":
            a, b = v.xy(g["bacino"] + g["su"] * 4), v.xy(g["bacino"] - g["su"] * 12)
            for s in (-1, 1):                          # le code del frac
                segmento(tela, (a[0] + s * 5, a[1]), (b[0] + s * 7, b[1] + 3), 5.0, 2.0, R["frac"], f"falda{s}")
            return
        lato = {"left": -1, "right": 1}.get(v.dir, 0)
        a, b = v.xy(g["collo"] - g["su"] * 5 + avanti * 6), v.xy(g["bacino"] + g["su"] * 1 + avanti * 8)
        l = 7.6 if lato == 0 else 5.0
        segmento(tela, a, b, l * 0.8, l * 1.2, R["pancia"], "pancia")
        for t in (0.25, 0.45, 0.65, 0.85):
            q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            segmento(tela, (q[0] - l, q[1]), (q[0] + l, q[1] + 0.8), 0.5, 0.5, None, "pancia", separa=False, colore_fisso=colore("orange_d"))
        n = 9                                          # la catena
        for i in range(n):
            t = i / (n - 1)
            p = g["spalla_l"] * (1 - t) + g["spalla_r"] * t + avanti * 8 - g["su"] * (np.sin(t * np.pi) * 11 - 1)
            segmento(tela, v.xy(p), v.xy(p), 2.0, 2.0, R["oro"], f"maglia{i}")
        p = v.xy((g["spalla_l"] + g["spalla_r"]) / 2 + avanti * 9 - g["su"] * 15)
        x, y = p[0] + (posa.get("dondola") or 0), p[1]
        segmento(tela, (x, y - 5), (x, y + 6), 1.0, 1.0, R["oro"], "chiave")           # la chiave di violino
        for (dx, dy, r) in ((2.4, -4, 1.4), (-1.6, -0.5, 1.5), (2.2, 2.0, 1.7), (-2.0, 3.0, 1.4), (-1.4, 7, 1.5)):
            segmento(tela, (x + dx, y + dy), (x + dx, y + dy), r, r, R["oro"], "chiave", uniti=("chiave",))
    return (v.prof(g["bacino"]) + 3.0 if v.dir != "up" else v.prof(g["bacino"]) + 4.0, 1.4, f)


def _testa(tela, v, g, posa):
    """Il muso lungo pieno di denti (`bocca` 0..1), gli occhialini scuri, il cilindro col nastro rosso (`cappello` via)."""
    c = g["testa"] + g["su"] * 7.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    k = posa.get("bocca") or 0
    t = np.radians(posa.get("muso") or 0)

    def f():
        x, y = v.xy(c)
        if lato:
            Q = lambda a, b: (x + lato * (a * np.cos(t) + b * np.sin(t)), y - a * np.sin(t) + b)
            segmento(tela, Q(2, 5 + 2 * k), Q(27, 6 + 13 * k), 4.6, 2.8, R["pelle"], "mandibola")
            if k > 0.15:
                segmento(tela, Q(4, 3 + k * 2), Q(24, 3 + 8 * k), 3.4 * k + 1, 2.0, R["gola"], "gola")
            for i in range(5):
                segmento(tela, Q(10 + i * 4, 4 + (3 + i * 1.9) * k), Q(10 + i * 4, 1.5 + (3 + i * 1.9) * k), 1.2, 0.4, R["denti"], f"sotto{i}")
            segmento(tela, Q(-3, -2), Q(6, 0), 9.0, 7.4, R["pelle"], "testa", uniti=("collo",))
            segmento(tela, Q(6, 0), Q(29, -1), 6.0, 3.8, R["pelle"], "testa", uniti=("testa",))
            segmento(tela, Q(29, -4), Q(30, -3), 2.8, 2.6, R["scaglie"], "narici")
            for i in range(6):
                segmento(tela, Q(8 + i * 4, 3), Q(8.5 + i * 4, 7), 1.3, 0.4, R["oro"] if i == 4 else R["denti"], f"sopra{i}")
            o = Q(5, -8)
            segmento(tela, o, o, 3.6, 3.4, R["scaglie"], "arcata")
            segmento(tela, Q(7, -6.5), Q(9, -6.5), 3.2, 3.2, None, "lente", colore_fisso=colore("ink"))
            segmento(tela, Q(7, -7.5), Q(8, -8), 0.9, 0.7, None, "lente", separa=False, colore_fisso=colore("yellow" if posa.get("lampo") else "grey_l"))
            segmento(tela, Q(-4, -6), Q(5, -7), 0.7, 0.7, R["oro"], "stanghetta", separa=False)
        elif v.dir == "down":
            segmento(tela, (x, y - 2), (x, y + 1), 10.0, 10.0, R["pelle"], "testa")
            if k > 0.15:
                segmento(tela, (x, y + 12), (x, y + 13 + 6 * k), 7.0, 6.0, R["pelle"], "mandibola")
                segmento(tela, (x, y + 11), (x, y + 12 + 5 * k), 5.0, 4.2, R["gola"], "gola")
                for dx in (-4, 0, 4):
                    segmento(tela, (x + dx, y + 16 + 6 * k), (x + dx, y + 13 + 6 * k), 1.2, 0.4, R["denti"], f"sotto{dx}")
            segmento(tela, (x, y + 3), (x, y + 10), 8.4, 7.4, R["pelle"], "muso")
            for s in (-1, 1):
                segmento(tela, (x + s * 3, y + 6), (x + s * 3, y + 6), 1.6, 1.4, None, "narice", separa=False, colore_fisso=colore("teal_d"))
                segmento(tela, (x + s * 6, y - 7), (x + s * 6, y - 7), 3.6, 3.4, R["scaglie"], f"arcata{s}")
                segmento(tela, (x + s * 5, y - 4), (x + s * 5.6, y - 4), 3.4, 3.2, None, f"lente{s}", colore_fisso=colore("ink"))
                segmento(tela, (x + s * 5 - 1, y - 5.5), (x + s * 5, y - 5.5), 0.9, 0.7, None, f"lente{s}", separa=False, colore_fisso=colore("yellow" if posa.get("lampo") else "grey_l"))
            for i, dx in enumerate((-6.5, -3.4, 0, 3.4, 6.5)):
                segmento(tela, (x + dx, y + 15), (x + dx, y + 19), 1.3, 0.4, R["oro"] if i == 3 else R["denti"], f"sopra{i}")
        else:
            segmento(tela, (x, y - 3), (x, y + 4), 10.0, 10.0, R["pelle"], "testa")
            for i in range(3):
                segmento(tela, (x + (i - 1) * 5, y + 3), (x + (i - 1) * 5, y - 1), 2.4, 0.8, R["scaglie"], f"nuca{i}")
        if not posa.get("scappellato"):
            hx, hy = x - lato * 4 + 3, y - 13
            segmento(tela, (hx - 11, hy + 1), (hx + 11, hy - 1.5), 2.2, 2.2, R["cilindro"], "tesa")
            segmento(tela, (hx, hy - 1), (hx + 2.5, hy - 17), 7.2, 8.0, R["cilindro"], "cilindro", tappi=False)
            segmento(tela, (hx - 6.6, hy - 4), (hx + 7.4, hy - 5.6), 1.8, 1.8, R["nastro"], "cilindro", separa=False)
    return (v.prof(g["testa"]) + (3.0 if v.dir != "up" else 1.0), 3.1, f)


def _tromba(tela, v, g, posa):
    """La tromba da grammofono nella destra (`tromba` gradi di alzata; 0 = giu'): la usa per amplificarsi. Con le note."""
    m = g["mano_r"]
    a = np.radians(posa.get("tromba") if posa.get("tromba") is not None else -50)
    d = np.array([0.15, np.cos(a), np.sin(a)])

    def f():
        p0, p1 = v.xy(m - d * 6), v.xy(m + d * 11)
        segmento(tela, p0, p1, 1.8, 3.0, R["ottone"], "tromba")
        q0, q1 = v.xy(m + d * 10), v.xy(m + d * 20)
        if np.hypot(q1[0] - q0[0], q1[1] - q0[1]) > 3:
            segmento(tela, q0, q1, 3.0, 9.0, R["ottone"], "campana", tappi=False, uniti=("tromba",))
            segmento(tela, v.xy(m + d * 19), v.xy(m + d * 20.5), 6.0, 6.0, None, "campana", separa=False, colore_fisso=colore("brown_dd"))
        else:                                          # puntata verso chi guarda: un fiore d'ottone
            for i in range(8):
                b = i * np.pi / 4
                segmento(tela, q1, (q1[0] + np.cos(b) * 8, q1[1] + np.sin(b) * 8), 3.4, 3.4, R["ottone"], "campana", uniti=("tromba", "campana"))
            segmento(tela, q1, q1, 4.6, 4.6, None, "campana", separa=False, colore_fisso=colore("brown_dd"))
        for i in range(min(3, int(posa.get("note") or 0))):    # le note che escono
            z = v.xy(m + d * (26 + i * 7) + np.array([(i % 2 * 2 - 1) * 5.0, 0, 4.0 * (i % 2)]))
            segmento(tela, z, (z[0] + 1.5, z[1]), 2.4, 2.0, R["luce"], f"nota{i}")
            segmento(tela, (z[0] + 3, z[1]), (z[0] + 3, z[1] - 8), 0.8, 0.8, R["luce"], f"nota{i}", uniti=(f"nota{i}",))
            segmento(tela, (z[0] + 3, z[1] - 8), (z[0] + 7, z[1] - 6), 1.2, 0.8, R["luce"], f"nota{i}", uniti=(f"nota{i}",))
    return (v.prof(m) + (3.0 if v.lato_visibile() == "r" or v.dir == "down" else 0.4), 2.6, f)


def _mani(tela, v, g, posa):
    def f():
        for lato in "lr":
            m = v.xy(g[f"mano_{lato}"])
            segmento(tela, m, m, 4.0, 4.0, R["pelle"], f"mano{lato}")
            for k in (-1, 0, 1):
                segmento(tela, (m[0] + k * 2.4, m[1] + 2), (m[0] + k * 3, m[1] + 6), 1.4, 0.5, R["denti"], f"unghia{lato}{k}", separa=False)
    return (v.prof((g["mano_l"] + g["mano_r"]) / 2) + 0.8, 2.3, f)


def _cilindro_a_terra(tela, v, g, posa):
    k = posa.get("rotola") or 0

    def f():
        if k:
            x, y = v.cx - 26 - 20 * k, v.piedi + 1
            segmento(tela, (x, y - 8), (x + 13, y - 7), 7.4, 7.8, R["cilindro"], "cil", tappi=False)
            segmento(tela, (x, y - 17), (x, y + 1), 2.0, 2.0, R["cilindro"], "cilt")
            segmento(tela, (x + 3, y - 14), (x + 3, y - 1), 1.4, 1.4, R["nastro"], "cil", separa=False)
    return (50, 0, f)


EXTRA = (_coda, _pancia, _mani, _testa, _tromba, _cilindro_a_terra, _mosse.crepe)
_B = dict(piega=6, gamba_l=(12, 10, 24), gamba_r=(-4, 10, 20), braccio_l=(30, 30, 50), braccio_r=(36, 26, 70), arma=(60, 0), tromba=-40)
_CANTA = dict(piega=0, braccio_r=(82, 6, 40), tromba=8, bocca=0.7, muso=6)
_MORDE = dict(piega=34, avanti=6, bocca=0.0, muso=-8, gamba_l=(46, 9, 50), gamba_r=(-34, 10, 12), braccio_l=(-30, 40, 30), braccio_r=(-30, 40, 40), tromba=-80)
ANIM = {
    # non sta mai fermo: batte il tempo con la coda e con la testa
    "idle": _mosse.serie(_B, [dict(coda=c, bob=b, inclina=i, dondola=d, testa_off=(i * 0.3, 0, 0)) for c, b, i, d in ((-30, 0, -3, -1), (-10, -1.5, 0, 0), (20, 0, 3, 1), (34, 0, 4, 1.5), (12, -1.5, 0, 0), (-18, 0, -3, -1))], True),
    # cammina a tempo, un molleggio per passo
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.8, 12, 1.0, 8), [dict(piega=4, bob=-1.8 * abs(np.sin(i * np.pi / 2)), inclina=6 * np.sin(i * np.pi / 4), coda=36 * np.sin(i * np.pi / 4 + 1), braccio_l=(30 + 26 * np.sin(i * np.pi / 4), 26, 50), braccio_r=(36 - 20 * np.sin(i * np.pi / 4), 26, 60), dondola=1.5 * np.sin(i * np.pi / 4)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(piega=-2, bocca=0.4, lampo=True, coda=20), dict(piega=-8, avanti=-3, bocca=0.8, muso=14, lampo=True, coda=30, gamba_l=(20, 10, 34)), dict(piega=-10, avanti=-4, bocca=1.0, muso=18, lampo=True, coda=36, gamba_l=(24, 10, 40)), dict(piega=-10, avanti=-4.5, bocca=1.0, muso=20, lampo=True, coda=38, gamba_l=(26, 10, 42))], False),
    "attack": _mosse.serie(_B, [dict(_MORDE, piega=14, avanti=1, bocca=1.0, muso=8), dict(_MORDE, piega=28, avanti=4, bocca=0.8), dict(_MORDE, bocca=0.0), dict(_MORDE, piega=36, avanti=7), dict(_MORDE, piega=18, avanti=2, gamba_l=(24, 9, 30), gamba_r=(-14, 10, 12)), dict(bocca=0.2)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-10, avanti=-3, bocca=0.9, muso=20, braccio_l=(60, 60, 20), braccio_r=(60, 60, 20), sangue=1.0, coda=40), dict(piega=16, avanti=-5, bocca=0.3, muso=-10, gamba_l=(36, 10, 66), gamba_r=(4, 11, 50), sangue=1.6, coda=-30, tromba=-80), dict(piega=20, avanti=-4, muso=-12, gamba_l=(36, 10, 66), gamba_r=(6, 11, 52), coda=-20, tromba=-80), dict(piega=12, avanti=-1)], False),
    # si toglie il cilindro, si inchina, aspetta: nessuno ride. Cade di lato, e il cilindro rotola via
    "death": _mosse.serie(_B, [dict(piega=-10, bocca=0.9, muso=20, sangue=1.6, braccio_l=(60, 60, 20), braccio_r=(60, 60, 20)), dict(piega=10, muso=-4, sangue=1.0, gamba_l=(24, 10, 50), gamba_r=(4, 10, 40)), dict(piega=4, braccio_l=(150, 14, 60), muso=0), dict(piega=44, scappellato=1, rotola=0.1, muso=-14, braccio_l=(40, 50, 40), braccio_r=(-20, 40, 40)), dict(piega=50, scappellato=1, rotola=0.2, muso=-18, braccio_l=(40, 54, 40), braccio_r=(-24, 40, 40)),
        dict(piega=50, scappellato=1, rotola=0.4, muso=-18, braccio_l=(40, 54, 40), braccio_r=(-24, 40, 40)), dict(piega=30, scappellato=1, rotola=0.7, muso=-10, gamba_l=(70, 11, 104), gamba_r=(20, 11, 106), braccio_l=(20, 20, 40), braccio_r=(20, 20, 40)),
        *[dict(piega=p, scappellato=1, rotola=r, muso=-26, gamba_l=(74, 11, 118), gamba_r=(40, 11, 120), braccio_l=(26, 14, 60), braccio_r=(26, 14, 60), tromba=-90, coda=-40) for p, r in ((46, 0.9), (54, 1.0), (54, 1.0))]], False),
    # quattro battute, un accento per battuta, e al cinque morde
    "strofa": _mosse.serie(_B, [dict(_CANTA, bocca=0.3, coda=30, note=0, lampo=True, piega=4), dict(_CANTA, bocca=0.6, coda=-30, lampo=True, bob=-1.5), dict(_CANTA, bocca=0.9, coda=30, note=1, inclina=8), dict(_CANTA, bocca=0.5, coda=-30, note=2, inclina=-8), dict(_CANTA, bocca=0.9, coda=30, note=3, inclina=8), dict(_CANTA, bocca=0.5, coda=-30, note=4, inclina=-8),
        dict(piega=-10, avanti=-4, bocca=1.0, muso=20, lampo=True, coda=38, gamba_l=(26, 10, 42)), dict(_MORDE, piega=20, avanti=3, bocca=0.9), dict(_MORDE, bocca=0.0), dict(_MORDE, piega=36, avanti=7), dict(piega=14, bocca=0.4)], False),
    # il ritornello: pesta i piedi a tempo e la terra gli risponde a cerchi
    "ritornello": _mosse.serie(_B, [dict(_CANTA, lampo=True, piega=-4, muso=20, bocca=0.5), dict(_CANTA, lampo=True, piega=-8, muso=30, bocca=1.0, braccio_l=(150, 30, 10), tromba=40), *[dict(_CANTA, piega=6, bob=-2.5 * (i % 2 == 0), muso=16, bocca=0.9 if i % 2 == 0 else 0.3, coda=34 * (-1) ** i, inclina=7 * (-1) ** i, note=2 + i % 3, crepe=0.8 if i % 2 == 0 else 0.4,
        gamba_l=(50, 10, 90) if i % 4 == 1 else (12, 10, 24), gamba_r=(50, 10, 90) if i % 4 == 3 else (-4, 10, 20), braccio_l=(110, 40, 40) if i % 2 else (60, 40, 60)) for i in range(10)], dict(piega=10, bocca=0.3)], False),
    # chi gli sta dietro lo scopre: la coda sa il tempo meglio di lui
    "colpo_di_coda": _mosse.serie(_B, [dict(piega=10, coda=40, gira=10, lampo=True), dict(piega=16, coda=80, coda_su=0.6, gira=24, lampo=True, gamba_l=(26, 10, 44), gamba_r=(-10, 11, 34)), dict(piega=18, coda=100, coda_su=1.0, gira=30, lampo=True, gamba_l=(28, 10, 50), gamba_r=(-10, 11, 38)), dict(piega=10, coda=0, coda_su=0.4, gira=-6, bocca=0.8), dict(piega=8, coda=-90, coda_su=0.2, gira=-26, bocca=0.9),
        dict(piega=8, coda=-104, gira=-30, bocca=0.6), dict(piega=8, coda=-50, gira=-14), dict()], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
