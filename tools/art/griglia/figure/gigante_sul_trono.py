"""Il Gigante sul Trono (boss della vetta delle Marche), a griglia, cella 192: era Ostro, lo scudiero che portava lo scudo al
Gigante. Il Gigante gli disse: tienimi il posto. Il trono era troppo grande, e lui, per non sfigurare, crebbe: pelle di
bronzo spaccata come roccia, barba di muschio, la tunica rossa da scudiero ormai a brandelli, il suo elmetto di allora
ancora in cima alla testa, minuscolo, e le spade dei ladri piantate nella schiena. Al braccio lo scudo del Gigante, col
sole a meta'. Combatte seduto, perche' il posto e' occupato: sfila le spade e te le tira, ti schiaccia a manate. Solo
quando sta per perdere si alza, e il trono resta vuoto dietro di lui: ogni passo spacca la terra a stella, lo scudo vola e
torna, e il sole basso gira attorno a lui come su una meridiana. Quando cade, torna a sedersi. Pose sue.
"""
import sys

import numpy as np

from . import _mosse, personaggio as P
from ..corpo import Umano
from ..pixel import Rampa, colore, griglia, segmento

NEL_GIOCO = True             # boss_gigante_sul_trono_<anim>.png (US-1513)
CELLA, PIEDI = 192, 50
CORPO = Umano(anca=42.0, busto=45.0, spalle=23.0, fianchi=11.0, braccio=24.0, avambraccio=23.0,
              coscia=21.0, stinco=21.0, piede=9.0, collo=3.0)
R = {"pelle": Rampa("brown_d", "brown", "tan"), "stoffa": Rampa("brown_dd", "red_d", "rust"),
     "muschio": Rampa("teal_d", "green_d", "green_m"), "pietra": Rampa("navy", "slate_d", "slate"),
     "pietra_l": Rampa("slate_d", "slate", "grey"), "lama": Rampa("slate", "grey", "grey_l", riflesso="white"),
     "ottone": Rampa("orange_d", "amber", "yellow"), "cuoio": Rampa("ink", "brown_dd", "brown_d"), "sole": Rampa("rust", "orange", "amber"),
     "elmo": Rampa("slate_d", "slate", "grey_l", riflesso="white"), "sangue": Rampa("red_d", "orange", "amber"), "luce": Rampa("orange", "yellow", "white")}
M = {"K": colore("ink"), "E": colore("yellow"), "w": colore("white")}
TESTA = {"down": ["."], "up": ["."], "left": ["."]}
DOLORE = TESTA
S = dict(P.S, falde=26.0, sciarpa=False, fiale=False, busto="stoffa", braccio="pelle", avambraccio="pelle",
         gamba="pelle", piede="cuoio", camicia=None, larghezza=(21.0, 24.0), spessore=4.3, testa_su=14.0,
         arma=dict(manico=0.5, guardia=0, lama=0, spessa=(1, 1), punta=0, rampa="pelle", elsa="cuoio", metallo="lama"))


