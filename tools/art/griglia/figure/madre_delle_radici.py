"""La Madre delle Radici (boss della Valle), a griglia, cella 160: era Ilda Serravento, la levatrice, e adesso e' un albero
che cammina. Corpo di corteccia con ancora addosso il grembiule di lino, braccia di rami nodosi, gambe di radici, una
chioma enorme coi fiori bianchi; il volto e' una maschera di legno chiaro con gli occhi verdi. Da un ramo le pende una
culla vuota. Affonda le mani nel terreno e le radici ti cercano, ti chiude in una culla di rami, canta una ninna nanna di
petali, e quando e' ferita si inginocchia ad annaffiare la terra: se non la fermi si cura. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_madre_delle_radici_<anim>.png (US-1510)
CELLA, PIEDI = 160, 50
CORPO = Umano(anca=22.0, busto=26.0, spalle=13.0, fianchi=6.0, braccio=13.0, avambraccio=12.0,
              coscia=11.0, stinco=11.0, piede=4.0, collo=2.0)
R = {"pelle": Rampa("brown_dd", "brown_d", "brown"), "corteccia": Rampa("brown_dd", "brown_d", "brown"),
     "radici": Rampa("ink", "brown_dd", "brown_d"), "foglie": Rampa("teal_d", "green_d", "green_m"),
     "foglie_l": Rampa("green_d", "green_m", "green"), "fiori": Rampa("grey_l", "white", "white"), "terra": Rampa("brown_dd", "brown_d", "brown"),
     "vive": Rampa("brown_d", "brown", "tan"),
     "maschera": Rampa("brown", "tan", "cream"), "lino": Rampa("tan", "cream", "white"), "acqua": Rampa("blue_d", "blue", "cyan"),
     "latta": Rampa("slate", "grey", "grey_l", riflesso="white"), "cuoio": Rampa("brown_dd", "brown_d", "brown"),
     "sangue": Rampa("teal_d", "green_m", "green"), "luce": Rampa("green_d", "green", "white")}
M = {"K": colore("ink"), "E": colore("green"), "w": colore("white")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=12.0, sciarpa=False, fiale=False, busto="corteccia", braccio="corteccia", avambraccio="corteccia",
         gamba="radici", piede="radici", camicia=None, larghezza=(12.0, 14.0), spessore=2.2, testa_su=10.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="corteccia", elsa="corteccia",
                   metallo="corteccia"))


def _chioma(tela, v, g, posa):
    """La chioma di foglie con i fiori e, davanti, la maschera di legno con gli occhi verdi."""
    c = g["testa"] + g["su"] * 12.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)

    def f():
        x, y = v.xy(c)
        for k, (dx, dy, r) in enumerate(((0, -4, 14), (-10, 2, 9), (10, 2, 9), (-6, -12, 8), (7, -12, 8))):
            segmento(tela, (x + dx, y + dy), (x + dx, y + dy), r, r, R["foglie"], f"chioma{k}")
        rng = np.random.RandomState(5)
        for k in range(14):
            px, py = x + rng.randint(-16, 17), y + rng.randint(-20, 8)
            segmento(tela, (px, py), (px, py), 1.4, 1.4, R["foglie_l"] if k % 3 else R["fiori"], f"foglia{k}",
                     separa=False)
        if v.dir != "up" and posa.get("cade", 0) > -45:
            mx = x + lato * 4
            segmento(tela, (mx, y + 4), (mx, y + 8), 6.0, 5.0, R["maschera"], "maschera")
            mo = M if not posa.get("lampo") else {**M, "E": colore("white")}
            occhi = (-3, 2) if lato == 0 else ((-3,) if lato < 0 else (2,))
            for ox in occhi:
                griglia(tela, ["KK", "EE"], mo, int(round(mx + ox)), int(round(y + 3)), "occhi", separa=False)
            griglia(tela, ["K.K.K"], M, int(round(mx - 2)), int(round(y + 9)), "bocca", separa=False)
    return (v.prof(g["testa"]) + 1.2, 3, f)


def _radici(tela, v, g, posa):
    """Radici che si aprono a terra dai piedi, a raggiera."""
    def f():
        for lato in "lr" if abs(posa.get("cade", 0)) < 45 else "":
            x, y = v.xy(g[f"caviglia_{lato}"] * np.array([1, 1, 0]))
            for k, (dx, dy) in enumerate(((-7, 2), (-3, 4), (3, 4), (7, 2))):
                segmento(tela, (x, y), (x + dx, y + dy), 1.6, 0.5, R["radici"], f"radice{lato}{k}")
    return (-50, -5, f)


PUNTE = ((0, 38, 44, 4), (-17, 32, 30, -6), (17, 33, 34, 6), (-9, 50, 34, -4), (11, 53, 27, 5))


def _suolo(tela, v, g, posa):
    """Dove usciranno le radici la terra si gonfia e si spacca (`suolo` 0..1): si vede prima del colpo."""
    k = posa.get("suolo") or 0

    def f():
        for i, (x, y, _, _) in enumerate(PUNTE if k else ()):
            q = v.xy(np.array([x, y, 0.0]))
            segmento(tela, (q[0] - 4.6 * k, q[1]), (q[0] + 4.6 * k, q[1]), 2.8 * k, 2.8 * k, R["terra"], f"terra{i}")
            segmento(tela, (q[0] - 2.0 * k, q[1]), (q[0] + 2.0 * k, q[1] + 0.5), 0.8, 0.8, None, f"terra{i}", separa=False,
                     colore_fisso=colore("ink"))
    return (-55, -7, f)


def _spine(tela, v, g, posa):
    """Le radici che bucano il terreno davanti a lei (`radici` 0..1): grosse, storte, a punta."""
    k = posa.get("radici") or 0

    def f():
        for i, (x, y, alta, curva) in sorted(enumerate(PUNTE if k else ()), key=lambda e: v.prof(np.array(e[1][:2] + (0,), float))):
            a = np.array([x, y, 0.0])
            m = a + np.array([curva * 0.8, 1.0, alta * 0.55 * k])
            z = a + np.array([-curva * 0.2, 4.0, alta * k])
            segmento(tela, v.xy(a), v.xy(m), 4.6, 3.4, R["vive"], f"spina{i}")
            segmento(tela, v.xy(m), v.xy(z), 3.4, 0.5, R["vive"], f"spina{i}", uniti=(f"spina{i}",))
            if k > 0.5:                               # un rametto verde a meta'
                q = v.xy(m)
                segmento(tela, q, (q[0] + (3.5 if curva > 0 else -3.5), q[1] - 2.5), 1.3, 0.7, R["foglie_l"], f"spina{i}",
                         uniti=(f"spina{i}",))
    return (v.prof(np.array([0, 34.0, 0])) if v.dir != "up" else -40, 4, f)


def _foglie(tela, v, g, posa):
    """Le foglie che cadono piano dalla chioma (`foglie`: a che punto della caduta, in ciclo ogni 1; -1: nessuna)."""
    fase = posa.get("foglie") or 0

    def f():
        for i in range(5 if fase >= 0 else 0):       # -1: sono tutte a terra
            t = (fase + i * 0.2) % 1.0
            x = (-26, 24, -18, 30, 8)[i] + np.sin(t * 9 + i) * 3
            q = (v.cx + x, v.piedi - 66 * (1 - t) - 1)
            segmento(tela, q, (q[0] + 1.6 * np.cos(t * 12), q[1] + 1.0 * np.sin(t * 12)), 1.2, 0.8,
                     R["foglie_l"] if i % 3 else R["fiori"], f"cade{i}", separa=False)
    return (90, 5, f)


def _grembiule(tela, v, g, posa):
    """Il grembiule di lino della levatrice, ancora legato in vita, con la tasca e una macchia di linfa."""
    avanti = np.cross(g["su"], g["destra"])
    a, b = g["collo"] - g["su"] * 7 + avanti * 6, g["bacino"] - g["su"] * 9 + avanti * 7

    def f():
        if v.dir == "up":                             # da dietro solo i lacci annodati
            x, y = v.xy(g["bacino"] + g["su"] * 5 - avanti * 9)
            segmento(tela, (x - 11, y), (x + 11, y), 1.0, 1.0, R["lino"], "laccio")
            for dx in (-3, 3):
                segmento(tela, (x, y), (x + dx, y + 7), 1.1, 0.7, R["lino"], "laccio", uniti=("laccio",))
            return
        k = 7.0 if v.dir == "down" else 3.6
        segmento(tela, v.xy(a), v.xy(b), k * 0.8, k, R["lino"], "grembiule", tappi=False, piatto=0.6)
        x, y = v.xy(b)
        if v.dir == "down":
            segmento(tela, (x - 3, y - 8), (x + 3, y - 8), 2.4, 2.4, None, "grembiule", tappi=False, separa=False, colore_fisso=colore("tan"))
            segmento(tela, (x + 3, y - 15), (x + 4, y - 13), 1.6, 1.0, None, "grembiule", separa=False, colore_fisso=colore("green_m"))
    return (v.prof(g["bacino"]) + 3.0, 1.3, f)


def _culla(tela, v, g, posa):
    """La culla vuota che le pende da un ramo della chioma: dondola (`dondola`, in gradi)."""
    ramo = g["testa"] + g["destra"] * 17 + g["su"] * 12
    a = np.radians(posa.get("dondola") or 0)

    def f():
        if abs(posa.get("cade", 0)) > 45:
            return
        x, y = v.xy(ramo)
        cx, cy = x + np.sin(a) * 20, y + np.cos(a) * 20
        for dx in (-6, 6):
            segmento(tela, (x, y), (cx + dx, cy - 1), 0.6, 0.6, R["cuoio"], "corda")
        segmento(tela, (cx - 6, cy + 1), (cx + 6, cy + 1), 3.2, 3.2, R["vive"], "culla")
        segmento(tela, (cx - 5, cy - 1), (cx + 5, cy - 1), 1.4, 1.4, R["lino"], "culla", separa=False)
        segmento(tela, (cx - 7, cy + 4.6), (cx + 7, cy + 4.6), 0.9, 0.9, R["corteccia"], "culla", uniti=("culla",))
    return (v.prof(ramo) + 14.0, 4, f)


def _annaffiatoio(tela, v, g, posa):
    """L'annaffiatoio di latta (`acqua` 1: in mano; oltre: quanto si e' inclinato e versa) e la pozza che beve la terra."""
    k = posa.get("acqua") or 0
    avanti = np.array([0, 1.0, 0])
    m = g["mano_r"]
    giu = np.radians(max(k - 1, 0) * 42)
    d = avanti * np.cos(giu) - np.array([0, 0, 1.0]) * np.sin(giu)

    def f():
        if not k:
            return
        c = m - np.array([0, 0, 5.0])
        segmento(tela, v.xy(c - d * 4), v.xy(c + d * 4), 5.4, 5.0, R["latta"], "latta", tappi=False)
        segmento(tela, v.xy(c + d * 4), v.xy(c + d * 14 + np.array([0, 0, 5.0])), 1.5, 1.2, R["latta"], "latta", uniti=("latta",))
        bocca = c + d * 14 + np.array([0, 0, 5.0])
        segmento(tela, v.xy(bocca), v.xy(bocca), 2.6, 2.6, R["latta"], "latta", uniti=("latta",))
        segmento(tela, v.xy(m), v.xy(c - d * 4), 0.9, 0.9, R["latta"], "latta", uniti=("latta",))
        if k > 1.3:
            terra = np.array([bocca[0], bocca[1] + 7, 0.0])
            q = v.xy(terra)
            segmento(tela, (q[0] - 8 * (k - 1), q[1]), (q[0] + 8 * (k - 1), q[1]), 3.0, 3.0, R["acqua"], "pozza")
            for i in range(5):
                t = (i * 0.2 + (posa.get("foglie") or 0) * 3) % 1.0
                p = bocca * (1 - t) + terra * t + np.array([(i % 3 - 1) * 2.0, 0, 6 * t * (1 - t)])
                segmento(tela, v.xy(p), v.xy(p), 1.3, 1.3, R["acqua"], f"goccia{i}", separa=False)
    return (v.prof(m) + 3.0, 4.2, f)


EXTRA = (_chioma, _radici, _suolo, _spine, _foglie, _grembiule, _culla, _annaffiatoio)
_B = dict(piega=6, gamba_l=(4, 9, 6), gamba_r=(-4, 9, 6), braccio_l=(16, 26, 24), braccio_r=(16, 26, 24))
_CIELO, _SCAVA = _mosse._CIELO, _mosse._SCAVA
_INGIN = dict(piega=40, gamba_l=(78, 12, 92), gamba_r=(8, 12, 96), braccio_l=(66, 16, 0), braccio_r=(66, 16, 0))
_CANTA = dict(piega=4, braccio_l=(62, -14, 60), braccio_r=(62, -14, 60))          # le braccia a culla davanti al petto
_VERSA = dict(piega=30, gamba_l=(76, 12, 90), gamba_r=(8, 12, 96), braccio_r=(70, 10, 30), braccio_l=(30, 20, 40))


def _con(chiavi, **f):
    """Le pose comuni con la culla che dondola a ogni fotogramma."""
    return {**chiavi, "chiavi": [(t, {**p, **{k: h(i) for k, h in f.items()}}) for i, (t, p) in enumerate(chiavi["chiavi"])]}


ANIM = {
    "idle": _con(_mosse.MADRE["idle"], dondola=lambda i: (0, 12, 18, 0, -12, -18)[i]),
    "walk": _con(_mosse.MADRE["walk"], dondola=lambda i: 22 * np.sin(i * np.pi / 4)),
    **{k: _con(_mosse.MADRE[k], dondola=lambda i: (0, 20, -14, 8, -4, 0, 0, 0, 0, 0)[i]) for k in ("anticipo", "attack", "stagger", "death")},
    # si inginocchia e infila le mani nella terra: le radici partono da li' e ti cercano, quattro volte
    "radici_in_cerca": _mosse.serie(_B, [
        dict(piega=16, braccio_l=(50, 20, 20), braccio_r=(50, 20, 20), lampo=True, foglie=0.1, dondola=8),
        dict(_CIELO, foglie=0.2, lampo=True, dondola=-10), dict(_INGIN, piega=30, lampo=True, foglie=0.3, dondola=14, sassi=0.3),
        dict(_INGIN, lampo=True, foglie=0.4, dondola=18, avanti=1), dict(_INGIN, piega=44, foglie=0.5, dondola=-8, avanti=2),
        dict(_INGIN, piega=40, inclina=5, foglie=0.6, dondola=12, avanti=2), dict(_INGIN, piega=44, inclina=-5, foglie=0.7, dondola=-14, avanti=2),
        dict(_INGIN, piega=40, inclina=5, foglie=0.8, dondola=12, avanti=2), dict(_INGIN, piega=44, inclina=-5, foglie=0.9, dondola=-14, avanti=2),
        dict(_INGIN, piega=36, foglie=0.95, dondola=6, avanti=1), dict(piega=18, foglie=0.0, dondola=0)], False),
    # intreccia le dita di rami e le stringe: attorno a te cresce una culla che si chiude
    "culla": _mosse.serie(_B, [
        dict(braccio_l=(70, 60, 10), braccio_r=(70, 60, 10), lampo=True, foglie=0.1, dondola=10), dict(braccio_l=(86, 72, 6), braccio_r=(86, 72, 6), piega=2, lampo=True, foglie=0.2, dondola=16),
        dict(braccio_l=(92, 78, 4), braccio_r=(92, 78, 4), piega=0, lampo=True, foglie=0.3, dondola=20), dict(braccio_l=(90, 56, 10), braccio_r=(90, 56, 10), piega=8, foglie=0.4, dondola=4),
        dict(braccio_l=(88, 34, 24), braccio_r=(88, 34, 24), piega=12, foglie=0.5, dondola=-10), dict(braccio_l=(84, 12, 40), braccio_r=(84, 12, 40), piega=16, foglie=0.6, dondola=-16),
        dict(braccio_l=(76, -10, 60), braccio_r=(76, -10, 60), piega=20, foglie=0.7, dondola=-6), dict(braccio_l=(70, -18, 72), braccio_r=(70, -18, 72), piega=24, foglie=0.8, dondola=8),
        dict(braccio_l=(70, -18, 72), braccio_r=(70, -18, 72), piega=22, foglie=0.9, dondola=10), dict(foglie=0.0, dondola=0)], False),
    # culla le braccia vuote e canta: a ogni strofa un cerchio di petali
    "ninna_nanna": _mosse.serie(_B, [
        dict(_CANTA, inclina=0, lampo=True, foglie=0.05, dondola=0), dict(_CANTA, inclina=8, lampo=True, foglie=0.15, dondola=18, testa_off=(1, 0, -0.5)),
        dict(_CANTA, inclina=0, lampo=True, foglie=0.25, dondola=0), dict(_CANTA, inclina=-8, lampo=True, foglie=0.35, dondola=-18, testa_off=(-1, 0, -0.5)),
        dict(_CANTA, inclina=8, foglie=0.45, dondola=20, testa_off=(1, 0, 1)), dict(_CANTA, inclina=0, foglie=0.5, dondola=0),
        dict(_CANTA, inclina=-8, foglie=0.6, dondola=-20, testa_off=(-1, 0, 1)), dict(_CANTA, inclina=0, foglie=0.7, dondola=0),
        dict(_CANTA, inclina=8, foglie=0.8, dondola=20, testa_off=(1, 0, 1)), dict(_CANTA, inclina=0, foglie=0.9, dondola=0), dict(foglie=0.0)], False),
    # in ginocchio annaffia la terra: suo figlio e' li' sotto
    "annaffiare": _mosse.serie(_B, [
        dict(piega=14, acqua=1, braccio_r=(40, 20, 40), foglie=0.0, dondola=6), dict(_VERSA, acqua=1.0, piega=24, foglie=0.1, dondola=10),
        dict(_VERSA, acqua=1.5, foglie=0.2, dondola=4), dict(_VERSA, acqua=1.9, foglie=0.3, testa_off=(0, 1, -1), dondola=0), dict(_VERSA, acqua=2.0, foglie=0.4, testa_off=(0, 1, -1), suolo=0.3),
        dict(_VERSA, acqua=1.9, foglie=0.5, testa_off=(0, 1, -1), suolo=0.5), dict(_VERSA, acqua=2.0, foglie=0.6, testa_off=(0, 1, -1), suolo=0.7),
        dict(_VERSA, acqua=1.9, foglie=0.7, testa_off=(0, 1, -1), suolo=0.9), dict(_VERSA, acqua=1.4, foglie=0.8, suolo=1.0), dict(_VERSA, acqua=1.0, piega=22, foglie=0.9, suolo=0.6),
        dict(piega=12, acqua=1, braccio_r=(40, 20, 40), foglie=0.0)], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