def spada(tela, a, b, nome, r=2.2):
    """Una spada di ladro da a (pomo) a b (punta): ognuna arrugginita a modo suo."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / max(np.linalg.norm(b - a), 1e-6)
    n = np.array([-d[1], d[0]])
    g = a + d * 9
    segmento(tela, tuple(a), tuple(g), 1.5, 1.5, R["cuoio"], nome)
    segmento(tela, tuple(a), tuple(a), 2.2, 2.2, R["ottone"], nome, uniti=(nome,))
    segmento(tela, tuple(g), tuple(b), r, 0.6, R["lama"], nome, uniti=(nome,))
    segmento(tela, tuple(g - n * 5.5), tuple(g + n * 5.5), 1.5, 1.5, R["ottone"], nome, uniti=(nome,))


def trono(tela, x, y, parte="tutto"):
    """Il trono del Gigante visto di faccia (x centro, y piedi): schienale a due guglie col sole a meta', braccioli, gradino e
    le spade dei ladri piantate attorno. `parte`: "dietro" (schienale e sedile) o "davanti" (braccioli e spade)."""
    if parte in ("tutto", "dietro"):
        for s in (-1, 1):                              # le guglie
            segmento(tela, (x + s * 33, y - 14), (x + s * 33, y - 122), 8.0, 7.0, R["pietra"], f"guglia{s}", tappi=False)
            segmento(tela, (x + s * 33, y - 122), (x + s * 33, y - 140), 7.0, 0.8, R["pietra_l"], f"guglia{s}", uniti=(f"guglia{s}",))
            for q in (40, 66, 92, 116):
                segmento(tela, (x + s * 33 - 7, y - q), (x + s * 33 + 7, y - q), 0.6, 0.6, None, f"guglia{s}", separa=False, colore_fisso=colore("ink"))
        segmento(tela, (x, y - 14), (x, y - 118), 27.0, 27.0, R["pietra"], "schienale", tappi=False, piatto=0.7)
        for k, yy in enumerate((30, 50, 70, 90)):      # i conci
            segmento(tela, (x - 26, y - yy), (x + 26, y - yy), 0.5, 0.5, None, "schienale", separa=False, colore_fisso=colore("ink"))
            for dx in ((-14, 12) if k % 2 else (-3, 20)):
                segmento(tela, (x + dx, y - yy), (x + dx, y - yy - 20), 0.5, 0.5, None, "schienale", separa=False, colore_fisso=colore("ink"))
        segmento(tela, (x - 27, y - 119), (x + 27, y - 119), 3.0, 3.0, R["pietra_l"], "cornice")
        for i in range(7):                             # il sole a meta'
            a = np.pi * i / 6
            segmento(tela, (x + np.cos(a) * 13, y - 122 - np.sin(a) * 11), (x + np.cos(a) * 22, y - 122 - np.sin(a) * 19), 2.2, 0.8, R["sole"], f"raggio{i}")
        segmento(tela, (x, y - 122), (x, y - 122), 11.0, 11.0, R["sole"], "sole")
        segmento(tela, (x - 28, y - 116), (x + 28, y - 116), 4.0, 4.0, R["pietra_l"], "cornice2")
        segmento(tela, (x - 30, y - 26), (x + 30, y - 26), 9.0, 9.0, R["pietra_l"], "sedile", tappi=False)
        segmento(tela, (x - 42, y - 5), (x + 42, y - 5), 7.0, 7.0, R["pietra"], "gradino", tappi=False)
    if parte in ("tutto", "davanti"):
        for s in (-1, 1):
            segmento(tela, (x + s * 38, y - 8), (x + s * 38, y - 44), 7.0, 7.0, R["pietra"], f"bracciolo{s}", tappi=False)
            segmento(tela, (x + s * 38, y - 46), (x + s * 38, y - 46), 8.4, 6.0, R["pietra_l"], f"pomo{s}")


def spade_a_terra(tela, x, y, quante=5):
    for i, (dx, dy, st, h) in enumerate(((52, 2, 4, 34), (-54, 1, -5, 36), (62, 8, 9, 30), (-63, 9, -2, 28), (47, 11, -4, 26))[:quante]):
        spada(tela, (x + dx + st, y + dy - h), (x + dx, y + dy), f"ladro{i}")


def _dietro(tela, v, g, posa):
    def f():
        if posa.get("seduto"):
            trono(tela, v.cx, v.piedi, "dietro")
            spade_a_terra(tela, v.cx, v.piedi, 5 - int(posa.get("prese") or 0))
    return (-90, -9, f)


def _davanti(tela, v, g, posa):
    def f():
        if posa.get("seduto"):
            trono(tela, v.cx, v.piedi, "davanti")
    return (v.prof(g["bacino"]) + 1.0, 1.4, f)


def _testa(tela, v, g, posa):
    """Il testone: fronte bassa, occhi gialli piccoli e tristi, nasone, barba di muschio; in cima l'elmetto da scudiero."""
    c = g["testa"] + g["su"] * 12.0
    lato = {"left": -1, "right": 1}.get(v.dir, 0)
    apre = posa.get("urla") or 0

    def f():
        x, y = v.xy(c)
        segmento(tela, (x, y - 3), (x + lato, y + 5), 13.0, 12.0, R["pelle"], "testa")
        if v.dir != "up":
            mx = x + lato * 6
            for ox in ((-5, 5) if lato == 0 else (lato * 2,)):
                segmento(tela, (mx + ox - 3, y - 3 + (0.8 if ox < 0 else -0.8) * (lato == 0)), (mx + ox + 3, y - 3 - (0.8 if ox < 0 else -0.8) * (lato == 0)), 1.5, 1.5, R["muschio"], "ciglia", separa=False)
                segmento(tela, (mx + ox - 1, y + 0.5), (mx + ox + 1, y + 0.5), 1.5, 1.5, None, "testa", separa=False, colore_fisso=colore("ink"))
                segmento(tela, (mx + ox, y + 0.5), (mx + ox + 0.6, y + 0.5), 0.9 + 0.7 * bool(posa.get("lampo")), 0.9, None, "testa", separa=False,
                         colore_fisso=colore("white" if posa.get("lampo") else "yellow"))
            segmento(tela, (mx + lato * 4, y + 2), (mx + lato * 5, y + 5), 2.4, 3.2, R["pelle"], "naso")
            for k in range(7 if lato == 0 else 5):     # la barba a ciocche
                dx = (k - 3) * 3.6 if lato == 0 else (k - 1.5) * 3.4 * lato
                l = 14 - abs(k - 3) * 2.4 if lato == 0 else 13 - k * 1.6
                segmento(tela, (x + dx + lato * 2, y + 9), (x + dx * 1.15 + lato * 3, y + 9 + l + apre * 3), 3.6, 1.3, R["muschio"], f"barba{k}", uniti=tuple(f"barba{j}" for j in range(k)))
            if apre:
                segmento(tela, (mx, y + 9), (mx, y + 10 + 3 * apre), 4.0, 3.2, None, "bocca", separa=False, colore_fisso=colore("ink"))
            else:
                segmento(tela, (mx - 3, y + 8.6), (mx + 3, y + 8.6), 0.8, 0.8, None, "bocca", separa=False, colore_fisso=colore("brown_dd"))
        else:
            for k in range(5):
                segmento(tela, (x + (k - 2) * 4, y + 2), (x + (k - 2) * 4.6, y + 13), 3.4, 1.4, R["muschio"], f"capelli{k}")
        for s in ((-1, 1) if lato == 0 else (-lato * 0.3,)):    # le orecchie
            segmento(tela, (x + s * 13, y + 1), (x + s * 14, y + 4), 2.8, 2.0, R["pelle"], f"orecchio{s}")
        ex, ey = x - lato * 2 + 3, y - 14                # l'elmetto minuscolo, storto, col laccio che non chiude
        segmento(tela, (ex, ey + 1), (ex, ey + 1), 5.4, 5.4, R["elmo"], "elmetto")
        segmento(tela, (ex - 6, ey + 4), (ex + 6, ey + 3), 1.4, 1.4, R["elmo"], "elmetto", uniti=("elmetto",))
        segmento(tela, (ex, ey - 4), (ex + 1, ey - 9), 1.6, 0.8, R["stoffa"], "pennacchio")
    return (v.prof(g["testa"]) + 1.4, 3.1, f)


def _tunica(tela, v, g, posa):
    """La tunica rossa strappata che gli copre a malapena il petto, la cinghia con la fibbia piccola, le spade nella schiena."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        a, b = v.xy(g["collo"] - g["su"] * 5), v.xy(g["bacino"] + g["su"] * 12)
        l = 20.5 if v.dir in ("down", "up") else 15.5
        if v.dir in ("left", "right"):              # il petto tondo davanti
            k = -1 if v.dir == "left" else 1
            q = v.xy(g["collo"] - g["su"] * 15)
            segmento(tela, (q[0] + k * 5, q[1]), (q[0] + k * 6, q[1] + 10), 13.0, 12.0, R["stoffa"], "tunica")
        segmento(tela, a, b, l, l * 0.94, R["stoffa"], "tunica", tappi=False, piatto=0.35)
        for i in range(6):                             # l'orlo strappato
            dx = (i - 2.5) * l * 0.36
            segmento(tela, (b[0] + dx, b[1] - 1), (b[0] + dx * 1.05, b[1] + (9, 4, 12, 6, 10, 3)[i]), l * 0.2, 0.8, R["stoffa"], "tunica", uniti=("tunica",))
        if v.dir != "up":
            c, d = v.xy(g["spalla_r"] + g["su"] * 2 + avanti * 6), v.xy(g["bacino"] - g["destra"] * 14 + g["su"] * 10 + avanti * 8)
            segmento(tela, c, d, 2.4, 2.4, R["cuoio"], "cinghia")
            q = ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2)
            segmento(tela, q, q, 3.4, 3.4, R["ottone"], "fibbia")
            segmento(tela, q, q, 1.4, 1.4, None, "fibbia", separa=False, colore_fisso=colore("ink"))
            for k, (dx, dy, ex, ey) in enumerate(((-9, 24, -4, 31), (8, 28, 13, 24), (3, 33, 1, 38))):   # crepe nella pelle della pancia
                segmento(tela, (a[0] + dx, a[1] + dy + 6), (a[0] + ex, a[1] + ey + 6), 0.6, 0.6, None, "crepa", separa=False, colore_fisso=colore("brown_dd"))
    return (v.prof(g["bacino"]) + 0.6, 1.2, f)


def _conficcate(tela, v, g, posa):
    """Tre spade di ladri che gli sono rimaste nella schiena."""
    avanti = np.cross(g["su"], g["destra"])

    def f():
        for i, (dx, dz, st) in enumerate(((-12, -6, -8), (9, -10, 6), (1, -22, 2))):
            b = g["spalle_c"] + g["destra"] * dx + g["su"] * dz - avanti * 11
            a = b - avanti * 17 + g["su"] * (13 + i * 3) + g["destra"] * st
            p0, p1 = np.array(v.xy(a)), np.array(v.xy(b))
            spada(tela, p0, p1, f"schiena{i}", 1.8)
    return (v.prof(g["spalle_c"] - avanti * 16) - (3.0 if v.dir != "up" else -2.0), 1.7, f)


def _mani(tela, v, g, posa):
    """I pugni grossi, o la mano aperta a dita larghe (`aperta` 1)."""
    out = []
    for lato in "lr":
        ap = posa.get("aperta") if lato == "r" else posa.get("aperta_sx")
        m, gm = np.array(v.xy(g[f"mano_{lato}"])), np.array(v.xy(g[f"gomito_{lato}"]))
        d = (m - gm) / max(np.linalg.norm(m - gm), 1e-6)

        def f(lato=lato, ap=ap, m=m, d=d):
            segmento(tela, tuple(m), tuple(m + d * 3), 8.2, 7.8, R["pelle"], f"braccio_{lato}", uniti=(f"braccio_{lato}",))
            n = np.array([-d[1], d[0]])
            for k in range(4):
                q = m + d * 5 + n * (k - 1.5) * 4.0
                z = q + d * (10 if ap else 3.2) + n * (k - 1.5) * (1.6 if ap else 0)
                segmento(tela, tuple(q), tuple(z), 2.5, 2.1, R["pelle"], f"dito_{lato}{k}")
        dp = v.prof(g[f"gomito_{lato}"]) * 0.5 + v.prof(g[f"mano_{lato}"]) * 0.5
        out.append((dp + (2.6 if v.lato_visibile() == lato else 0) + 0.3, 2.05, f))
    return out


def _mano_l(tela, v, g, posa):
    return _mani(tela, v, g, posa)[0]


def _mano_r(tela, v, g, posa):
    return _mani(tela, v, g, posa)[1]


def disco(tela, x, y, r, schiaccia=1.0, nome="scudo", giro=0.0):
    """Lo scudo del Gigante di faccia: bordo di ferro, campo scuro, il sole a meta' e i raggi."""
    k = schiaccia
    if k < 0.35:                                       # di taglio
        segmento(tela, (x, y - r), (x, y + r), 3.4, 3.4, R["elmo"], nome)
        segmento(tela, (x + 2.5, y - r * 0.4), (x + 2.5, y + r * 0.4), 2.4, 2.4, R["ottone"], nome, uniti=(nome,))
        return
    for i in range(2):
        l = (r, r - 4)[i]
        ramp = (R["elmo"], R["pietra"])[i]
        q = l * (1 - k)
        segmento(tela, (x, y - q), (x, y + q), l * k, l * k, ramp, nome, separa=i == 0)
    c, s = np.cos(giro), np.sin(giro)
    P2 = lambda a, b: (x + (a * c - b * s) * k, y + a * s + b * c)
    segmento(tela, P2(0, 1), P2(0, 1), r * 0.36 * k, r * 0.36 * k, R["sole"], nome, separa=False)
    segmento(tela, P2(-r * 0.62, r * 0.12), P2(r * 0.62, r * 0.12), 1.6, 1.6, R["ottone"], nome, separa=False)
    for i in range(5):
        a = np.pi * (i + 0.5) / 5
        segmento(tela, P2(np.cos(a) * r * 0.46, -np.sin(a) * r * 0.46), P2(np.cos(a) * r * 0.7, -np.sin(a) * r * 0.7), 1.4, 0.7, R["ottone"], nome, separa=False)


def _scudo(tela, v, g, posa):
    """Lo scudo al braccio sinistro (`lanciato`: non c'e'; `alto`: davanti al sole, in mano alzato)."""
    if posa.get("lanciato"):
        return (0, 0, lambda: None)
    dx, dy, dz = posa.get("scudo") or (-4, 9, 0)
    p = (g["mano_l"] * 0.7 + g["gomito_l"] * 0.3) + np.array([dx, dy, dz], float)

    def f():
        x, y = v.xy(p)
        disco(tela, x, y, 21.0, 0.95 if v.dir in ("down", "up") else (posa.get("di_faccia") or 0.3), giro=np.radians(posa.get("giro") or 0))
        if posa.get("raggi"):
            for i in range(9):
                a = i * 2 * np.pi / 9 + 0.3
                segmento(tela, (x + np.cos(a) * 25, y + np.sin(a) * 25), (x + np.cos(a) * (28 + 6 * posa["raggi"]), y + np.sin(a) * (28 + 6 * posa["raggi"])), 2.0, 0.6, R["luce"], f"sole{i}")
    return (v.prof(p) + (3.4 if v.dir != "up" else -0.4), 3.4, f)


def _in_mano(tela, v, g, posa):
    """La spada di ladro sfilata da terra, piccola come un coltello nella sua mano (`spada`: gradi di inclinazione)."""
    k = posa.get("spada")

    def f():
        if not k:
            return
        m = np.array(v.xy(g["mano_r"]))
        a = np.radians(k)
        d = np.array([np.cos(a), -np.sin(a)])
        for i in range(int(posa.get("quante") or 1)):
            t = np.radians((i - ((posa.get("quante") or 1) - 1) / 2) * 16)
            e = np.array([d[0] * np.cos(t) - d[1] * np.sin(t), d[0] * np.sin(t) + d[1] * np.cos(t)])
            spada(tela, m - e * 9, m + e * 34, f"mano{i}")
    return (v.prof(g["mano_r"]) + 2.0, 1.95, f)


def _terra(tela, v, g, posa):
    return _mosse.crepe(tela, v, g, posa, dove=(posa.get("crepa_x") or 0.0, 24.0), s=2.4)


def _zolle(tela, v, g, posa):
    return _mosse.sassi(tela, v, g, posa, dove=(posa.get("crepa_x") or 0.0, 24.0), s=2.2)


EXTRA = (_dietro, _tunica, _davanti, _conficcate, _testa, _mano_l, _mano_r, _scudo, _in_mano, _terra, _zolle)
# in piedi
_B = dict(piega=10, gamba_l=(6, 9, 10), gamba_r=(-6, 9, 10), braccio_l=(30, 22, 44), braccio_r=(14, 22, 26), arma=(60, 0))
_SU = dict(piega=2, braccio_r=(160, 20, 16), gamba_l=(18, 10, 24), gamba_r=(-12, 10, 14))
_GIU = dict(piega=40, braccio_r=(74, 4, 6), avanti=6, gamba_l=(44, 10, 58), gamba_r=(-26, 11, 14))
# seduto: le cosce in avanti, i piedi a terra, lo scudo appoggiato al ginocchio
_T = dict(seduto=1, piega=4, avanti=2, gamba_l=(86, 20, 88), gamba_r=(86, 20, 88), braccio_l=(24, 24, 60), braccio_r=(20, 30, 62), scudo=(-6, 10, -8), arma=(60, 0), volo=6)
_Q = dict(_T, piega=16)
ANIM = {
    "idle": _mosse.serie(_B, [dict(respiro=r, braccio_r=(14 + r * 2, 22, 26), testa_off=(o, 0, 0)) for r, o in ((0, 0), (0.8, 0.6), (1.6, 1), (2.0, 0.6), (1.2, 0), (0.4, -0.4))], True),
    "walk": _mosse.serie(_B, _mosse.unisci(_mosse.passi(0.72, 4, 0.7, 9), [dict(piega=13, lato=2 * np.sin(i * np.pi / 4), braccio_r=(-24 * np.cos(i * np.pi / 4), 18, 24), braccio_l=(34 + 8 * np.cos(i * np.pi / 4), 20, 40)) for i in range(8)]), True),
    "anticipo": _mosse.serie(_B, [dict(piega=8, braccio_r=(70, 30, 40), lampo=True), dict(_SU, lampo=True), dict(_SU, piega=-1, braccio_r=(168, 18, 10), lampo=True, urla=0.5), dict(_SU, piega=-2, braccio_r=(172, 18, 6), lampo=True, urla=0.8)], False),
    "attack": _mosse.serie(_B, [dict(_SU, piega=16, braccio_r=(140, 14, 4), avanti=3, urla=1), dict(_GIU, piega=34, braccio_r=(100, 6, 2)), dict(_GIU, crepe=0.7, sassi=0.4), dict(_GIU, piega=42, crepe=1.0, sassi=0.8),
        dict(_GIU, piega=28, braccio_r=(60, 12, 20), avanti=3, crepe=0.9, gamba_l=(28, 10, 40)), dict(crepe=0.4)], False),
    "stagger": _mosse.serie(_B, [dict(piega=-6, avanti=-4, braccio_l=(60, 50, 20), braccio_r=(60, 50, 20), urla=1, sangue=2.0), dict(piega=20, avanti=-6, gamba_l=(50, 11, 88), gamba_r=(4, 12, 70), braccio_l=(40, 30, 40), braccio_r=(50, 20, 60), sangue=1.2),
        dict(piega=26, avanti=-5, gamba_l=(54, 11, 92), gamba_r=(6, 12, 76), braccio_l=(40, 26, 40), braccio_r=(54, 14, 64)), dict(piega=18, avanti=-2, gamba_l=(26, 10, 40), gamba_r=(0, 10, 30))], False),
    "death": _mosse.serie(_B, [
        dict(piega=-4, avanti=-3, braccio_l=(50, 50, 20), braccio_r=(50, 50, 20), urla=1, sangue=2.4), dict(piega=18, avanti=-3, gamba_l=(40, 11, 74), gamba_r=(6, 12, 64), braccio_r=(50, 14, 60), sangue=1.4),
        dict(piega=30, gamba_l=(76, 12, 104), gamba_r=(12, 13, 106), braccio_l=(40, 20, 40), braccio_r=(50, 10, 40), testa_off=(0, 1, -2)), dict(piega=34, gamba_l=(76, 12, 104), gamba_r=(12, 13, 106), braccio_l=(40, 20, 40), braccio_r=(52, 8, 40), testa_off=(0, 2, -3), lanciato=1),
        dict(piega=12, gamba_l=(96, 18, 74), gamba_r=(96, 18, 74), braccio_l=(30, 26, 20), braccio_r=(30, 26, 20), lanciato=1, crepe=0.5, sassi=0.5), dict(piega=18, gamba_l=(94, 18, 60), gamba_r=(94, 18, 60), braccio_l=(24, 24, 30), braccio_r=(24, 24, 30), lanciato=1, crepe=0.8, testa_off=(0, 2, -2)),
        dict(piega=26, gamba_l=(92, 18, 46), gamba_r=(92, 18, 46), braccio_l=(30, 16, 40), braccio_r=(30, 16, 40), lanciato=1, crepe=1, testa_off=(0, 3, -4)),
        *[dict(piega=p, gamba_l=(92, 18, 44), gamba_r=(92, 18, 44), braccio_l=(30, 14, 42), braccio_r=(30, 14, 42), lanciato=1, crepe=1, testa_off=(0, 3, -5), sepolto=1) for p in (30, 32, 32)]], False),
    # --- seduto ---
    "siede": _mosse.serie(_T, [dict(respiro=r, testa_off=(o, 0, 0), braccio_r=(20 + r, 30, 62)) for r, o in ((0, 0), (0.8, 0.8), (1.6, 1.4), (2.0, 1.4), (1.2, 0.6), (0.4, 0))], True),
    "siede_anticipo": _mosse.serie(_T, [dict(piega=8, gira=14, braccio_l=(30, 40, 60), lampo=True), dict(piega=6, gira=26, braccio_l=(20, 60, 60), lampo=True), dict(piega=4, gira=34, braccio_l=(14, 74, 50), lampo=True), dict(piega=4, gira=36, braccio_l=(12, 78, 50), lampo=True, urla=0.5)], False),
    "siede_colpo": _mosse.serie(_T, [dict(piega=18, gira=8, braccio_l=(70, 30, 20), urla=0.6), dict(piega=26, gira=-20, braccio_l=(84, -10, 10), urla=1, sassi=0.3), dict(piega=28, gira=-30, braccio_l=(84, -26, 10), urla=1, sassi=0.7), dict(piega=26, gira=-30, braccio_l=(80, -24, 20), sassi=1),
        dict(piega=16, gira=-14, braccio_l=(50, 0, 40)), dict()], False),
    "siede_stagger": _mosse.serie(_T, [dict(piega=-10, braccio_l=(40, 50, 30), braccio_r=(50, 50, 30), urla=1, sangue=1.8), dict(piega=-6, braccio_l=(40, 40, 50), braccio_r=(60, 20, 80), testa_off=(1, 0, -1), sangue=0.8), dict(piega=14, braccio_r=(66, 6, 84), testa_off=(0, 1, -2)), dict(piega=10)], False),
    # sfila tre spade di ladri dal gradino e le tira a ventaglio
    "spade_dei_ladri": _mosse.serie(_T, [
        dict(_Q, inclina=10, braccio_r=(20, 40, 0), prese=0, lampo=True), dict(_Q, inclina=16, piega=20, braccio_r=(10, 46, -6), prese=1, spada=100, lampo=True), dict(_T, inclina=4, braccio_r=(50, 50, 40), prese=3, spada=110, quante=3, lampo=True),
        dict(_T, piega=-4, gira=20, braccio_r=(140, 40, 40), prese=3, spada=70, quante=3, lampo=True, urla=0.3), dict(_T, piega=-8, gira=30, braccio_r=(150, 46, 60), prese=3, spada=160, quante=3, lampo=True, urla=0.6),
        dict(_T, piega=26, gira=-16, braccio_r=(96, 6, 0), prese=3, urla=1, aperta=1), dict(_T, piega=30, gira=-24, braccio_r=(78, -4, 4), prese=3, urla=1, aperta=1), dict(_T, piega=26, gira=-20, braccio_r=(66, 0, 14), prese=3, aperta=1),
        dict(_T, piega=12, prese=3), dict(prese=2)], False),
    # alza la mano, e la mano arriva dove sei tu
    "manata": _mosse.serie(_T, [
        dict(piega=8, braccio_r=(60, 30, 40), lampo=True), dict(piega=2, braccio_r=(130, 26, 20), aperta=1, lampo=True), dict(piega=-4, braccio_r=(166, 22, 8), aperta=1, lampo=True, urla=0.4), dict(piega=-6, braccio_r=(172, 22, 4), aperta=1, lampo=True, urla=0.6),
        dict(piega=34, braccio_r=(80, 6, 4), aperta=1, urla=1, crepe=0.6, sassi=0.4, crepa_x=16), dict(piega=36, braccio_r=(78, 6, 4), braccio_l=(120, 26, 20), lanciato=1, aperta=1, aperta_sx=1, crepe=1, sassi=0.8, crepa_x=16),
        dict(piega=4, braccio_l=(166, 22, 8), braccio_r=(40, 26, 50), lanciato=1, aperta_sx=1, urla=0.6, lampo=True), dict(piega=36, braccio_l=(78, 6, 4), braccio_r=(30, 26, 50), lanciato=1, aperta_sx=1, urla=1, crepe=0.8, sassi=0.5, crepa_x=-16),
        dict(piega=34, braccio_l=(78, 6, 6), braccio_r=(30, 26, 50), lanciato=1, aperta_sx=1, crepe=1, sassi=1, crepa_x=-16), dict(piega=14)], False),
    # il posto resta vuoto: si punta sui braccioli e si alza, per la prima volta dopo secoli
    "si_alza": _mosse.serie(_B, [
        dict(_T, piega=20, seduto=0, braccio_l=(10, 30, 30), braccio_r=(10, 30, 30), lampo=True), dict(_T, piega=34, seduto=0, braccio_l=(6, 32, 20), braccio_r=(6, 32, 20), lampo=True, testa_off=(0, 1, -1)),
        dict(piega=44, gamba_l=(66, 14, 80), gamba_r=(66, 14, 80), braccio_l=(10, 30, 16), braccio_r=(10, 30, 16), sassi=0.3), dict(piega=36, gamba_l=(44, 12, 54), gamba_r=(44, 12, 54), braccio_l=(20, 28, 30), braccio_r=(20, 28, 30), sassi=0.6),
        dict(piega=18, gamba_l=(20, 11, 26), gamba_r=(20, 11, 26), braccio_l=(30, 40, 50), braccio_r=(30, 40, 60)), dict(piega=-6, braccio_l=(60, 66, 40), braccio_r=(60, 66, 50), urla=1, crepe=0.7, sassi=0.5, lampo=True),
        dict(piega=-9, braccio_l=(64, 72, 40), braccio_r=(64, 72, 50), urla=1, crepe=1, sassi=0.8, lampo=True), dict(piega=-9, braccio_l=(64, 72, 40), braccio_r=(64, 72, 50), urla=1, crepe=1, sassi=1, lampo=True), dict(piega=2, crepe=0.8), dict()], False),
    # un passo solo, con tutto il peso di chi non camminava da secoli
    "passo_del_gigante": _mosse.serie(_B, [
        dict(piega=6, gamba_r=(40, 10, 70), braccio_r=(-20, 24, 30), lampo=True), dict(piega=0, gamba_r=(84, 10, 96), braccio_r=(-30, 30, 30), braccio_l=(50, 30, 40), lampo=True), dict(piega=-5, gamba_r=(100, 10, 90), braccio_r=(-34, 34, 30), braccio_l=(56, 34, 40), lampo=True, urla=0.5),
        dict(piega=-6, gamba_r=(104, 10, 88), braccio_r=(-34, 34, 30), braccio_l=(58, 34, 40), lampo=True, urla=0.7), dict(piega=26, gamba_r=(38, 9, 46), gamba_l=(-24, 10, 16), avanti=5, crepe=0.7, sassi=0.4, urla=1, crepa_x=10),
        dict(piega=30, gamba_r=(42, 9, 54), gamba_l=(-24, 10, 20), avanti=6, crepe=1, sassi=0.8, urla=1, crepa_x=10), dict(piega=12, gamba_l=(80, 10, 92), gamba_r=(-4, 10, 10), avanti=3, crepe=1, lampo=True),
        dict(piega=30, gamba_l=(42, 9, 54), gamba_r=(-24, 10, 20), avanti=6, crepe=1, sassi=0.6, urla=1, crepa_x=-10), dict(piega=24, gamba_l=(36, 9, 46), gamba_r=(-20, 10, 18), avanti=5, crepe=1, sassi=1, crepa_x=-10), dict(piega=14)], False),
    # lo scudo del Gigante, tirato come un disco: va, sbatte sul bordo e torna
    "scudo_lanciato": _mosse.serie(_B, [
        dict(piega=12, gira=20, braccio_l=(60, 20, 60), lampo=True), dict(piega=14, gira=44, braccio_l=(70, -30, 80), lampo=True, gamba_r=(-20, 10, 20)), dict(piega=14, gira=54, braccio_l=(74, -40, 84), lampo=True, gamba_r=(-24, 10, 24)), dict(piega=13, gira=58, braccio_l=(76, -44, 86), lampo=True, gamba_r=(-26, 10, 24)),
        dict(piega=20, gira=-20, braccio_l=(88, 40, 6), lanciato=1, aperta_sx=1, avanti=3, urla=1, gamba_l=(34, 10, 40), gamba_r=(-22, 10, 10)), dict(piega=22, gira=-34, braccio_l=(86, 56, 6), lanciato=1, aperta_sx=1, avanti=4, gamba_l=(36, 10, 42), gamba_r=(-24, 10, 10)),
        dict(piega=14, gira=-20, braccio_l=(80, 40, 20), lanciato=1, aperta_sx=1, avanti=2), dict(piega=8, gira=0, braccio_l=(86, 20, 10), lanciato=1, aperta_sx=1), dict(piega=6, gira=4, braccio_l=(90, 16, 6), lanciato=1, aperta_sx=1),
        dict(piega=-4, gira=16, avanti=-3, braccio_l=(70, 20, 40)), dict(piega=10)], False),
    # alza lo scudo davanti al sole basso: la luce gira attorno a lui come su una meridiana
    "tramonto": _mosse.serie(_B, [
        dict(piega=8, braccio_l=(80, 20, 40), lampo=True), dict(piega=0, braccio_l=(140, 10, 20), braccio_r=(120, 16, 40), scudo=(4, 10, -8), di_faccia=0.8, lampo=True, raggi=0.3), dict(piega=-4, braccio_l=(164, 4, 8), braccio_r=(150, 10, 24), scudo=(6, 12, -17), di_faccia=0.9, lampo=True, raggi=0.7),
        dict(piega=-5, braccio_l=(166, 4, 6), braccio_r=(152, 10, 22), scudo=(6, 12, -17), di_faccia=0.9, lampo=True, raggi=1.0),
        *[dict(piega=-5 + 2 * (i % 2), inclina=-6 + 3 * i, braccio_l=(166, 4, 6), braccio_r=(152, 10, 22), scudo=(6, 12, -17), di_faccia=0.9, raggi=1.2 - 0.3 * (i % 2), giro=i * 36, urla=1) for i in range(5)],
        dict(piega=10, braccio_l=(110, 14, 30), scudo=(2, 6, 2), raggi=0.4), dict(piega=14)], False),
}


def disegna(tela, v, g, posa):
    P.disegna(tela, v, g, posa, st=sys.modules[__name__])
